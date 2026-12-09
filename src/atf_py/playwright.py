"""Playwright Chromium provider with one context per invocation."""

from collections import deque
from contextlib import ExitStack
from functools import partial

from playwright.sync_api import Error, sync_playwright

from .api import Exchange, Traffic
from .core import Configuration
from .ui import OBSERVE_ELEMENT, Observation, measure_release


class PlaywrightBrowser:
    def __init__(self, config: Configuration) -> None:
        self.release_phases: list[dict] = []
        with ExitStack() as stack:
            runtime = sync_playwright().start()
            stack.callback(measure_release, self.release_phases, "playwright-stop", runtime.stop)
            browser = runtime.chromium.launch(
                channel="chromium" if config.browser_binary is None else None,
                headless=config.headless,
                executable_path=config.browser_binary,
            )
            stack.callback(measure_release, self.release_phases, "browser-close", browser.close)
            context = browser.new_context(viewport={"width": config.width, "height": config.height})
            stack.callback(measure_release, self.release_phases, "context-close", context.close)
            self.page = context.new_page()
            self.page.set_default_timeout(config.timeout * 1000)
            self.cdp = context.new_cdp_session(self.page)
            self.description = f"Playwright Chromium {browser.version}"
            self.traffic = Traffic()
            self.events: deque[tuple[str, dict]] = deque(maxlen=4096)
            for event in Traffic.events:
                self.cdp.on(f"Network.{event}", partial(self._remember, event))
            self.resources = stack.pop_all()

    def _remember(self, event: str, params: dict) -> None:
        self.events.append((event, params))

    def navigate(self, url: str) -> None:
        self.page.goto(url, wait_until="domcontentloaded")

    def click(self, selector: str) -> None:
        self.page.locator(selector).first.click()

    def fill(self, selector: str, value: str) -> None:
        self.page.locator(selector).first.fill(value)

    def select(self, selector: str, label: str) -> None:
        self.page.locator(selector).first.select_option(label=label)

    def observe(self, selector: str) -> Observation:
        try:
            values = self.page.locator(selector).evaluate_all(
                f"elements => elements.length ? {{count: elements.length, ...({OBSERVE_ELEMENT})(elements[0])}} : null"
            )
        except Error as error:
            if "Execution context was destroyed" not in str(error):
                raise
            return Observation()
        return Observation(**values) if values is not None else Observation()

    def current_url(self) -> str:
        try:
            return self.page.evaluate("location.href")
        except Error as error:
            if "Execution context was destroyed" not in str(error):
                raise
            return self.page.url

    def screenshot(self) -> bytes:
        return self.page.screenshot(animations="disabled")

    def capture_traffic(self, origin: str) -> None:
        self.cdp.send("Network.enable", Traffic.options)
        self.events.clear()
        self.traffic.capture(origin)

    def _drain(self) -> None:
        self.cdp.send("Page.getFrameTree")
        for _ in range(len(self.events)):
            event, params = self.events.popleft()
            self.traffic.observe(event, params, self.cdp.send)

    def traffic_marker(self) -> int:
        self._drain()
        return self.traffic.sequence

    def traffic_since(self, marker: int) -> list[Exchange]:
        self._drain()
        return self.traffic.since(marker)

    def has_pending_request(self, marker: int, method: str, path: str) -> bool:
        self._drain()
        return self.traffic.has_pending(marker, method, path)

    def close(self) -> None:
        self.resources.close()
