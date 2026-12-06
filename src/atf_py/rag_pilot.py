"""Opt-in LangGraph pilot for reviewing a retained pytest and Extent run."""

import argparse
import json
import sqlite3
import subprocess
from contextlib import closing
from dataclasses import asdict
from hashlib import sha256
from pathlib import Path
from typing import TypedDict

from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langsmith import tracing_context

from . import rag
from .core import project_root
from .governance import runner_inputs
from .reporting import java_classpath, resolve_java_executable
from .reporting import sha256 as file_digest

_THREAD = {"configurable": {"thread_id": "atf-py-review"}}
_SCOPE = "CAPTURED_EVIDENCE_ONLY"
_CHECKPOINT_SCHEMA = 2
_INPUT_ERRORS = (OSError, ValueError, subprocess.SubprocessError)


class VerifierExecutable(TypedDict):
    path: str
    sha256: str


class PilotInputs(TypedDict):
    schema_version: int
    commit: str
    query: str
    evidence: dict[str, str]
    verifier_sha256: str
    verifier_executable: VerifierExecutable


class PilotState(TypedDict, total=False):
    inputs: PilotInputs
    citations: list[dict]
    native: dict


def _inputs(root: Path, receipt: Path, query: str) -> PilotInputs:
    executable = resolve_java_executable()
    directory = rag.report_directory(root, receipt)
    values = runner_inputs(root)
    classes, libraries = java_classpath(root, "reporting")
    for path in (*classes.rglob("*"), *libraries.glob("*.jar")):
        if path.is_file():
            values[path.relative_to(root).as_posix()] = file_digest(path)
    return {
        "schema_version": _CHECKPOINT_SCHEMA,
        "verifier_executable": {"path": str(executable), "sha256": file_digest(executable)},
        "commit": rag.source_commit(root),
        "query": query,
        "evidence": dict(rag.report_fingerprints(root, directory)),
        "verifier_sha256": sha256(json.dumps(values, sort_keys=True).encode("utf-8")).hexdigest(),
    }


def _require_same_inputs(root: Path, receipt: Path, query: str, expected: PilotInputs) -> None:
    try:
        current = _inputs(root, receipt, query)
    except _INPUT_ERRORS as error:
        raise ValueError(f"PILOT-INPUT-CHANGED: restore the captured review inputs. {error}") from error
    if current != expected:
        changed = ", ".join(key for key in current if current[key] != expected.get(key))
        raise ValueError(f"PILOT-INPUT-CHANGED: restore the captured review inputs ({changed}).")


def _checkpoint_path(root: Path, path: Path) -> Path:
    if path.is_symlink() or path.resolve().is_relative_to(root) or not path.parent.is_dir():
        raise ValueError("PILOT-CHECKPOINT: choose a file in an existing directory outside the checkout.")
    return path.resolve()


def review(root: Path, mode: str, checkpoint: Path, receipt: Path, query: str) -> dict:
    root = root.resolve()
    checkpoint = _checkpoint_path(root, checkpoint)
    if mode not in {"pause", "resume"}:
        raise ValueError("Choose pause or resume.")
    if not query.strip() or len(query) > 500:
        raise ValueError("Use a nonempty query of at most 500 characters.")

    def retrieve(state: PilotState) -> PilotState:
        citations = [asdict(citation) for citation in rag.retrieve(root, query)]
        _require_same_inputs(root, receipt, query, state["inputs"])
        return {"citations": citations}

    def verify(state: PilotState) -> PilotState:
        try:
            executable = Path(state["inputs"]["verifier_executable"]["path"])
            native = rag.capture(root, query, [receipt], java_executable=executable)
        except _INPUT_ERRORS as error:
            _require_same_inputs(root, receipt, query, state["inputs"])
            raise ValueError(f"PILOT-NATIVE: {error}") from error
        _require_same_inputs(root, receipt, query, state["inputs"])
        if (
            native.commit != state["inputs"]["commit"]
            or dict(native.evidence) != state["inputs"]["evidence"]
            or [asdict(citation) for citation in native.citations] != state["citations"]
        ):
            raise ValueError(
                "PILOT-INPUT-CHANGED: native review differs from the saved citations or evidence."
            )
        return {
            "native": {"verdict": native.native_verdict, "engine": native.engine, "run_id": native.run_id}
        }

    if mode == "pause":
        inputs = _inputs(root, receipt, query)
        try:
            checkpoint.touch(mode=0o600, exist_ok=False)
        except FileExistsError as error:
            raise ValueError("PILOT-CHECKPOINT: choose a new file to pause a review.") from error
    elif not checkpoint.is_file():
        raise ValueError("PILOT-CHECKPOINT: supply the existing checkpoint from pause.")

    with (
        tracing_context(enabled=False),
        closing(sqlite3.connect(checkpoint.as_uri() + "?mode=rw", uri=True, check_same_thread=False)) as db,
    ):
        db.execute("PRAGMA trusted_schema = OFF")
        graph = (
            StateGraph(PilotState)
            .add_node("retrieve", retrieve)
            .add_node("verify", verify)
            .add_edge(START, "retrieve")
            .add_edge("retrieve", "verify")
            .add_edge("verify", END)
            .compile(
                checkpointer=SqliteSaver(db, serde=JsonPlusSerializer(allowed_msgpack_modules=[])),
                interrupt_before=["verify"],
            )
        )
        if mode == "pause":
            graph.invoke({"inputs": inputs}, _THREAD, durability="sync")

        snapshot = graph.get_state(_THREAD)
        state = snapshot.values
        paused = snapshot.next == ("verify",) and "native" not in state
        completed = not snapshot.next and "native" in state
        if not (paused or (completed and mode == "resume")) or not isinstance(state.get("inputs"), dict):
            raise ValueError(
                "PILOT-CHECKPOINT: pause again in a new file to capture the complete boundary."
            )
        if state["inputs"].get("schema_version") != _CHECKPOINT_SCHEMA:
            raise ValueError("PILOT-CHECKPOINT: pause again in a new file to pin the verifier executable.")
        if not isinstance(state.get("citations"), list):
            raise ValueError("PILOT-CHECKPOINT: restore the saved citation state.")

        _require_same_inputs(root, receipt, query, state["inputs"])
        result = {
            "scope": _SCOPE,
            "commit": state["inputs"]["commit"],
            "citations": state["citations"],
            "evidence": state["inputs"]["evidence"],
            "verifier_executable": state["inputs"]["verifier_executable"],
        }
        if mode == "pause":
            return {**result, "state": "PAUSED", "next": "verify"}

        if paused:
            native = graph.invoke(None, snapshot.config, durability="sync").get("native")
        else:
            native = verify(state)["native"]
            if native != state["native"]:
                raise ValueError("PILOT-CHECKPOINT: the saved verdict differs from native verification.")
        if not native:
            raise ValueError("PILOT-CHECKPOINT: native verification did not finish.")
        disposition = "HUMAN_REVIEW" if native["verdict"] == "PASS" else "NATIVE_REFUSAL"
        return {**result, "state": disposition, "native": native}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pause", "resume"))
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--query", required=True)
    args = parser.parse_args()
    try:
        result = review(project_root(), args.mode, args.checkpoint, args.receipt, args.query)
    except (*_INPUT_ERRORS, sqlite3.Error) as error:
        parser.exit(2, f"{error}\n")
    print(json.dumps(result, indent=2))
    if result["state"] == "NATIVE_REFUSAL":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
