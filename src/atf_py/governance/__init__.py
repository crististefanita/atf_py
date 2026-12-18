"""Shared Java documentation rules and local reconciliation of native pytest evidence."""

import argparse
import json
import re
import subprocess
from math import isfinite
from pathlib import Path
from uuid import UUID
from xml.etree import ElementTree

from ..core import project_root
from ..reporting import java_command, sha256

PYTEST_RUN_ID = "atf.report.runId"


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


def _cohesion_source_paths(root: Path) -> list[str]:
    return sorted(
        path.relative_to(root).as_posix()
        for owner in ("src/atf_py", "tests")
        for path in (root / owner).rglob("*.py")
        if path.is_file()
        and not any(part.startswith(".") or part == "__pycache__" for part in path.relative_to(root).parts)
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
            "cohesionSources": _cohesion_source_paths(root),
        },
    )


def _case_map(rows: list[dict]) -> dict[tuple[str, str], str]:
    identities = {(row["testClass"], row["method"]): row["outcome"] for row in rows}
    if len(identities) != len(rows) or not identities:
        raise ValueError("REPORT-NATIVE: keep one outcome per original case identity.")
    return identities


def _validate_release_phases(invocations: list[dict], engine: str) -> None:
    expected = (
        ("context-close", "browser-close", "playwright-stop")
        if engine == "playwright"
        else ("webdriver-quit", "profile-cleanup")
    )
    for row in invocations:
        # Previously qualified lifecycle files record the aggregate release only.
        if "releasePhases" not in row:
            continue
        phases = row["releasePhases"]
        if not isinstance(phases, list) or not all(isinstance(item, dict) for item in phases):
            raise ValueError("REPORT-LIFECYCLE: retain the original browser release phases.")
        duration = [item.get("elapsedMillis") for item in phases]
        statuses = [item.get("status") for item in phases]
        released = "FAILED" not in statuses
        if (
            tuple(item.get("phase") for item in phases) != expected
            or any(
                type(value) not in (int, float) or not isfinite(value) or value < 0 for value in duration
            )
            or any(status not in ("COMPLETED", "FAILED") for status in statuses)
            or row.get("releaseStatus") != ("RELEASED" if released else "FAILED")
        ):
            raise ValueError(
                "REPORT-LIFECYCLE: reconcile browser shutdown and cleanup phases with the release result."
            )


def match_run(directory: Path, native: dict) -> dict:
    audit_path = directory / "audit.json"
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    version = native["schemaVersion"]
    if version not in {1, 2, 3} or native["runner"] != "pytest" or audit["schemaVersion"] != 2:
        raise ValueError("REPORT-NATIVE: provide the original supported pytest and Extent receipts.")
    if version >= 2 and not valid_execution_source(native, native.get("selection", "")):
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
        lifecycle = json.loads(lifecycle_path.read_text(encoding="utf-8"))
        _validate_release_phases(lifecycle["invocations"], engine)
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
    xml_path = directory / "pytest.xml"
    if xml_path.exists():
        xml = ElementTree.parse(xml_path).getroot()
        verify_pytest_run_id(xml.findall("./testsuite"), native)
    if current_source:
        if native["schemaVersion"] not in {2, 3}:
            raise ValueError("REPORT-SOURCE: qualify a new run with a committed execution snapshot.")
        expected = {
            key: native[key]
            for key in ("inputPolicy", "sourceCommit", "selection", "sourceInputs", "runtimeInputs")
        }
        execution_source(root, native["selection"], expected)
    if shop:
        from ..shop import SCENARIOS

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


def verify_pytest_run_id(suites: list[ElementTree.Element], native: dict) -> None:
    markers = [
        row.get("value")
        for suite in suites
        for row in suite.findall("./properties/property")
        if row.get("name") == PYTEST_RUN_ID
    ]
    if (native["schemaVersion"] >= 3 or markers) and markers != [native["runId"]]:
        raise ValueError("REPORT-PYTEST-XML: restore the XML carrying this report's run identity.")


def verify_shop_cohort(directory: Path, manifest: dict | None = None) -> tuple[Path, Path]:
    """Admit a frozen Shop publication from its native and producing-source records."""
    from ..shop import SCENARIOS

    engines = ("playwright", "selenium")
    originals = {"audit.json", "extent-report.html", "lifecycle.json", "native.json", "pytest.xml"}

    def entries(folder: Path, files: set[str], directories: set[str]) -> None:
        if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
            raise ValueError(f"REPORT-COHORT: unexpected directory {folder}.")
        actual = {path.name: path for path in folder.iterdir()}
        if actual.keys() != files | directories or any(
            path.is_symlink()
            or path.is_junction()
            or not (path.is_dir() if name in directories else path.is_file())
            for name, path in actual.items()
        ):
            raise ValueError(f"REPORT-COHORT: unexpected original files in {folder}.")

    entries(directory, {".gitattributes", "manifest.json"}, set(engines))
    if manifest is None:
        manifest = json.loads((directory / "manifest.json").read_bytes())
    revision = manifest["sourceRevision"]
    records = manifest["engines"]
    if (
        manifest["schemaVersion"] != 2
        or not re.fullmatch(r"[a-f0-9]{40}", revision)
        or sorted(row["engine"] for row in records) != list(engines)
    ):
        raise ValueError("REPORT-COHORT: invalid source revision or engine inventory.")
    methods = [case.identity.method for case in SCENARIOS]
    cases = {(case.identity.test_class, case.identity.method): "PASS" for case in SCENARIOS}
    reports = []
    snapshots = []
    for engine in engines:
        row = next(item for item in records if item["engine"] == engine)
        run_id = row["runId"]
        if (
            not re.fullmatch(engine + r"-[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", run_id)
            or row["passed"] != len(cases)
            or row["currentSource"] != "PASSED"
            or row["caseMethods"] != methods
        ):
            raise ValueError(f"REPORT-COHORT: invalid {engine} run or selection.")
        folder = directory / engine
        report = folder / run_id
        entries(folder, {"qualification-inputs.json"}, {run_id})
        entries(report, originals, set())
        input_name = f"{engine}/qualification-inputs.json"
        files = {f"{engine}/{run_id}/{name}" for name in originals} | {input_name}
        if row["files"].keys() != files or any(
            sha256(directory / name) != row["files"][name] for name in files
        ):
            raise ValueError(f"REPORT-COHORT: original {engine} file inventory or SHA-256 differs.")

        inputs = json.loads((directory / input_name).read_bytes())
        native = json.loads((report / "native.json").read_bytes())
        audit = match_run(report, native)
        measurement = json.loads((report / "lifecycle.json").read_bytes())
        invocations = measurement["invocations"]
        xml = ElementTree.parse(report / "pytest.xml").getroot()
        suites = xml.findall("./testsuite")
        results = xml.findall(".//testcase")
        verify_pytest_run_id(suites, native)
        if (
            inputs["engine"] != engine
            or inputs["sourceRevision"] != revision
            or native["schemaVersion"] not in {2, 3}
            or native["engine"] != engine
            or native["runId"] != run_id
            or native["sourceCommit"] != revision
            or native["selection"] != "shop"
            or native["exitCode"] != 0
            or _case_map(native["cases"]) != cases
            or any(item["releaseStatus"] != "RELEASED" for item in audit["cases"])
            or measurement["engine"] != engine
            or len(invocations) != len(cases)
            or {item["identity"].split("#")[-1] for item in invocations} != set(methods)
            or any(item["releaseStatus"] != "RELEASED" for item in invocations)
            or len(suites) != 1
            or int(suites[0].attrib["tests"]) != len(cases)
            or any(int(suites[0].attrib[name]) != 0 for name in ("errors", "failures", "skipped"))
            or len(results) != len(cases)
            or {item.attrib["name"] for item in results}
            != {item["nodeid"].split("::")[-1] for item in native["cases"]}
            or any(child.tag in {"failure", "error", "skipped"} for item in results for child in item)
        ):
            raise ValueError(f"REPORT-COHORT: original {engine} source, release or pytest outcomes differ.")
        reports.append(report)
        snapshots.append((native["sourceInputs"], native["runtimeInputs"]))
    if snapshots[0] != snapshots[1]:
        raise ValueError("REPORT-COHORT: the browser engines used different execution inventories.")
    return reports[0], reports[1]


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
    catalog = command.add_parser("catalog")
    catalog.add_argument("directory", type=Path)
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
    elif args.command == "catalog":
        reports = verify_shop_cohort(args.directory.absolute())
        print(json.dumps([verify_run(root, directory, shop=True) for directory in reports], indent=2))
    else:
        directories = [directory.resolve() for directory in args.directories]
        results = [
            verify_run(root, directory, shop=args.shop, current_source=args.current_source)
            for directory in directories
        ]
        if args.shop and len(directories) == 2:
            from .shop_parity import compare_shop_runs

            compare_shop_runs(*directories)
        print(json.dumps(results, indent=2))
