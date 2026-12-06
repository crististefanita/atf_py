"""Verify the LangGraph review boundary without allocating a browser."""

import json
import os
import subprocess
import sys
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

import pytest

from atf_py import rag, rag_pilot
from atf_py.core import project_root
from atf_py.reporting import resolve_java_executable, sha256

_QUERY = "invoice comparison"


@pytest.fixture
def copied_receipt():
    root = project_root()
    target = root / "target"
    target.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=target, prefix="pilot-proof-") as work:
        report = copytree(root / "artifacts/reports/component/playwright", Path(work) / "report")
        yield report / "native.json"


def _command(root, mode, checkpoint, receipt, query=_QUERY):
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "atf_py.rag_pilot",
            mode,
            "--checkpoint",
            str(checkpoint),
            "--receipt",
            str(receipt),
            "--query",
            query,
        ],
        cwd=root,
        text=True,
        encoding="utf-8",
        capture_output=True,
        timeout=220,
        check=False,
    )


@pytest.mark.java
@pytest.mark.parametrize("engine", ["playwright", "selenium"])
def test_resume_in_a_new_process_matches_native_evidence(tmp_path, engine):
    root = project_root()
    receipt = Path("artifacts/reports/shop") / engine / "native.json"
    checkpoint = tmp_path / "Shop review.sqlite"
    pause = _command(root, "pause", checkpoint, receipt)
    assert pause.returncode == 0, pause.stderr
    captured = json.loads(pause.stdout)
    assert (captured["state"], captured["next"]) == ("PAUSED", "verify")
    assert "native" not in captured and captured["citations"]
    executable = resolve_java_executable()
    expected_executable = {"path": str(executable), "sha256": sha256(executable)}
    assert captured["verifier_executable"] == expected_executable

    resume = _command(root, "resume", checkpoint, receipt)
    assert resume.returncode == 0, resume.stderr
    reviewed = json.loads(resume.stdout)
    native = rag.capture(root, _QUERY, [receipt])
    assert reviewed == {
        "scope": "CAPTURED_EVIDENCE_ONLY",
        "commit": native.commit,
        "citations": captured["citations"],
        "evidence": dict(native.evidence),
        "verifier_executable": expected_executable,
        "state": "HUMAN_REVIEW",
        "native": {"verdict": native.native_verdict, "engine": engine, "run_id": native.run_id},
    }
    assert reviewed["evidence"] == captured["evidence"]


def test_changed_selection_and_original_files_stop_before_native_check(
    tmp_path, copied_receipt, monkeypatch
):
    root = project_root()
    checkpoint = tmp_path / "review.sqlite"
    rag_pilot.review(root, "pause", checkpoint, copied_receipt, _QUERY)

    def unexpected_native(*_args, **_kwargs):
        pytest.fail("Changed inputs must stop before native verification.")

    monkeypatch.setattr(rag, "capture", unexpected_native)
    for name in ("native.json", "audit.json", "extent-report.html"):
        artifact = copied_receipt.with_name(name)
        original = artifact.read_bytes()
        artifact.write_bytes(original + b"\n")
        with pytest.raises(ValueError, match=r"PILOT-INPUT-CHANGED.*evidence"):
            rag_pilot.review(root, "resume", checkpoint, copied_receipt, _QUERY)
        artifact.write_bytes(original)
    with pytest.raises(ValueError, match=r"PILOT-INPUT-CHANGED.*query"):
        rag_pilot.review(root, "resume", checkpoint, copied_receipt, "different question")

    runner = rag_pilot.runner_inputs
    monkeypatch.setattr(rag_pilot, "runner_inputs", lambda root: {**runner(root), "fixture": "changed"})
    with pytest.raises(ValueError, match=r"PILOT-INPUT-CHANGED.*verifier_sha256"):
        rag_pilot.review(root, "resume", checkpoint, copied_receipt, _QUERY)
    monkeypatch.setattr(rag_pilot, "runner_inputs", runner)
    monkeypatch.setattr(rag, "source_commit", lambda _root: "0" * 40)
    with pytest.raises(ValueError, match=r"PILOT-INPUT-CHANGED.*commit"):
        rag_pilot.review(root, "resume", checkpoint, copied_receipt, _QUERY)


def test_resume_refuses_changed_verifier_path_and_bytes(tmp_path, copied_receipt, monkeypatch):
    root = project_root()
    checkpoint = tmp_path / "jdk-review.sqlite"
    name = "java.exe" if os.name == "nt" else "java"
    original_path = os.environ["PATH"]
    original = b"original launcher fixture"
    launchers = []
    for name_in_path in ("jdk one", "jdk two"):
        folder = tmp_path / name_in_path
        folder.mkdir()
        launcher = folder / name
        launcher.write_bytes(original)
        launcher.chmod(0o755)
        launchers.append(launcher)
    first, second = launchers

    def select(launcher):
        monkeypatch.setenv("PATH", str(launcher.parent) + os.pathsep + original_path)

    select(first)
    captured = rag_pilot.review(root, "pause", checkpoint, copied_receipt, _QUERY)
    assert captured["verifier_executable"] == {"path": str(first.resolve()), "sha256": sha256(first)}
    original_checkpoint = checkpoint.read_bytes()

    select(second)
    assert sha256(first) == sha256(second)
    rejected = _command(root, "resume", checkpoint, copied_receipt)
    assert rejected.returncode == 2 and rejected.stdout == ""
    assert "PILOT-INPUT-CHANGED" in rejected.stderr and "verifier_executable" in rejected.stderr

    select(first)
    first.write_bytes(original + b" changed")
    rejected = _command(root, "resume", checkpoint, copied_receipt)
    assert rejected.returncode == 2 and rejected.stdout == ""
    assert "PILOT-INPUT-CHANGED" in rejected.stderr and "verifier_executable" in rejected.stderr
    assert checkpoint.read_bytes() == original_checkpoint


def test_legacy_checkpoint_requires_a_new_pause(tmp_path, copied_receipt, monkeypatch):
    root = project_root()
    checkpoint = tmp_path / "legacy.sqlite"
    with monkeypatch.context() as legacy:
        legacy.setattr(rag_pilot, "_CHECKPOINT_SCHEMA", 1)
        rag_pilot.review(root, "pause", checkpoint, copied_receipt, _QUERY)

    original = checkpoint.read_bytes()
    rejected = _command(root, "resume", checkpoint, copied_receipt)
    assert rejected.returncode == 2 and rejected.stdout == ""
    assert "PILOT-CHECKPOINT" in rejected.stderr and "pin the verifier executable" in rejected.stderr
    assert checkpoint.read_bytes() == original


def test_native_failure_and_finished_retry_keep_native_authority(tmp_path, copied_receipt, monkeypatch):
    root = project_root()
    checkpoint = tmp_path / "review.sqlite"
    captured = rag_pilot.review(root, "pause", checkpoint, copied_receipt, _QUERY)
    calls = []

    def native_failure(root, query, receipts, *, java_executable):
        assert query == _QUERY and receipts == [copied_receipt]
        assert java_executable == Path(captured["verifier_executable"]["path"])
        calls.append(receipts[0])
        return rag.Review(
            query,
            captured["commit"],
            "FAIL",
            "playwright",
            "failed-case",
            tuple(captured["evidence"].items()),
            tuple(rag.Citation(**citation) for citation in captured["citations"]),
        )

    monkeypatch.setattr(rag, "capture", native_failure)
    first = rag_pilot.review(root, "resume", checkpoint, copied_receipt, _QUERY)
    assert first["state"] == "NATIVE_REFUSAL" and first["native"]["verdict"] == "FAIL"
    assert rag_pilot.review(root, "resume", checkpoint, copied_receipt, _QUERY) == first
    assert calls == [copied_receipt, copied_receipt]

    copied_receipt.write_bytes(copied_receipt.read_bytes() + b"\n")
    with pytest.raises(ValueError, match=r"PILOT-INPUT-CHANGED.*evidence"):
        rag_pilot.review(root, "resume", checkpoint, copied_receipt, _QUERY)
    assert len(calls) == 2


def test_checkpoint_ownership_and_failed_resume_leave_existing_state(tmp_path, copied_receipt):
    root = project_root()
    checkpoint = tmp_path / "review.sqlite"
    with pytest.raises(ValueError, match="existing checkpoint"):
        rag_pilot.review(root, "resume", checkpoint, copied_receipt, _QUERY)
    with pytest.raises(ValueError, match="outside the checkout"):
        rag_pilot.review(root, "pause", copied_receipt.with_name("review.sqlite"), copied_receipt, _QUERY)

    rag_pilot.review(root, "pause", checkpoint, copied_receipt, _QUERY)
    original = checkpoint.read_bytes()
    with pytest.raises(ValueError, match="new file"):
        rag_pilot.review(root, "pause", checkpoint, copied_receipt, _QUERY)
    rejected = _command(root, "resume", checkpoint, copied_receipt, "another question")
    assert rejected.returncode == 2 and rejected.stdout == ""
    assert "PILOT-INPUT-CHANGED" in rejected.stderr
    assert checkpoint.read_bytes() == original
