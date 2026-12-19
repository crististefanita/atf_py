from types import SimpleNamespace

import pytest
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from selenium.webdriver.remote.webdriver import WebDriver as RemoteWebDriver

from atf_py.core import Configuration
from atf_py.governance import PYTEST_RUN_ID, _validate_release_phases
from atf_py.playwright import PlaywrightBrowser, _launch_chromium
from atf_py.pytest_adapter import (
    _RUN,
    _SOURCE,
    audited_case,
    execute,
    pytest_sessionfinish,
)
from atf_py.reporting import CaseIdentity
from atf_py.selenium import SeleniumBrowser, _OwnedChromeDriver


def test_audited_owner_records_the_report_identity_once(monkeypatch, tmp_path):
    marks = []
    path = tmp_path / "playwright-original-run" / "extent-report.html"
    monkeypatch.setattr("atf_py.pytest_adapter.Report", lambda *_: SimpleNamespace(path=path))
    config = SimpleNamespace(stash={_SOURCE: {"selection": "shop"}}, getoption=lambda _: True)
    request = SimpleNamespace(config=config)
    for _ in range(2):
        audited_case.__wrapped__(request, None, lambda name, value: marks.append((name, value)))
    assert marks == [(PYTEST_RUN_ID, path.parent.name)]


@pytest.mark.parametrize("stage", ["prepare", "body"])
def test_only_the_test_body_can_skip_an_owned_invocation(stage):
    observed = []
    invocations = []

    def send(operation, **payload):
        observed.append(operation)
        return payload

    def skip(_ui):
        pytest.skip("Component skip reason")

    def unexpected_body(_ui):
        pytest.fail("The body ran after preparation stopped")

    report = SimpleNamespace(
        case=lambda _: None,
        transport=SimpleNamespace(send=send),
        failure=lambda *_: observed.append("failure"),
        event=lambda _: None,
        invocations=invocations,
    )
    browser = SeleniumBrowser.__new__(SeleniumBrowser)
    browser.description = "Component"
    browser.timeout = 1
    browser.driver = SimpleNamespace(
        quit=lambda: observed.append("browser-closed"),
        get_screenshot_as_png=lambda: b"",
    )
    browser.profile = SimpleNamespace(cleanup=lambda: observed.append("profile-cleaned"))
    setup_skip = stage == "prepare"
    with pytest.raises(RuntimeError if setup_skip else pytest.skip.Exception) as recorded:
        execute(
            Configuration.load(),
            report,
            CaseIdentity("Lifecycle", "owned_case", "Runner lifecycle"),
            unexpected_body if setup_skip else skip,
            prepare=skip if setup_skip else None,
            provider=lambda _: browser,
        )
    if setup_skip:
        assert isinstance(recorded.value.__cause__, pytest.skip.Exception)
    assert ("failure" if setup_skip else "skip") in observed
    assert observed[-5:] == [
        "cleanup",
        "browser-closed",
        "profile-cleaned",
        "released",
        "finish",
    ]
    assert len(invocations) == 1
    assert invocations[0]["releaseStatus"] == "RELEASED"
    assert all(invocations[0][phase] >= 0 for phase in ("acquireMillis", "prepareMillis", "releaseMillis"))
    assert [row["phase"] for row in invocations[0]["releasePhases"]] == [
        "webdriver-quit",
        "profile-cleanup",
    ]
    assert all(row["status"] == "COMPLETED" for row in invocations[0]["releasePhases"])
    _validate_release_phases(invocations, "selenium")


def test_selenium_attempts_and_measures_profile_cleanup_after_a_driver_failure():
    def fail_shutdown():
        raise RuntimeError("Driver failed")

    def fail_cleanup():
        raise RuntimeError("Profile failed")

    browser = SeleniumBrowser.__new__(SeleniumBrowser)
    browser.timeout = 1
    browser.driver = SimpleNamespace(quit=fail_shutdown)
    browser.profile = SimpleNamespace(cleanup=fail_cleanup)
    with pytest.raises(RuntimeError, match="Driver failed") as original:
        browser.close()
    assert original.value.__notes__ == ["Browser profile cleanup: Profile failed"]
    phases = browser.release_phases
    assert [(row["phase"], row["status"]) for row in phases] == [
        ("webdriver-quit", "FAILED"),
        ("profile-cleanup", "FAILED"),
    ]
    _validate_release_phases([{"releaseStatus": "FAILED", "releasePhases": phases}], "selenium")
    with pytest.raises(ValueError, match="REPORT-LIFECYCLE"):
        _validate_release_phases([{"releaseStatus": "RELEASED", "releasePhases": phases}], "selenium")


def test_selenium_records_a_failed_w3c_quit_and_releases_owned_resources(monkeypatch):
    observed = []
    failure = RuntimeError("W3C quit failed")

    def fail_quit(_driver):
        observed.append("quit")
        raise failure

    def fail_service_stop():
        observed.append("stop driver")
        raise RuntimeError("Service stop failed")

    monkeypatch.setattr(RemoteWebDriver, "quit", fail_quit)
    driver = _OwnedChromeDriver.__new__(_OwnedChromeDriver)
    driver.session_id = "owned-session"
    driver.service = SimpleNamespace(stop=fail_service_stop)
    browser = SeleniumBrowser.__new__(SeleniumBrowser)
    browser.timeout = 1
    browser.driver = driver
    browser.profile = SimpleNamespace(cleanup=lambda: observed.append("clean profile"))

    with pytest.raises(RuntimeError, match="W3C quit failed") as result:
        browser.close()

    assert result.value is failure
    assert failure.__notes__ == ["ChromeDriver service cleanup: Service stop failed"]
    assert observed == ["quit", "stop driver", "clean profile"]
    assert [(row["phase"], row["status"]) for row in browser.release_phases] == [
        ("webdriver-quit", "FAILED"),
        ("profile-cleanup", "COMPLETED"),
    ]


@pytest.mark.parametrize("later_failure", [False, True])
def test_playwright_measures_every_release_after_a_context_failure(monkeypatch, later_failure):
    observed = []
    primary = RuntimeError("Context failed")

    def fail_context():
        raise primary

    def close_browser():
        observed.append("browser")
        if later_failure:
            raise RuntimeError("Browser failed")

    context = SimpleNamespace(
        close=fail_context,
        new_page=lambda: SimpleNamespace(set_default_timeout=lambda _: None),
        new_cdp_session=lambda _: SimpleNamespace(on=lambda *_: None),
    )
    browser = SimpleNamespace(
        version="component",
        new_context=lambda **_: context,
        close=close_browser,
    )
    runtime = SimpleNamespace(
        chromium=SimpleNamespace(launch=lambda **_: browser),
        stop=lambda: observed.append("runtime"),
    )
    monkeypatch.setattr(
        "atf_py.playwright.sync_playwright",
        lambda: SimpleNamespace(start=lambda: runtime),
    )
    owned = PlaywrightBrowser(Configuration.load())
    with pytest.raises(RuntimeError, match="Context failed") as result:
        owned.close()
    owned.close()
    assert result.value is primary
    assert getattr(primary, "__notes__", []) == (["browser-close: Browser failed"] if later_failure else [])
    assert observed == ["browser", "runtime"]
    assert [(row["phase"], row["status"]) for row in owned.release_phases] == [
        ("context-close", "FAILED"),
        ("browser-close", "FAILED" if later_failure else "COMPLETED"),
        ("playwright-stop", "COMPLETED"),
    ]
    _validate_release_phases(
        [{"releaseStatus": "FAILED", "releasePhases": owned.release_phases}],
        "playwright",
    )


def test_playwright_applies_the_launch_budget_and_preserves_a_failed_launch(monkeypatch):
    launch_options = []
    primary = RuntimeError("Launch failed")

    def launch(**options):
        launch_options.append(options)
        raise primary

    def stop():
        raise RuntimeError("Driver stop failed")

    runtime = SimpleNamespace(chromium=SimpleNamespace(launch=launch), stop=stop)
    monkeypatch.setattr("atf_py.playwright.sync_playwright", lambda: SimpleNamespace(start=lambda: runtime))
    config = Configuration.load(overrides={"ui.timeout.seconds": "7"})

    with pytest.raises(RuntimeError, match="Launch failed") as result:
        PlaywrightBrowser(config)

    assert launch_options[0]["timeout"] == 7000
    assert result.value is primary
    assert primary.__notes__ == ["playwright-stop: Driver stop failed"]


def test_playwright_replaces_the_driver_after_a_chromium_launch_timeout(monkeypatch):
    observed = []
    browser = object()

    def launch_first(**options):
        observed.append(("first", options["timeout"]))
        raise PlaywrightTimeoutError("Chromium startup timed out")

    def launch_second(**options):
        observed.append(("second", options["timeout"]))
        return browser

    first = SimpleNamespace(
        chromium=SimpleNamespace(launch=launch_first), stop=lambda: observed.append("stopped")
    )
    second = SimpleNamespace(chromium=SimpleNamespace(launch=launch_second))
    runtimes = iter((first, second))
    monkeypatch.setattr("atf_py.playwright.sync_playwright", lambda: SimpleNamespace(start=lambda: next(runtimes)))

    assert _launch_chromium(Configuration.load(), 7000) == (second, browser)
    assert observed == [("first", 7000), "stopped", ("second", 7000)]


@pytest.mark.parametrize("owned", [False, True])
def test_a_successful_session_cannot_omit_a_selected_native_item(owned):
    diagnostics = []
    closed = []
    stash = {_SOURCE: {"selection": "shop"}}
    if owned:
        stash[_RUN] = SimpleNamespace(
            cases={"tests/test_component.py::test_entered": None},
            report=SimpleNamespace(close=lambda: closed.append(True)),
        )
    session = SimpleNamespace(
        items=[SimpleNamespace(nodeid="tests/test_component.py::test_missing")],
        exitstatus=pytest.ExitCode.OK,
        config=SimpleNamespace(
            stash=stash,
            pluginmanager=SimpleNamespace(
                get_plugin=lambda _: SimpleNamespace(
                    write_line=lambda message, **_: diagnostics.append(message)
                ),
            ),
        ),
    )
    pytest_sessionfinish(session, pytest.ExitCode.OK)
    assert session.exitstatus == pytest.ExitCode.TESTS_FAILED
    assert len(closed) == int(owned)
    assert "test_missing" in diagnostics[0]
