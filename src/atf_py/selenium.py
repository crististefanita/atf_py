"""Selenium Chrome provider with CDP evidence from the original browser requests."""

import json
from os import getenv
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic, sleep

from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver as RemoteWebDriver
from selenium.webdriver.support.ui import Select, WebDriverWait

from .api import Exchange, Traffic
from .core import Configuration
from .ui import OBSERVE_ELEMENT, Observation, measure_release


class _OwnedChromeService(Service):
    def send_remote_shutdown_command(self) -> None:
        """Stop the owned subprocess after the W3C quit command."""

    def stop(self) -> None:
        super().stop()
        if self.process is not None and self.process.poll() is None:
            self.process.wait(timeout=5)


class _OwnedChromeDriver(webdriver.Chrome):
    def quit(self) -> None:
        if not getattr(self, "session_id", None):
            # Selenium can call quit while the constructor is unwinding.
            super().quit()
            return
        try:
            RemoteWebDriver.quit(self)
        except BaseException as error:
            try:
                self.service.stop()
            except BaseException as cleanup:  # noqa: BLE001 - Retain the W3C quit failure.
                error.add_note(f"ChromeDriver service cleanup: {cleanup}")
            raise
        self.service.stop()


def _locator(selector: str) -> tuple[str, str]:
    if selector.startswith("xpath="):
        return By.XPATH, selector[6:]
    return By.CSS_SELECTOR, selector


class SeleniumBrowser:
    def __init__(self, config: Configuration) -> None:
        self.timeout = config.timeout
        options = webdriver.ChromeOptions()
        options.add_argument("--remote-debugging-pipe")
        options.add_argument(f"--window-size={config.width},{config.height}")
        if config.headless:
            options.add_argument("--headless=new")
        managed_browser = getenv("SE_BROWSER_PATH")
        browser_binary = config.browser_binary or (Path(managed_browser) if managed_browser else None)
        if browser_binary:
            if not browser_binary.is_file():
                raise ValueError("Set SE_BROWSER_PATH to an installed Chrome executable.")
            options.binary_location = str(browser_binary)
        options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
        service = _OwnedChromeService(str(config.driver_binary) if config.driver_binary else None)
        profiles = config.root / "target/ui-profiles"
        profiles.mkdir(parents=True, exist_ok=True)
        self.profile = TemporaryDirectory(prefix="selenium-", dir=profiles)
        options.add_argument(f"--user-data-dir={self.profile.name}")
        driver = None
        try:
            driver = _OwnedChromeDriver(options=options, service=service)
            driver.set_page_load_timeout(config.timeout)
            driver.set_script_timeout(config.timeout)
            aw, ah = driver.execute_script("return [window.innerWidth, window.innerHeight]")
            if (aw, ah) != (config.width, config.height):
                outer = driver.get_window_size()
                driver.set_window_size(
                    outer["width"] + config.width - aw, outer["height"] + config.height - ah
                )
            self.description = f"Selenium Chrome {driver.capabilities['browserVersion']}"
        except BaseException as error:
            try:
                if driver is not None:
                    driver.quit()
                else:
                    service.stop()
            except Exception as cleanup:  # noqa: BLE001 - Retain the acquisition failure.
                error.add_note(f"Browser cleanup: {cleanup}")
            try:
                self._remove_profile()
            except Exception as cleanup:  # noqa: BLE001 - Retain the acquisition failure.
                error.add_note(f"Browser profile cleanup: {cleanup}")
            raise
        self.driver = driver
        self.traffic = Traffic()

    def navigate(self, url: str) -> None:
        self.driver.get(url)

    def _actionable(self, selector: str, editable: bool = False):
        def find(driver):
            items = driver.find_elements(*_locator(selector))
            if not items:
                return False
            state = self._read(items[0], len(items))
            return (
                items[0]
                if state.visible and state.enabled and (not editable or not state.read_only)
                else False
            )

        return WebDriverWait(
            self.driver,
            self.timeout,
            poll_frequency=0.05,
            ignored_exceptions=(StaleElementReferenceException,),
        ).until(find)

    def click(self, selector: str) -> None:
        self._actionable(selector).click()

    def fill(self, selector: str, value: str) -> None:
        element = self._actionable(selector, editable=True)
        if element.get_dom_attribute("type") == "date":
            self.driver.execute_script(
                """const [input, value] = arguments;
                input.value = value;
                input.dispatchEvent(new Event('input', {bubbles:true}));
                input.dispatchEvent(new Event('change', {bubbles:true}));""",
                element,
                value,
            )
        else:
            element.clear()
            element.send_keys(value)

    def select(self, selector: str, label: str) -> None:
        Select(self._actionable(selector)).select_by_visible_text(label)

    def _read(self, element, count: int) -> Observation:
        values = self.driver.execute_script(f"return ({OBSERVE_ELEMENT})(arguments[0]);", element)
        return Observation(count=count, **values)

    def observe(self, selector: str) -> Observation:
        items = self.driver.find_elements(*_locator(selector))
        if items:
            try:
                return self._read(items[0], len(items))
            except StaleElementReferenceException:
                pass
        return Observation()

    def current_url(self) -> str:
        return str(self.driver.current_url)

    def screenshot(self) -> bytes:
        return self.driver.get_screenshot_as_png()

    def capture_traffic(self, origin: str) -> None:
        if self.traffic.origin is not None:
            raise RuntimeError("Traffic capture is already active.")
        traffic = Traffic()
        traffic.capture(origin)
        self.driver.execute_cdp_cmd("Network.enable", Traffic.options)
        try:
            self.driver.get_log("performance")
        except BaseException as failure:
            try:
                self.driver.execute_cdp_cmd("Network.disable", {})
            except BaseException as cleanup:  # noqa: BLE001 - Retain the initial log failure.
                failure.add_note(f"Network capture rollback: {cleanup}")
            raise
        self.traffic = traffic

    def _drain(self) -> None:
        for entry in self.driver.get_log("performance"):
            message = json.loads(entry["message"])["message"]
            event = message["method"].removeprefix("Network.")
            if event in Traffic.events:
                self.traffic.accept(event, message["params"])
        self.traffic.flush(self.driver.execute_cdp_cmd)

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
        if getattr(self, "_closed", False):
            return
        self._closed = True
        self.release_phases: list[dict] = []
        try:
            measure_release(self.release_phases, "webdriver-quit", self.driver.quit)
        except BaseException as error:
            try:
                measure_release(self.release_phases, "profile-cleanup", self._remove_profile)
            except BaseException as cleanup:  # noqa: BLE001 - Retain the driver failure.
                error.add_note(f"Browser profile cleanup: {cleanup}")
            raise
        measure_release(self.release_phases, "profile-cleanup", self._remove_profile)

    def _remove_profile(self) -> None:
        # Chrome can hold its SQLite logs open briefly after the WebDriver session ends.
        deadline = monotonic() + max(20, self.timeout)
        while True:
            try:
                self.profile.cleanup()
                return
            except PermissionError as failure:
                if getattr(failure, "winerror", None) not in (32, 33):
                    raise
                remaining = deadline - monotonic()
                if remaining <= 0:
                    raise
                sleep(min(0.25, remaining))
