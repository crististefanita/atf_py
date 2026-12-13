"""Neutral browser contract and explicit, auditable UI actions."""

from collections.abc import Callable, Sequence
from dataclasses import dataclass
from time import monotonic, monotonic_ns, perf_counter_ns, sleep
from typing import Protocol

from .api import Exchange
from .core import Comparison, http_url

OBSERVE_ELEMENT = """element => {
    const style = getComputedStyle(element);
    const box = element.getBoundingClientRect();
    return {visible: box.width > 0 && box.height > 0 && style.visibility === 'visible',
        enabled: !element.matches(':disabled') && element.getAttribute('aria-disabled') !== 'true',
        text: (element.innerText ?? element.textContent ?? '').trim(), value: element.value ?? '',
        href: element.href ?? '', display: style.display, visibility: style.visibility,
        read_only: !!element.readOnly, selected_text: element.selectedOptions?.[0]?.text.trim() ?? ''};
}"""


@dataclass(frozen=True, slots=True)
class Observation:
    count: int = 0
    visible: bool = False
    enabled: bool = False
    text: str = ""
    value: str = ""
    href: str = ""
    display: str = ""
    visibility: str = ""
    read_only: bool = False
    selected_text: str = ""


def measure_release(
    phases: list[dict], phase: str, operation: Callable[[], None]
) -> None:
    started = perf_counter_ns()
    status = "FAILED"
    try:
        operation()
        status = "COMPLETED"
    finally:
        phases.append(
            {
                "phase": phase,
                "elapsedMillis": (perf_counter_ns() - started) / 1e6,
                "status": status,
            }
        )


class Browser(Protocol):
    description: str

    def navigate(self, url: str) -> None: ...
    def click(self, selector: str) -> None: ...
    def fill(self, selector: str, value: str) -> None: ...
    def select(self, selector: str, label: str) -> None: ...
    def observe(self, selector: str) -> Observation: ...
    def current_url(self) -> str: ...
    def screenshot(self) -> bytes: ...
    def capture_traffic(self, origin: str) -> None: ...
    def traffic_marker(self) -> int: ...
    def traffic_since(self, marker: int) -> list[Exchange]: ...
    def has_pending_request(self, marker: int, method: str, path: str) -> bool: ...
    def close(self) -> None: ...


@dataclass(frozen=True, slots=True)
class NetworkValidation:
    exchange: Exchange
    comparisons: tuple[Comparison, ...]


@dataclass(frozen=True, slots=True)
class AuditEvent:
    kind: str
    title: str
    target: str
    elapsed_ns: int
    comparisons: tuple[Comparison, ...] = ()
    image: bytes = b""
    exchanges: tuple[NetworkValidation, ...] = ()


class Ui:
    def __init__(
        self, browser: Browser, audit: Callable[[AuditEvent], None], timeout: float
    ) -> None:
        self.browser = browser
        self.audit = audit
        self.timeout = timeout

    def _action(self, title: str, target: str, operation: Callable[[], None]) -> None:
        started = monotonic_ns()
        operation()
        self.audit(AuditEvent("ACTION", title, target, monotonic_ns() - started))

    def open(self, url: str) -> None:
        http_url(url, "navigation URL")
        self._action("Open page", url, lambda: self.browser.navigate(url))

    def click(self, title: str, selector: str) -> None:
        self._action(title, selector, lambda: self.browser.click(selector))

    def fill(self, title: str, selector: str, value: str) -> None:
        self._action(title, selector, lambda: self.browser.fill(selector, value))

    def select(self, title: str, selector: str, label: str) -> None:
        self._action(title, selector, lambda: self.browser.select(selector, label))

    def observe(self, selector: str) -> Observation:
        return self.browser.observe(selector)

    def wait[T](
        self, title: str, sample: Callable[[], T], accepts: Callable[[T], bool]
    ) -> T:
        deadline = monotonic() + self.timeout
        while True:
            result = sample()
            remaining = deadline - monotonic()
            if remaining >= 0 and accepts(result):
                return result
            if remaining <= 0:
                raise TimeoutError(f"Observation did not settle: {title}.")
            sleep(min(0.05, remaining))

    def validate(
        self,
        title: str,
        comparisons: Sequence[Comparison],
        network: Sequence[NetworkValidation] = (),
    ) -> None:
        if not comparisons or any(not item.comparisons for item in network):
            raise ValueError(
                "Every checkpoint and API validation needs an explicit comparison."
            )
        started = monotonic_ns()
        failed = [row.name for row in comparisons if not row.passed]
        failed.extend(
            row.name for item in network for row in item.comparisons if not row.passed
        )
        rejection = AssertionError(f"{title}: {', '.join(failed)}") if failed else None
        try:
            image = self.browser.screenshot()
        except Exception as diagnostic:
            if rejection is None:
                raise
            rejection.add_note(f"{type(diagnostic).__name__}: {diagnostic}")
            image = b""
        try:
            self.audit(
                AuditEvent(
                    "VALIDATION",
                    title,
                    title,
                    monotonic_ns() - started,
                    tuple(comparisons),
                    image,
                    tuple(network),
                )
            )
        except Exception as diagnostic:
            if rejection is not None:
                raise rejection from diagnostic
            raise
        if rejection is not None:
            raise rejection
