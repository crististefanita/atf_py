"""Verify the RAG boundary against retained native pytest and Extent evidence."""

import json
from dataclasses import replace
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory

import pytest

from atf_py import rag
from atf_py.core import project_root
from atf_py.reporting import sha256


@pytest.fixture
def copied_run():
    root = project_root()
    target = root / "target"
    target.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=target, prefix="rag-proof-") as temp:
        yield copytree(root / "artifacts/reports/component/playwright", Path(temp) / "report")


@pytest.mark.java
@pytest.mark.parametrize(
    ("level", "engine"),
    [("component", "playwright"), ("component", "selenium"), ("shop", "playwright"), ("shop", "selenium")],
)
def test_rag_captures_published_evidence(level, engine):
    root = project_root()
    directory = Path("artifacts/reports") / level / engine
    receipt = directory / "native.json"
    native = json.loads((root / receipt).read_text(encoding="utf-8"))

    review = rag.capture(root, "contract", [receipt])

    assert (review.engine, review.run_id, review.native_verdict) == (engine, native["runId"], "PASS")
    assert dict(review.evidence) == {
        (directory / "audit.json").as_posix(): native["auditSha256"],
        (directory / "extent-report.html").as_posix(): native["htmlSha256"],
        receipt.as_posix(): sha256(root / receipt),
    }
    assert review.citations and all(citation.commit == review.commit for citation in review.citations)


@pytest.mark.java
def test_rag_replay_revalidates_the_original_triplet(copied_run):
    root = project_root()
    review = rag.capture(root, "contract", [copied_run / "native.json"])
    assert rag.replay(root, review) == review

    for name in ("native.json", "audit.json", "extent-report.html"):
        artifact = copied_run / name
        original = artifact.read_bytes()
        artifact.write_bytes(original + b"\n")
        with pytest.raises(ValueError, match="fingerprints changed"):
            rag.replay(root, review)
        artifact.write_bytes(original)

    receipt_only = replace(
        review, evidence=tuple(row for row in review.evidence if row[0].endswith("native.json"))
    )
    with pytest.raises(ValueError, match="recapture the complete original"):
        rag.replay(root, receipt_only)


@pytest.mark.java
def test_rag_rejects_extent_markup_even_when_the_hashes_match(copied_run):
    root = project_root()
    html = copied_run / "extent-report.html"
    audit_path = copied_run / "audit.json"
    native_path = copied_run / "native.json"
    html.write_text("<html><body>Unqualified report</body></html>", encoding="utf-8")
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    native = json.loads(native_path.read_text(encoding="utf-8"))
    audit["htmlSha256"] = native["htmlSha256"] = sha256(html)
    audit_path.write_text(json.dumps(audit), encoding="utf-8")
    native["auditSha256"] = sha256(audit_path)
    native_path.write_text(json.dumps(native), encoding="utf-8")

    with pytest.raises(ValueError, match="REPORT-EXTENT"):
        rag.capture(root, "contract", [native_path])
