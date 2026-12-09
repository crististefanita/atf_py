"""One owned JSON-lines process connects Python to the published Extent renderer."""

import json
import os
import subprocess
from base64 import b64encode
from dataclasses import asdict, dataclass
from hashlib import file_digest
from io import BufferedReader, BufferedWriter
from pathlib import Path
from queue import Empty, Queue
from shutil import which
from threading import Thread
from time import monotonic, perf_counter_ns

from ..core import Configuration
from ..ui import AuditEvent

_FRAME_LIMIT = 16 * 1024 * 1024
_SHUTDOWN_TIMEOUT = 5.0
_ENTRY = "com.atf.reporting.bridge.Bridge"
_REPORTING = "atf.api:atf-reporting:1.0.0-j31"
_PUBLICATION_BUDGETS = {
    "hello": 120,
    "open": 120,
    "close": 300,
    "flush": 300,
    "audit": 300,
}


def sha256(path: Path) -> str:
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def java_classpath(root: Path, bridge: str) -> tuple[Path, Path]:
    target = root / "bridges" / bridge / ("cli/target" if bridge == "governance" else "target")
    classes, jars = target / "classes", target / "lib"
    if not classes.is_dir() or not list(jars.glob("*.jar")):
        raise ValueError(f"Build the {bridge} bridge with Maven before running its checks.")
    return classes, jars


def resolve_java_executable() -> Path:
    executable = which("java.exe" if os.name == "nt" else "java")
    if executable is None:
        raise FileNotFoundError("Set PATH to the Java executable for the reporting verifier.")
    return Path(executable).resolve(strict=True)


def java_command(root: Path, bridge: str, entry: str, *, java_executable: Path | None = None) -> list[str]:
    classes, jars = java_classpath(root, bridge)
    launcher = "java" if java_executable is None else str(java_executable)
    return [launcher, "-cp", os.pathsep.join(map(str, (classes, jars / "*"))), entry]


class Transport:
    def __init__(self, root: Path, timeout: float) -> None:
        self.timeout = timeout
        self.process = subprocess.Popen(
            java_command(root, "reporting", _ENTRY),
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            bufsize=0,
        )
        self.requests: Queue[bytes | None] = Queue()
        self.responses: Queue[dict | Exception] = Queue()
        self.count = 0
        self.closed = False
        self.stderr_bytes = 0
        self.worker = Thread(target=self._serve, name="extent-protocol", daemon=True)
        self.diagnostics = Thread(target=self._drain_stderr, name="extent-stderr", daemon=True)
        try:
            self.worker.start()
            self.diagnostics.start()
        except BaseException as error:
            self.abort(error)
            raise

    def _serve(self) -> None:
        assert self.process.stdin is not None and self.process.stdout is not None
        try:
            with (
                BufferedWriter(self.process.stdin) as requests,
                BufferedReader(self.process.stdout) as responses,
            ):
                while (frame := self.requests.get()) is not None:
                    requests.write(frame)
                    requests.flush()
                    response = responses.readline(_FRAME_LIMIT + 1)
                    if not response.endswith(b"\n") or len(response) > _FRAME_LIMIT:
                        raise ValueError("Missing or oversized response from the Extent process.")
                    self.responses.put(json.loads(response.decode("utf-8")))
        except Exception as error:
            if not self.closed:
                self.responses.put(error)

    def _drain_stderr(self) -> None:
        assert self.process.stderr is not None
        try:
            while chunk := self.process.stderr.read(4096):
                self.stderr_bytes += len(chunk)
        except (OSError, ValueError):
            # Shutdown can close this pipe while the reader is still waiting.
            return

    def send(self, operation: str, **payload) -> dict:
        if self.closed:
            raise RuntimeError("The Extent transport is closed.")
        self.count += 1
        frame = json.dumps({"version": 1, "id": self.count, "op": operation, "payload": payload}) + "\n"
        if len(frame) > _FRAME_LIMIT:
            raise ValueError("The Extent request exceeds the protocol frame limit.")
        self.requests.put(frame.encode("utf-8"))
        try:
            publication = _PUBLICATION_BUDGETS.get(operation, 0)
            evidence = 180 if operation in {"event", "failure"} and payload.get("screenshot") else 0
            deadline = max(self.timeout, publication, evidence)
            response = self.responses.get(timeout=deadline)
        except Empty as problem:
            error = TimeoutError(f"Extent operation '{operation}' exceeded its deadline.")
            self.abort(error)
            raise error from problem
        try:
            if isinstance(response, Exception):
                raise RuntimeError(f"Extent protocol failed during '{operation}'.") from response
            if (
                not isinstance(response, dict)
                or response.get("version") != 1
                or response.get("id") != self.count
            ):
                raise ValueError("Extent returned an unexpected protocol version or request identity.")
            if type(response.get("ok")) is not bool or (
                response["ok"] and not isinstance(response.get("result"), dict)
            ):
                raise ValueError("Extent returned an invalid response envelope.")
        except (RuntimeError, ValueError) as error:
            self.abort(error)
            raise
        if not response["ok"]:
            raise RuntimeError(f"Extent rejected '{operation}': {response.get('error', '')}")
        return response["result"]

    def abort(self, failure: BaseException) -> None:
        if self.closed:
            return
        try:
            self.close(abort=True)
        except Exception as cleanup:
            failure.add_note(f"Extent process cleanup: {cleanup}")
            for note in getattr(cleanup, "__notes__", ()):
                failure.add_note(note)
        if self.stderr_bytes:
            failure.add_note(f"Extent diagnostics: {self.stderr_bytes} stderr bytes withheld.")

    def _stop_process(self, abort: bool) -> None:
        if abort and self.process.poll() is None:
            self.process.kill()
        try:
            self.process.wait(timeout=_SHUTDOWN_TIMEOUT)
        except subprocess.TimeoutExpired as cause:
            failure = TimeoutError("Extent did not exit within its shutdown deadline.")
            try:
                self.process.kill()
                self.process.wait(timeout=_SHUTDOWN_TIMEOUT)
            except Exception as cleanup:
                failure.add_note(f"Extent forced shutdown: {cleanup}")
            raise failure from cause
        if not abort and self.process.returncode:
            raise RuntimeError(f"Extent process exited with status {self.process.returncode}.")

    def close(self, *, abort: bool = False) -> None:
        if self.closed:
            return
        self.closed = True
        self.requests.put(None)
        failures: list[BaseException] = []
        try:
            self._stop_process(abort)
        except BaseException as error:
            failures.append(error)

        deadline = monotonic() + _SHUTDOWN_TIMEOUT
        for worker in (self.worker, self.diagnostics):
            if worker.ident is not None:
                try:
                    worker.join(timeout=max(0.0, deadline - monotonic()))
                except BaseException as error:
                    failures.append(error)
            if worker.is_alive():
                failures.append(RuntimeError(f"The {worker.name} worker did not stop."))

        # Close the raw pipes even if a worker outlived its budget. The worker's
        # buffered wrappers never own this part of shutdown.
        for stream in (self.process.stdin, self.process.stdout, self.process.stderr):
            if stream is not None:
                try:
                    stream.close()
                except Exception as error:
                    failures.append(error)

        if failures:
            failure, *additional = failures
            for error in additional:
                failure.add_note(f"Extent process cleanup: {error}")
            if not abort and self.stderr_bytes:
                failure.add_note(f"Extent diagnostics: {self.stderr_bytes} stderr bytes withheld.")
            raise failure


@dataclass(frozen=True, slots=True)
class CaseIdentity:
    test_class: str
    method: str
    title: str
    package: str = "atf.shop"


class Report:
    def __init__(self, config: Configuration, suite: str) -> None:
        started = perf_counter_ns()
        self.engine = config.engine
        self.invocations: list[dict] = []
        self.transport = Transport(config.root, max(config.timeout, 45))
        try:
            info = self.transport.send("hello")
            published = config.root / "lib/atf-reporting-1.0.0-j31.jar"
            manifest = json.loads((config.root / "lib/publications.json").read_text(encoding="utf-8"))
            if (
                info.get("protocol") != 1
                or info.get("coordinate") != _REPORTING
                or info.get("jarSha256") != sha256(published)
                or info.get("jarSha256") != manifest["reporting"]["jarSha256"]
            ):
                raise ValueError("The loaded Extent JAR differs from the declared shared publication.")
            response = self.transport.send(
                "open",
                root=str(config.root),
                engine=config.engine,
                headless=config.headless,
                timeoutNanos=config.timeout * 1_000_000_000,
                width=config.width,
                height=config.height,
                baseUrl=config.base_url,
                directory=str(config.reports),
                suite=suite,
            )
            self.path = Path(response["path"]).resolve()
            if self.path.parent.parent != config.reports or self.path.name != "extent-report.html":
                raise ValueError("The returned Extent path does not belong to this run.")
        except BaseException as error:
            self.transport.abort(error)
            raise
        self.open_millis = (perf_counter_ns() - started) / 1e6

    def case(self, identity: CaseIdentity) -> None:
        self.transport.send(
            "case",
            testClass=identity.test_class,
            testPackage=identity.package,
            title=identity.title,
            method=identity.method,
        )

    def event(self, event: AuditEvent) -> None:
        exchanges = []
        for item in event.exchanges:
            row = item.exchange
            exchanges.append(
                {
                    "method": row.method,
                    "url": row.url,
                    "status": row.status,
                    "sequence": row.sequence,
                    "contentType": row.content_type,
                    "elapsedNanos": row.elapsed_ns,
                    "requestJson": row.request_json,
                    "responseJson": row.response_json,
                    "comparisons": [asdict(comparison) for comparison in item.comparisons],
                }
            )
        self.transport.send(
            "event",
            kind=event.kind,
            title=event.title,
            target=event.target,
            elapsedNanos=event.elapsed_ns,
            screenshot=b64encode(event.image).decode("ascii"),
            comparisons=[asdict(row) for row in event.comparisons],
            exchanges=exchanges,
        )

    def failure(self, title: str, error: BaseException, image: bytes = b"") -> None:
        self.transport.send(
            "failure",
            title=title,
            failure=f"{type(error).__name__}: {error}",
            screenshot=b64encode(image).decode("ascii"),
        )

    def close(self) -> None:
        started = perf_counter_ns()
        try:
            closed = self.transport.send("close")
            if closed.get("inspected") is not True:
                raise ValueError("The original Extent artifact was not accepted by its publisher.")
        except BaseException as error:
            self.transport.abort(error)
            raise
        self.transport.close()
        if self.invocations:
            receipt = {
                "schemaVersion": 2,
                "engine": self.engine,
                "clock": "perf_counter_ns",
                "reportOpenMillis": self.open_millis,
                "reportCloseMillis": (perf_counter_ns() - started) / 1e6,
                "invocations": self.invocations,
            }
            with self.path.with_name("lifecycle.json").open("x", encoding="utf-8") as file:
                file.write(json.dumps(receipt, indent=2) + "\n")
