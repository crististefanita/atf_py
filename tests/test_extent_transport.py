"""Exercise Extent transport cleanup with a real, local child process."""

import sys
from threading import Event

import pytest

from atf_py import reporting

_CHILD = """
import json
import sys
import time

request = json.loads(sys.stdin.buffer.readline())
sys.stderr.write("private child diagnostic\\n" * 4096)
sys.stderr.flush()
print(json.dumps({"version": 1, "id": request["id"], "ok": True, "result": {}}), flush=True)
mode = sys.argv[1]
if mode in {"normal", "nonzero"}:
    sys.stdin.buffer.read()
    sys.exit(9 if mode == "nonzero" else 0)
if mode == "blocked-write":
    time.sleep(20)
request = json.loads(sys.stdin.buffer.readline())
if mode == "partial":
    sys.stdout.write('{"version":1,')
    sys.stdout.flush()
elif mode == "wrong-id":
    print(json.dumps({"version": 1, "id": request["id"] + 1, "ok": True, "result": {}}), flush=True)
    sys.stdin.buffer.read()
elif mode == "rejected":
    print(json.dumps({"version": 1, "id": request["id"], "ok": False, "error": "controlled rejection"}), flush=True)
    request = json.loads(sys.stdin.buffer.readline())
    print(json.dumps({"version": 1, "id": request["id"], "ok": True, "result": {}}), flush=True)
    sys.stdin.buffer.read()
else:
    sys.stdin.buffer.read()
"""


def _transport(tmp_path, monkeypatch, mode):
    monkeypatch.setattr(reporting, "java_command", lambda *_: [sys.executable, "-c", _CHILD, mode])
    return reporting.Transport(tmp_path, 2.0)


def _assert_released(transport):
    assert transport.process.poll() is not None
    assert not transport.worker.is_alive()
    assert not transport.diagnostics.is_alive()
    assert transport.process.stdin.closed
    assert transport.process.stdout.closed
    assert transport.process.stderr.closed


def test_extent_close_sends_eof_and_drains_diagnostics(tmp_path, monkeypatch):
    transport = _transport(tmp_path, monkeypatch, "normal")
    try:
        assert transport.send("hello") == {}
        transport.close()
        transport.close()
        assert transport.stderr_bytes > 65_536
        _assert_released(transport)
    finally:
        transport.abort(RuntimeError("Test cleanup"))


@pytest.mark.parametrize(
    ("mode", "failure_type", "message"),
    [
        ("silent", TimeoutError, "exceeded its deadline"),
        ("blocked-write", TimeoutError, "exceeded its deadline"),
        ("partial", RuntimeError, "protocol failed"),
        ("wrong-id", ValueError, "unexpected protocol version or request identity"),
    ],
)
def test_extent_aborts_a_broken_exchange(tmp_path, monkeypatch, mode, failure_type, message):
    transport = _transport(tmp_path, monkeypatch, mode)
    try:
        transport.send("hello")
        if failure_type is TimeoutError:
            transport.timeout = 0.25
        payload = {"value": "x" * (1024 * 1024)} if mode == "blocked-write" else {}
        with pytest.raises(failure_type, match=message) as rejected:
            transport.send("probe", **payload)
        if mode == "partial":
            assert isinstance(rejected.value.__cause__, ValueError)
        notes = " ".join(rejected.value.__notes__)
        assert "stderr bytes withheld" in notes
        assert "private child diagnostic" not in notes
        _assert_released(transport)
        with pytest.raises(RuntimeError, match="transport is closed"):
            transport.send("probe")
    finally:
        transport.abort(RuntimeError("Test cleanup"))


def test_valid_extent_rejection_keeps_the_protocol_available(tmp_path, monkeypatch):
    transport = _transport(tmp_path, monkeypatch, "rejected")
    try:
        transport.send("hello")
        with pytest.raises(RuntimeError, match="controlled rejection"):
            transport.send("probe")
        assert transport.send("follow-up") == {}
        transport.close()
        _assert_released(transport)
    finally:
        transport.abort(RuntimeError("Test cleanup"))


def test_extent_retains_the_exit_status_on_graceful_cleanup(tmp_path, monkeypatch):
    transport = _transport(tmp_path, monkeypatch, "nonzero")
    try:
        transport.send("hello")
        with pytest.raises(RuntimeError, match="exited with status 9"):
            transport.close()
        _assert_released(transport)
    finally:
        transport.abort(RuntimeError("Test cleanup"))


def test_extent_closes_raw_pipes_even_if_the_worker_outlives_the_budget(tmp_path, monkeypatch):
    release = Event()
    monkeypatch.setattr(reporting, "_SHUTDOWN_TIMEOUT", 1.0)
    monkeypatch.setattr(reporting.Transport, "_serve", lambda _: release.wait())
    transport = _transport(tmp_path, monkeypatch, "normal")
    try:
        with pytest.raises(RuntimeError, match="extent-protocol worker did not stop"):
            transport.close(abort=True)
        assert transport.process.poll() is not None
        assert transport.process.stdin.closed
        assert transport.process.stdout.closed
        assert transport.process.stderr.closed
    finally:
        release.set()
        transport.worker.join(timeout=5)
        transport.abort(RuntimeError("Test cleanup"))
    _assert_released(transport)
