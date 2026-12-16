"""Bounded HTTP and passive Chromium network evidence shared by both providers."""

import asyncio
import json
import re
from base64 import b64decode
from collections import deque
from dataclasses import dataclass
from enum import StrEnum
from time import monotonic_ns
from typing import Any, ClassVar, Protocol
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx

from .core import http_url

_LIMIT = 65_536
_PENDING_LIMIT = 256
_OBSERVATIONS = 2
_PRIVATE = re.compile(
    r"password|token|secret|authorization|cookie|email|phone|card|cvv|first.?name|last.?name",
    re.IGNORECASE,
)


async def exchange(method: str, url: str, timeout: float, payload: object = None) -> tuple[int, Any]:
    http_url(url, "request URL")
    if not 0 < timeout <= 300:
        raise ValueError("HTTP timeout must be greater than zero and at most 300 seconds.")
    async with (
        asyncio.timeout(timeout),
        httpx.AsyncClient(follow_redirects=False) as client,
        client.stream(method, url, json=payload) as response,
    ):
        data = bytearray()
        async for chunk in response.aiter_bytes(chunk_size=8192):
            data.extend(chunk)
            if len(data) > _LIMIT:
                raise ValueError("HTTP response exceeds the evidence limit.")
        kind = response.headers.get("content-type", "").lower()
        return response.status_code, json.loads(data) if data and "json" in kind else None


def _redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: "[redacted]" if _PRIVATE.search(key) else _redact(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_redact(item) for item in value]
    return value


def safe_json(raw: str) -> str:
    if not raw or len(raw.encode("utf-8")) > _LIMIT:
        return ""
    try:
        return json.dumps(_redact(json.loads(raw)), separators=(",", ":"), ensure_ascii=False)
    except (ValueError, RecursionError):
        return ""


def _origin(url: str) -> tuple[str, str | None, int]:
    parts = urlsplit(url)
    return parts.scheme, parts.hostname, parts.port or (443 if parts.scheme == "https" else 80)


@dataclass(frozen=True, slots=True)
class Exchange:
    sequence: int
    method: str
    url: str
    status: int
    request_json: str
    response_json: str
    content_type: str
    elapsed_ns: int

    @property
    def path(self) -> str:
        return urlsplit(self.url).path


class Cdp(Protocol):
    def __call__(self, method: str, params: dict) -> dict: ...


@dataclass(slots=True)
class _Pending:
    sequence: int
    method: str
    url: str
    body: str
    started: int
    status: int = 0
    media: str = ""
    ended: int | None = None
    reads: int = 0
    metadata_observations: int = 0


class NetworkEvent(StrEnum):
    REQUEST = "requestWillBeSent"
    RESPONSE = "responseReceived"
    FINISHED = "loadingFinished"
    FAILED = "loadingFailed"


class Traffic:
    events = tuple(NetworkEvent)
    options: ClassVar[dict] = {
        "maxTotalBufferSize": 8 * 1024 * 1024,
        "maxResourceBufferSize": 256 * 1024,
        "maxPostDataSize": 256 * 1024,
        "enableDurableMessages": True,
    }

    def __init__(self) -> None:
        self.origin: tuple[str, str | None, int] | None = None
        self.sequence = 0
        self.pending: dict[str, _Pending] = {}
        self.completed: deque[Exchange] = deque(maxlen=512)
        self.issues: deque[tuple[int, str]] = deque(maxlen=128)

    def capture(self, url: str) -> None:
        self.origin = _origin(http_url(url, "traffic origin"))
        self.pending.clear()
        self.completed.clear()
        self.issues.clear()

    def observe(self, event: str, params: dict, cdp: Cdp) -> None:
        self.accept(event, params)
        if event == NetworkEvent.FINISHED:
            identity = params.get("requestId")
            if isinstance(identity, str) and (request := self.pending.get(identity)) is not None:
                self._settle(identity, request, cdp)

    def accept(self, event: str, params: dict) -> None:
        identity = params.get("requestId")
        if self.origin is None or not isinstance(identity, str) or not identity:
            return
        if event == NetworkEvent.REQUEST:
            self._track(identity, params.get("request", {}))
            return
        request = self.pending.get(identity)
        if request is None:
            return
        if event == NetworkEvent.RESPONSE:
            response = params["response"]
            status = response["status"]
            request.status = int(status) if status == int(status) and 100 <= status <= 599 else 0
            request.media = response.get("mimeType", "")
        elif event == NetworkEvent.FINISHED:
            request.ended = monotonic_ns()
        elif event == NetworkEvent.FAILED:
            self.pending.pop(identity)
            self.issues.append((request.sequence, "Browser request did not complete."))
            if request.status:
                request.ended = monotonic_ns()
                self._complete(request, '{"capture":"unavailable"}')

    def _track(self, identity: str, request: dict) -> None:
        previous = self.pending.pop(identity, None)
        if previous is not None:
            self.issues.append((previous.sequence, "Browser reused the request ID before completion."))
        url = request.get("url", "")
        if _origin(url) != self.origin:
            return
        parts = urlsplit(url)
        if parts.username is not None or parts.password is not None:
            return
        if len(self.pending) >= _PENDING_LIMIT:
            raise RuntimeError("Pending traffic capture exceeded its budget.")
        query = urlencode(
            [
                (key, "[redacted]" if _PRIVATE.search(key) else value)
                for key, value in parse_qsl(parts.query, keep_blank_values=True)
            ]
        )
        self.sequence += 1
        self.pending[identity] = _Pending(
            self.sequence,
            request.get("method", "GET").upper(),
            urlunsplit(parts._replace(query=query, fragment="")),
            safe_json(request.get("postData", ""))
            if "postData" in request or not request.get("hasPostData")
            else '{"capture":"unavailable"}',
            monotonic_ns(),
        )

    def flush(self, cdp: Cdp) -> None:
        for identity, request in tuple(self.pending.items()):
            self._settle(identity, request, cdp)

    def _settle(self, identity: str, request: _Pending, cdp: Cdp) -> None:
        if request.ended is None or self.pending.get(identity) is not request:
            return
        if not request.status:
            request.metadata_observations += 1
            if request.metadata_observations >= _OBSERVATIONS:
                self.pending.pop(identity)
                self.issues.append((request.sequence, "Browser response metadata was unavailable."))
            return
        body = ""
        if "json" in request.media.lower():
            request.reads += 1
            try:
                result = cdp("Network.getResponseBody", {"requestId": identity})
                original = result["body"]
                if not isinstance(original, str):
                    raise TypeError("Original response body is absent.")
                if result.get("base64Encoded"):
                    if len(original) > ((_LIMIT + 2) // 3) * 4:
                        raise ValueError("Original response exceeds the evidence budget.")
                    original = b64decode(original, validate=True).decode("utf-8")
                body = safe_json(original)
            except Exception:  # The CDP port reports SDK-specific body failures.
                if self.pending.get(identity) is not request or request.reads < _OBSERVATIONS:
                    return
                self.issues.append((request.sequence, "Browser JSON was unavailable after completion."))
                body = '{"capture":"unavailable"}'
        if self.pending.get(identity) is request:
            self.pending.pop(identity)
            self._complete(request, body)

    def _complete(self, request: _Pending, body: str) -> None:
        self.completed.append(
            Exchange(
                request.sequence,
                request.method,
                request.url,
                request.status,
                request.body,
                body,
                request.media,
                max(0, (request.ended or request.started) - request.started),
            )
        )

    def since(self, marker: int) -> list[Exchange]:
        return sorted(
            (entry for entry in self.completed if entry.sequence > marker), key=lambda row: row.sequence
        )

    def has_pending(self, marker: int, method: str, path: str) -> bool:
        return any(
            request.sequence > marker and request.method == method and urlsplit(request.url).path == path
            for request in self.pending.values()
        )
