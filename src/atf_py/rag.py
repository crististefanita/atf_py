"""Deterministic, bounded citations from Git and replay bound to immutable evidence."""

import argparse
import json
import re
import subprocess
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory

from .governance import verify_publications, verify_run

_WORDS = re.compile(r"[a-zA-Z][a-zA-Z_]{1,39}")
_ROOTS = {"src", "tests", "docs", "config"}
_SUFFIXES = {".md", ".py", ".toml", ".properties"}
_REPORT_FILES = ("native.json", "audit.json", "extent-report.html")
_MAX_REPORT_BYTES = 32_000_000


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=root, check=True, timeout=30, capture_output=True).stdout


def source_commit(root: Path) -> str:
    return _git(root, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()


@dataclass(frozen=True, slots=True)
class Citation:
    path: str
    commit: str
    line: int
    text: str


def retrieve(root: Path, query: str, limit: int = 8) -> list[Citation]:
    if not 1 <= limit <= 24 or len(query) > 500:
        raise ValueError("Use a query of at most 500 characters and between 1 and 24 citations.")
    words = set(_WORDS.findall(query.lower()))
    if not words:
        return []
    commit = source_commit(root)
    entries = _git(
        root,
        "ls-tree",
        "-rlz",
        commit,
        "--",
        "src",
        "tests",
        "docs",
        "config",
        "README.md",
        "pyproject.toml",
    )
    ranked: list[tuple[int, str, int, str]] = []
    for entry in entries.decode("utf-8").split("\0"):
        if not entry:
            continue
        header, name = entry.split("\t", 1)
        mode, kind, object_id, length = header.split()
        path = PurePosixPath(name)
        if mode not in {"100644", "100755"} or kind != "blob" or int(length) > 64_000:
            continue
        if path.suffix not in _SUFFIXES or (len(path.parts) > 1 and path.parts[0] not in _ROOTS):
            continue
        if any(part.startswith(".") or "local" in part.split(".") for part in path.parts):
            continue
        data = _git(root, "cat-file", "blob", object_id)
        for number, line in enumerate(data.decode("utf-8").splitlines(), 1):
            frequency = Counter(_WORDS.findall(line.lower()))
            score = sum(min(frequency[word], 2) for word in words)
            if score:
                ranked.append((-score, name, number, line.strip()[:360]))
    return [Citation(path, commit, line, text) for _, path, line, text in sorted(ranked)[:limit]]


@dataclass(frozen=True, slots=True)
class Review:
    query: str
    commit: str
    native_verdict: str
    engine: str
    run_id: str
    evidence: tuple[tuple[str, str], ...]
    citations: tuple[Citation, ...]


def report_directory(root: Path, receipt: Path) -> Path:
    if receipt.name != "native.json":
        raise ValueError("RAG-EVIDENCE: select native.json alongside its original audit and Extent report.")
    return (root / receipt).parent.resolve()


def report_fingerprints(
    root: Path, directory: Path, snapshot: Path | None = None
) -> tuple[tuple[str, str], ...]:
    if not directory.is_relative_to(root):
        raise ValueError("RAG-EVIDENCE: select an original report directory inside the project.")
    rows = []
    for name in _REPORT_FILES:
        path = directory / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"RAG-EVIDENCE: restore the original {name} in the report directory.")
        with path.open("rb") as source:
            data = source.read(_MAX_REPORT_BYTES + 1)
        if len(data) > _MAX_REPORT_BYTES:
            raise ValueError(f"RAG-EVIDENCE: {name} exceeds the report size limit.")
        rows.append((path.relative_to(root).as_posix(), sha256(data).hexdigest()))
        if snapshot is not None:
            (snapshot / name).write_bytes(data)
    return tuple(sorted(rows))


def capture(
    root: Path, query: str, files: Iterable[Path], *, java_executable: Path | None = None
) -> Review:
    root = root.resolve()
    paths = tuple(files)
    if len(paths) != 1:
        raise ValueError("RAG-EVIDENCE: select native.json alongside its original audit and Extent report.")
    directory = report_directory(root, paths[0])
    commit = source_commit(root)
    with TemporaryDirectory(prefix="atf-py-rag-") as work:
        snapshot = Path(work)
        evidence = report_fingerprints(root, directory, snapshot)
        try:
            verify_publications(root)
            verified = verify_run(root, snapshot, java_executable=java_executable)
            native = json.loads((snapshot / "native.json").read_text(encoding="utf-8"))
            if type(native["exitCode"]) is not int:
                raise ValueError("Use the original pytest exit code.")
        except (
            AttributeError,
            KeyError,
            OSError,
            TypeError,
            ValueError,
            subprocess.SubprocessError,
        ) as error:
            raise ValueError(
                f"RAG-EVIDENCE: cannot reconcile the original pytest and Extent run. {error}"
            ) from error

    citations = tuple(retrieve(root, query))
    head = source_commit(root)
    if head != commit or any(citation.commit != commit for citation in citations):
        raise ValueError("RAG-EVIDENCE: Git changed during capture. Capture again.")
    if evidence != report_fingerprints(root, directory):
        raise ValueError("RAG-EVIDENCE: the original evidence changed during capture. Capture again.")
    verdict = "PASS" if native["exitCode"] == 0 else "FAIL"
    return Review(query, commit, verdict, verified["engine"], native["runId"], evidence, citations)


def replay(root: Path, review: Review) -> Review:
    root = root.resolve()
    receipts = [Path(path) for path, _ in review.evidence if Path(path).name == "native.json"]
    if len(review.evidence) != len(_REPORT_FILES) or len(receipts) != 1:
        raise ValueError("RAG-REPLAY: recapture the complete original pytest and Extent report set.")
    try:
        directory = report_directory(root, receipts[0])
        if report_fingerprints(root, directory) != review.evidence:
            raise ValueError("The original evidence fingerprints changed.")
        current = capture(root, review.query, receipts)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        raise ValueError(
            f"RAG-REPLAY: restore the captured Git sources and native evidence. {error}"
        ) from error
    if current != review:
        raise ValueError("RAG-REPLAY: restore the captured Git sources and native evidence.")
    return review


def main() -> None:
    from .core import project_root

    parser = argparse.ArgumentParser(description=__doc__)
    profile = parser.add_mutually_exclusive_group(required=True)
    profile.add_argument("--capture", nargs=2, metavar=("QUERY", "NATIVE_RECEIPT"))
    profile.add_argument("--replay", type=Path, metavar="REVIEW_JSON")
    args = parser.parse_args()
    try:
        if args.capture:
            query, receipt = args.capture
            review = capture(project_root(), query, [Path(receipt)])
        else:
            saved = json.loads(args.replay.read_text(encoding="utf-8"))
            if len(saved["evidence"]) != len(_REPORT_FILES):
                raise ValueError(
                    "RAG-REPLAY: recapture the complete original pytest and Extent report set."
                )
            saved["evidence"] = tuple(tuple(entry) for entry in saved["evidence"])
            saved["citations"] = tuple(Citation(**entry) for entry in saved["citations"])
            review = replay(project_root(), Review(**saved))
    except (KeyError, OSError, TypeError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(asdict(review), indent=2))


if __name__ == "__main__":
    main()
