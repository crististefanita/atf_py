"""Playwright Chromium provider with one context per invocation."""

from contextlib import ExitStack
from functools import partial

from playwright.sync_api import CDPSession, Error, sync_playwright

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
            self._browser = browser
            self._context = context
            self.description = f"Playwright Chromium {browser.version}"
            self.traffic = Traffic()
            self._page_cdp: CDPSession | None = None
            self._browser_cdp: CDPSession | None = None
            self._event_failure: Exception | None = None
            self._closed = False
            self.resources = stack.pop_all()

    def _accept(self, traffic: Traffic, event: str, params: dict) -> None:
        if self._event_failure is not None:
            return
        try:
            traffic.accept(event, params)
        except Exception as failure:  # noqa: BLE001 - Surface callback failures at the next observation.
            self._event_failure = failure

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
        pump = getattr(self, "_browser_cdp", None)
        if pump is not None:
            pump.send("Browser.getVersion")
        return self.page.url

    def screenshot(self) -> bytes:
        return self.page.screenshot(animations="disabled")

    def capture_traffic(self, origin: str) -> None:
        if self._closed or self._page_cdp is not None:
            raise RuntimeError("Browser is closed or traffic capture is already active.")
        traffic = Traffic()
        traffic.capture(origin)
        page_cdp = self._context.new_cdp_session(self.page)
        browser_cdp = None
        try:
            for event in Traffic.events:
                page_cdp.on(f"Network.{event}", partial(self._accept, traffic, event))
            page_cdp.send("Network.enable", Traffic.options)
            browser_cdp = self._browser.new_browser_cdp_session()
            browser_cdp.send("Browser.getVersion")
            if self._event_failure is not None:
                raise self._event_failure
        except BaseException as failure:
            self._close_sessions((page_cdp, browser_cdp), failure)
            self._event_failure = None
            raise
        self._page_cdp = page_cdp
        self._browser_cdp = browser_cdp
        self.traffic = traffic

    def _drain(self) -> None:
        if self._page_cdp is None or self._browser_cdp is None:
            return
        self._browser_cdp.send("Browser.getVersion")
        if self._event_failure is not None:
            raise self._event_failure
        self.traffic.flush(self._page_cdp.send)
        if self._event_failure is not None:
            raise self._event_failure

    def traffic_marker(self) -> int:
        self._drain()
        return self.traffic.sequence

    def traffic_since(self, marker: int) -> list[Exchange]:
        self._drain()
        return self.traffic.since(marker)

    def has_pending_request(self, marker: int, method: str, path: str) -> bool:
        self._drain()
        return self.traffic.has_pending(marker, method, path)

    @staticmethod
    def _close_sessions(
        sessions: tuple[CDPSession | None, ...], primary: BaseException | None = None
    ) -> BaseException | None:
        for session in sessions:
            if session is None:
                continue
            try:
                session.detach()
            except BaseException as failure:  # noqa: BLE001 - Release the remaining session after any failure.
                if primary is None:
                    primary = failure
                else:
                    primary.add_note(f"CDP session cleanup: {failure}")
        return primary

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        failure = self._close_sessions((self._page_cdp, self._browser_cdp))
        try:
            self.resources.close()
        except BaseException as cleanup:
            if failure is None:
                raise
            failure.add_note(f"Browser cleanup: {cleanup}")
        if failure is not None:
            raise failure
