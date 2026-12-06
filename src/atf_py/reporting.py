"""One owned JSON-lines process connects Python to the published Extent renderer."""

import json
import os
import subprocess
from base64 import b64encode
from dataclasses import asdict, dataclass
from hashlib import file_digest
from pathlib import Path
from queue import Empty, Queue
from threading import Thread

from .core import Configuration
from .ui import AuditEvent

_FRAME_LIMIT = 16 * 1024 * 1024
_ENTRY = "com.atf.reporting.bridge.Bridge"
_REPORTING = "atf.api:atf-reporting:1.0.0-j31"
_PUBLICATION_BUDGETS = {"hello": 120, "open": 120, "close": 300, "flush": 300, "audit": 300}


def sha256(path: Path) -> str:
    with path.open("rb") as source:
        return file_digest(source, "sha256").hexdigest()


def java_command(root: Path, bridge: str, entry: str) -> list[str]:
    target = root / "bridges" / bridge / ("cli/target" if bridge == "governance" else "target")
    jars = target / "lib"
    if not (target / "classes").is_dir() or not list(jars.glob("*.jar")):
        raise ValueError(f"Build the {bridge} bridge with Maven before running its checks.")
    return ["java", "-cp", os.pathsep.join(map(str, (target / "classes", jars / "*"))), entry]


class Transport:
    def __init__(self, root: Path, timeout: float) -> None:
        self.timeout = timeout
        self.process = subprocess.Popen(
            java_command(root, "reporting", _ENTRY),
            cwd=root,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
        )
        self.requests: Queue[str | None] = Queue()
        self.responses: Queue[dict | Exception] = Queue()
        self.worker = Thread(target=self._serve, name="extent-protocol", daemon=True)
        self.worker.start()
        self.count = 0
        self.closed = False

    def _serve(self) -> None:
        assert self.process.stdin is not None and self.process.stdout is not None
        while (frame := self.requests.get()) is not None:
            try:
                self.process.stdin.write(frame)
                self.process.stdin.flush()
                response = self.process.stdout.readline(_FRAME_LIMIT + 1)
                if not response.endswith("\n") or len(response) > _FRAME_LIMIT:
                    raise ValueError("Missing or oversized response from the Extent process.")
                self.responses.put(json.loads(response))
            except Exception as error:
                self.responses.put(error)
                return

    def send(self, operation: str, **payload) -> dict:
        if self.closed:
            raise RuntimeError("The Extent transport is closed.")
        self.count += 1
        frame = json.dumps({"version": 1, "id": self.count, "op": operation, "payload": payload}) + "\n"
        if len(frame) > _FRAME_LIMIT:
            raise ValueError("The Extent request exceeds the protocol frame limit.")
        self.requests.put(frame)
        try:
            publication = _PUBLICATION_BUDGETS.get(operation, 0)
            evidence = 180 if operation in {"event", "failure"} and payload.get("screenshot") else 0
            deadline = max(self.timeout, publication, evidence)
            response = self.responses.get(timeout=deadline)
        except Empty as problem:
            error = TimeoutError(f"Extent operation '{operation}' exceeded its deadline.")
            try:
                self.close(abort=True)
            except Exception as cleanup:
                error.add_note(f"Extent process cleanup: {cleanup}")
            raise error from problem
        if isinstance(response, Exception):
            raise RuntimeError(f"Extent protocol failed during '{operation}'.") from response
        if response.get("version") != 1 or response.get("id") != self.count:
            raise ValueError("Extent returned an unexpected protocol version or request identity.")
        if response.get("ok") is not True:
            raise RuntimeError(f"Extent rejected '{operation}': {response.get('error', '')}")
        return response["result"]

    def close(self, *, abort: bool = False) -> None:
        if self.closed:
            return
        self.closed = True
        self.requests.put(None)
        try:
            if abort and self.process.poll() is None:
                self.process.kill()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)
                raise TimeoutError("Extent did not exit after its terminal response.") from None
            if not abort and self.process.returncode:
                raise RuntimeError(f"Extent process exited with status {self.process.returncode}.")
        finally:
            self.worker.join(timeout=5)
            if self.worker.is_alive():
                raise RuntimeError("The Extent transport worker did not stop.")
            for stream in (self.process.stdin, self.process.stdout):
                if stream is not None:
                    stream.close()


@dataclass(frozen=True, slots=True)
class CaseIdentity:
    test_class: str
    method: str
    title: str
    package: str = "atf.shop"


class Report:
    def __init__(self, config: Configuration, suite: str) -> None:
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
            try:
                self.transport.close(abort=True)
            except Exception as cleanup:
                error.add_note(f"Extent process cleanup: {cleanup}")
            raise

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
        try:
            closed = self.transport.send("close")
            if closed.get("inspected") is not True:
                raise ValueError("The original Extent artifact was not accepted by its publisher.")
        except BaseException as error:
            try:
                self.transport.close(abort=True)
            except Exception as cleanup:
                error.add_note(f"Extent process cleanup: {cleanup}")
            raise
        self.transport.close()
