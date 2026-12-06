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

_WORDS = re.compile(r"[a-zA-Z][a-zA-Z_]{1,39}")
_ROOTS = {"src", "tests", "docs", "config"}
_SUFFIXES = {".md", ".py", ".toml", ".properties"}


def _git(root: Path, *args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=root, check=True, timeout=30, capture_output=True).stdout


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
    commit = _git(root, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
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
    evidence: tuple[tuple[str, str], ...]
    citations: tuple[Citation, ...]


def _inputs(root: Path, files: Iterable[Path]) -> tuple[tuple[str, str], ...]:
    rows = []
    for file in files:
        resolved = (root / file).resolve(strict=True)
        if (
            not resolved.is_relative_to(root)
            or not resolved.is_file()
            or resolved.stat().st_size > 32_000_000
        ):
            raise ValueError("RAG-EVIDENCE: select a bounded file inside the project.")
        rows.append((resolved.relative_to(root).as_posix(), sha256(resolved.read_bytes()).hexdigest()))
    if not rows or len(set(rows)) != len(rows):
        raise ValueError("RAG-EVIDENCE: supply a unique inventory of native evidence.")
    return tuple(sorted(rows))


def capture(root: Path, query: str, files: Iterable[Path]) -> Review:
    root = root.resolve()
    paths = tuple(files)
    evidence = _inputs(root, paths)
    if len(paths) != 1:
        raise ValueError("RAG-EVIDENCE: capture one native pytest receipt per review.")
    native = json.loads((root / paths[0]).read_text(encoding="utf-8"))
    if native.get("runner") != "pytest" or type(native.get("exitCode")) is not int:
        raise ValueError(
            "RAG-EVIDENCE: capture the original pytest receipt with its native process verdict."
        )
    verdict = "PASS" if native["exitCode"] == 0 else "FAIL"
    citations = tuple(retrieve(root, query))
    commit = _git(root, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    if any(citation.commit != commit for citation in citations) or evidence != _inputs(root, paths):
        raise ValueError("RAG-EVIDENCE: Git or the evidence changed during capture. Capture again.")
    return Review(query, commit, verdict, evidence, citations)


def replay(root: Path, review: Review) -> Review:
    try:
        current = capture(root, review.query, [Path(path) for path, _ in review.evidence])
    except (OSError, ValueError) as error:
        raise ValueError("RAG-REPLAY: restore the captured Git sources and native evidence.") from error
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
    if args.capture:
        query, receipt = args.capture
        review = capture(project_root(), query, [Path(receipt)])
    else:
        saved = json.loads(args.replay.read_text(encoding="utf-8"))
        saved["evidence"] = tuple(tuple(entry) for entry in saved["evidence"])
        saved["citations"] = tuple(Citation(**entry) for entry in saved["citations"])
        review = replay(project_root(), Review(**saved))
    print(json.dumps(asdict(review), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
