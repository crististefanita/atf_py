"""Bounded HTTP and passive Chromium network evidence shared by both providers."""

import asyncio
import json
import re
from base64 import b64decode
from collections import deque
from dataclasses import dataclass
from time import monotonic_ns
from typing import Any, ClassVar, Protocol
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import httpx

from .core import http_url

_LIMIT = 65_536
_PRIVATE = re.compile(
    r"password|token|secret|authorization|cookie|email|phone|card|cvv|first.?name|last.?name", re.I
)


async def exchange(method: str, url: str, timeout: float, payload: object = None) -> tuple[int, Any]:
    http_url(url, "request URL")
    if not 0 < timeout <= 300:
        raise ValueError("HTTP timeout must be greater than zero and at most 300 seconds.")
    async with asyncio.timeout(timeout), httpx.AsyncClient(follow_redirects=False) as client:
        async with client.stream(method, url, json=payload) as response:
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


class Traffic:
    events = ("requestWillBeSent", "responseReceived", "loadingFinished", "loadingFailed")
    options: ClassVar[dict] = {
        "maxTotalBufferSize": 8 * 1024 * 1024,
        "maxResourceBufferSize": _LIMIT,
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
        identity = params.get("requestId")
        if self.origin is None or not isinstance(identity, str):
            return
        if event == "requestWillBeSent":
            self.pending.pop(identity, None)
            request = params.get("request", {})
            url = request.get("url", "")
            if _origin(url) != self.origin:
                return
            parts = urlsplit(url)
            if parts.username is not None or parts.password is not None:
                return
            query = urlencode(
                [
                    (key, "[redacted]" if _PRIVATE.search(key) else value)
                    for key, value in parse_qsl(parts.query, keep_blank_values=True)
                ]
            )
            self.sequence += 1
            self.pending[identity] = _Pending(
                self.sequence,
                request.get("method", "GET"),
                urlunsplit(parts._replace(query=query, fragment="")),
                safe_json(request.get("postData", "")),
                monotonic_ns(),
            )
            if len(self.pending) > 512:
                self.pending.pop(next(iter(self.pending)))
            return
        request = self.pending.get(identity)
        if request is None:
            return
        if event == "responseReceived":
            request.status = int(params["response"]["status"])
            request.media = params["response"].get("mimeType", "")
            return
        self.pending.pop(identity)
        if event == "loadingFailed":
            self.issues.append((request.sequence, "Browser request did not complete."))
            return
        if request.status < 100:
            return
        body = ""
        if "json" in request.media.lower():
            try:
                result = cdp("Network.getResponseBody", {"requestId": identity})
                original = result["body"]
                if result["base64Encoded"] and len(original) <= 87_384:
                    original = b64decode(original, validate=True).decode("utf-8")
                body = safe_json(original)
            except Exception:
                self.issues.append((request.sequence, "Browser JSON was unavailable after completion."))
        self.completed.append(
            Exchange(
                request.sequence,
                request.method,
                request.url,
                request.status,
                request.body,
                body,
                request.media,
                monotonic_ns() - request.started,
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
