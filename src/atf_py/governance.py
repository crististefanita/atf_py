"""Shared Java documentation rules and local reconciliation of native pytest evidence."""

import argparse
import json
import re
import subprocess
from pathlib import Path
from uuid import UUID

from .core import project_root
from .reporting import java_command, sha256


def _java(
    root: Path,
    bridge: str,
    entry: str,
    args=(),
    payload: dict | None = None,
    *,
    java_executable: Path | None = None,
):
    result = subprocess.run(
        [
            *java_command(root, bridge, entry, java_executable=java_executable),
            *map(str, args),
        ],
        cwd=root,
        check=True,
        timeout=180,
        input=json.dumps(payload) + "\n" if payload is not None else None,
        capture_output=True,
        encoding="utf-8",
    )
    return json.loads(result.stdout)


def run_test_changes(root: Path, action: str, base: str, archive: str, *evidence: str):
    return subprocess.run(
        [
            *java_command(root, "governance", "com.atf.governance.bridge.TestChangeAudit"),
            action,
            str(root),
            base,
            "docs/feedback",
            "docs/governance/ATF_Test_Changes_Baseline.md",
            "config/test-change-paths.txt",
            archive,
            *evidence,
        ],
        cwd=root,
        timeout=180,
        capture_output=True,
        encoding="utf-8",
        check=False,
    )


def verify_publications(root: Path) -> None:
    pins = json.loads((root / "lib/publications.json").read_text(encoding="utf-8"))
    for pair in pins.values():
        for field in ("jar", "pom", "sourceArchive"):
            if field in pair and sha256(root / pair[field]) != pair[field + "Sha256"]:
                raise ValueError(f"GOV-PUBLICATION: restore the declared original {pair[field]}.")


def runner_inputs(root: Path) -> dict[str, str]:
    paths = [root / name for name in ("pyproject.toml", "uv.lock", "lib/publications.json")]
    paths.extend((root / "src").rglob("*.py"))
    paths.extend((root / "tests").rglob("*.py"))
    paths.extend(
        path
        for path in (root / "config").glob("*.properties")
        if not path.name.endswith(".local.properties")
    )
    for bridge in ("reporting", "governance"):
        directory = root / "bridges" / bridge
        paths.append(directory / "pom.xml")
        paths.extend((directory / "src").rglob("*.java"))
    paths.append(root / "bridges/governance/cli/pom.xml")
    return {path.relative_to(root).as_posix(): sha256(path) for path in sorted(paths)}


def execution_source(root: Path, selection: str, expected: dict | None = None) -> dict:
    try:
        snapshot = _java(
            root,
            "governance",
            "com.atf.governance.bridge.SourceInputAudit",
            payload={"root": str(root), "selection": selection, "expected": expected},
        )
    except subprocess.CalledProcessError as error:
        raise ValueError(error.stderr.strip() or "REPORT-SOURCE: the owner audit failed.") from error
    except subprocess.TimeoutExpired as error:
        raise ValueError("REPORT-SOURCE: the owner audit exceeded its time budget.") from error
    if not valid_execution_source(snapshot, selection):
        raise ValueError("REPORT-SOURCE: the governance bridge returned an invalid source snapshot.")
    return snapshot


def valid_execution_source(snapshot: object, selection: str) -> bool:
    if (
        not isinstance(snapshot, dict)
        or selection not in {"shop", "browser"}
        or snapshot.get("selection") != selection
        or snapshot.get("inputPolicy") != "selected-owner-inputs-v2"
        or not re.fullmatch(r"[a-f0-9]{40,64}", str(snapshot.get("sourceCommit")))
    ):
        return False
    for kind in ("sourceInputs", "runtimeInputs"):
        inventory = snapshot.get(kind)
        if not isinstance(inventory, dict) or not inventory:
            return False
        for path, digest in inventory.items():
            if (
                any(part in {"", ".", ".."} for part in path.split("/"))
                or "\\" in path
                or ":" in path
                or not isinstance(digest, str)
                or not re.fullmatch(r"[a-f0-9]{64}", digest)
            ):
                return False
    return True


def native_outcome(phases: dict[str, str]) -> str:
    if "failed" in phases.values():
        return "FAIL"
    if "skipped" in phases.values():
        return "SKIP"
    if phases == {"setup": "passed", "call": "passed", "teardown": "passed"}:
        return "PASS"
    raise ValueError("An audited invocation requires complete native pytest phases.")


def _doc_paths(root: Path) -> list[str]:
    return sorted(
        path.relative_to(root).as_posix()
        for path in (
            root / "README.md",
            *(root / "docs").rglob("*.md"),
            *(root / "artifacts").rglob("*.md"),
            *(root / "lib").glob("*.md"),
        )
    )


def inspect_documents(root: Path, english: Path | None = None) -> dict:
    documents = _doc_paths(root)
    strategy = "docs/testing/ATF_TestingStrategy.md"
    if strategy not in documents:
        raise ValueError(f"DOC-TESTING-STRATEGY: restore {strategy}.")
    if english is not None and _doc_paths(english) != documents:
        raise ValueError("EDITION-INVENTORY: add the same maintained Markdown paths in both editions.")
    return _java(
        root,
        "governance",
        "com.atf.governance.bridge.MarkdownLinkAudit",
        payload={
            "root": str(root),
            "documents": documents,
            "englishRoot": str(english) if english else None,
        },
    )


def _case_map(rows: list[dict]) -> dict[tuple[str, str], str]:
    identities = {(row["testClass"], row["method"]): row["outcome"] for row in rows}
    if len(identities) != len(rows) or not identities:
        raise ValueError("REPORT-NATIVE: keep one outcome per original case identity.")
    return identities


def match_run(directory: Path, native: dict) -> dict:
    audit_path = directory / "audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    version = native["schemaVersion"]
    if version not in {1, 2} or native["runner"] != "pytest" or audit["schemaVersion"] != 2:
        raise ValueError("REPORT-NATIVE: provide the original supported pytest and Extent receipts.")
    if version == 2 and not valid_execution_source(native, native.get("selection", "")):
        raise ValueError("REPORT-SOURCE: restore the original committed source and runtime inventory.")
    engine, run = native["engine"], native["runId"]
    if engine not in {"playwright", "selenium"} or not run.startswith(engine + "-"):
        raise ValueError("REPORT-NATIVE: the run identity must contain its actual browser engine.")
    identity = run.removeprefix(engine + "-")
    if str(UUID(identity, version=4)) != identity or (native["engine"], run) != (
        audit["engine"],
        audit["runId"],
    ):
        raise ValueError("REPORT-NATIVE: select reports and verdicts from the same run.")
    html_hash = sha256(directory / "extent-report.html")
    if not native["htmlSha256"] == audit["htmlSha256"] == html_hash or native["auditSha256"] != sha256(
        audit_path
    ):
        raise ValueError("REPORT-NATIVE: restore the original HTML and audit bytes.")
    lifecycle_path = directory / "lifecycle.json"
    if "lifecycleSha256" in native or lifecycle_path.exists():
        if not lifecycle_path.is_file() or native.get("lifecycleSha256") != sha256(lifecycle_path):
            raise ValueError("REPORT-LIFECYCLE: restore the original runner measurements.")
    native_cases = _case_map(native["cases"])
    if native_cases != _case_map(audit["cases"]):
        raise ValueError("REPORT-NATIVE: reconcile pytest's real outcomes with the publisher inventory.")
    if any(row["outcome"] != native_outcome(row["phases"]) for row in native["cases"]):
        raise ValueError("REPORT-NATIVE: resolve the discrepancy with pytest setup, call or teardown.")
    if len({row["nodeid"] for row in native["cases"]}) != len(native["cases"]):
        raise ValueError("REPORT-NATIVE: keep one original pytest node ID per browser invocation.")
    if (native["exitCode"] == 0) != ("FAIL" not in native_cases.values()):
        raise ValueError("REPORT-NATIVE: inspect the native test process verdict.")
    return audit


def verify_run(
    root: Path,
    directory: Path,
    *,
    shop: bool = False,
    current_source: bool = False,
    java_executable: Path | None = None,
) -> dict:
    native = json.loads((directory / "native.json").read_text(encoding="utf-8"))
    audit = match_run(directory, native)
    if current_source:
        if native["schemaVersion"] != 2:
            raise ValueError("REPORT-SOURCE: qualify a new run with a committed execution snapshot.")
        expected = {
            key: native[key]
            for key in ("inputPolicy", "sourceCommit", "selection", "sourceInputs", "runtimeInputs")
        }
        execution_source(root, native["selection"], expected)
    if shop:
        from .shop import SCENARIOS

        expected = {(case.identity.test_class, case.identity.method): "PASS" for case in SCENARIOS}
        if (
            native["exitCode"] != 0
            or native.get("selection", "shop") != "shop"
            or _case_map(native["cases"]) != expected
            or any(row["releaseStatus"] != "RELEASED" for row in audit["cases"])
        ):
            raise ValueError("REPORT-SHOP: all six unchanged cases must pass and release their browsers.")
    findings = _java(
        root,
        "reporting",
        "com.atf.reporting.bridge.PublishedEvidenceAudit",
        (directory,),
        java_executable=java_executable,
    )
    if findings:
        raise ValueError("REPORT-EXTENT: " + "\n".join(findings))
    return {
        "engine": audit["engine"],
        "cases": len(audit["cases"]),
        "htmlSha256": audit["htmlSha256"],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    docs = command.add_parser("docs")
    docs.add_argument("--english", type=Path)
    changes = command.add_parser("changes")
    changes.add_argument("action", choices=("check", "preflight", "prepare", "record"))
    changes.add_argument("base")
    changes.add_argument("archive")
    changes.add_argument("evidence", nargs="*")
    report = command.add_parser("reports")
    report.add_argument("directories", type=Path, nargs="+")
    report.add_argument("--shop", action="store_true")
    report.add_argument("--current-source", action="store_true")
    args = parser.parse_args()
    root = project_root()
    verify_publications(root)
    if args.command == "docs":
        result = inspect_documents(root, args.english.resolve() if args.english else None)
        if result["findings"]:
            raise SystemExit(
                "\n".join(
                    f"{row['rule']} {row['path']} {row['message']} | {row['hint']}"
                    for row in result["findings"]
                )
            )
        print(f"{result['coordinate']} verified {result['documents']} Markdown documents.")
    elif args.command == "changes":
        result = run_test_changes(root, args.action, args.base, args.archive, *args.evidence)
        if result.returncode:
            raise SystemExit(result.stderr.strip() or f"Test-change gate exited with {result.returncode}.")
        print(result.stdout.strip())
    else:
        print(
            json.dumps(
                [
                    verify_run(
                        root,
                        directory.resolve(),
                        shop=args.shop,
                        current_source=args.current_source,
                    )
                    for directory in args.directories
                ],
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
