"""pytest selection, browser ownership, and an independent native outcome receipt."""

import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from time import perf_counter_ns

import pytest

from .core import Configuration, project_root
from .governance import PYTEST_RUN_ID, execution_source, match_run, native_outcome
from .playwright import PlaywrightBrowser
from .reporting import CaseIdentity, Report, sha256
from .selenium import SeleniumBrowser
from .ui import Browser, Ui


def open_browser(config: Configuration) -> Browser:
    return PlaywrightBrowser(config) if config.engine == "playwright" else SeleniumBrowser(config)


def execute(
    config: Configuration,
    report: Report,
    identity: CaseIdentity,
    body: Callable[[Ui], None],
    prepare: Callable[[Ui], None] | None = None,
    provider: Callable[[Configuration], Browser] = open_browser,
) -> None:
    report.case(identity)
    send = report.transport.send
    primary: BaseException | None = None
    browser: Browser | None = None
    prepared = False
    status = "PASS"
    timing = {
        "identity": f"{identity.package}.{identity.test_class}#{identity.method}",
        "acquireMillis": 0.0,
        "prepareMillis": 0.0,
        "releaseMillis": 0.0,
        "releaseStatus": "NOT_ACQUIRED",
    }

    def retain(error: BaseException) -> None:
        nonlocal primary, status
        if primary is None or isinstance(primary, pytest.skip.Exception):
            primary = error
        else:
            primary.add_note(f"{type(error).__name__}: {error}")
        status = "FAIL"

    def attempt(operation: Callable):
        try:
            return operation()
        except Exception as error:
            retain(error)
            return None

    started = perf_counter_ns()
    try:
        try:
            browser = provider(config)
        finally:
            timing["acquireMillis"] = (perf_counter_ns() - started) / 1e6
        started = perf_counter_ns()
        try:
            ui = Ui(browser, report.event, config.timeout)
            send("begin-preparation", browser=browser.description)
            if prepare:
                prepare(ui)
            send("complete-preparation")
        finally:
            timing["prepareMillis"] = (perf_counter_ns() - started) / 1e6
        prepared = True
        body(ui)
    except BaseException as error:
        if isinstance(error, pytest.skip.Exception) and prepared:
            primary, status = error, "SKIP"
            attempt(lambda reason=str(error): send("skip", reason=reason))
        else:
            failure = error
            if isinstance(error, pytest.skip.Exception):
                failure = RuntimeError(f"Setup cannot skip the pytest invocation: {error}")
                failure.__cause__ = error
            retain(failure)
            image = attempt(browser.screenshot) if browser else None
            title = "Test failure diagnostic" if prepared else "Setup failed; test body was not executed"
            attempt(lambda: report.failure(title, failure, image or b""))
    finally:
        attempt(lambda: send("cleanup", outcome=status))
        if browser:
            started = perf_counter_ns()
            try:
                browser.close()
            except BaseException as error:
                timing["releaseStatus"] = "FAILED"
                retain(error)
                attempt(lambda failure=error: report.failure("Browser cleanup failed", failure))
            else:
                timing["releaseStatus"] = "RELEASED"
            finally:
                timing["releaseMillis"] = (perf_counter_ns() - started) / 1e6
                phases = getattr(browser, "release_phases", None)
                if phases is not None:
                    timing["releasePhases"] = list(phases)
            if timing["releaseStatus"] == "RELEASED":
                attempt(lambda: send("released", browser=browser.description))
        terminal = attempt(lambda: send("finish", outcome=status))
        if terminal and terminal.get("outcome") != status:
            retain(AssertionError("The published report rejected the invocation outcome."))
        report.invocations.append(timing)
    if primary is not None:
        raise primary


@dataclass(slots=True)
class _Run:
    configuration: Configuration
    report: Report
    source_inputs: dict[str, str]
    cases: dict[str, CaseIdentity] = field(default_factory=dict)
    phases: dict[str, dict[str, str]] = field(default_factory=dict)


_RUN = pytest.StashKey[_Run]()
_SOURCE = pytest.StashKey[dict]()


def pytest_addoption(parser):
    group = parser.getgroup("atf")
    group.addoption("--engine", choices=("playwright", "selenium"))
    group.addoption(
        "--browser",
        action="store_true",
        help="Run the real browser component contract.",
    )
    group.addoption("--shop", action="store_true", help="Run the existing six demo Shop scenarios.")
    group.addoption("--case", action="append", default=[], help="Select a declared Shop case class.")


def pytest_sessionstart(session):
    config = session.config
    browser, shop = config.getoption("--browser"), config.getoption("--shop")
    if browser == shop or config.getoption("collectonly"):
        return
    if config.getoption("numprocesses", default=0) or hasattr(config, "workerinput"):
        raise pytest.UsageError("Audited browser selections require sequential pytest execution.")
    root = project_root()
    if Path(__file__).resolve().parent != root / "src/atf_py":
        raise pytest.UsageError("REPORT-SOURCE: use the editable package from the qualifying checkout.")
    try:
        config.stash[_SOURCE] = execution_source(root, "shop" if shop else "browser")
    except (OSError, ValueError) as error:
        raise pytest.UsageError(str(error)) from error


def pytest_collection_modifyitems(config, items):
    browser, shop = config.getoption("--browser"), config.getoption("--shop")
    chosen = set(config.getoption("--case"))
    if (browser and shop) or (chosen and not shop):
        raise pytest.UsageError("Select one of --browser or --shop. Use --case only with --shop.")
    if (browser or shop) and (
        config.getoption("numprocesses", default=0) or hasattr(config, "workerinput")
    ):
        raise pytest.UsageError("Audited browser selections require sequential pytest execution.")
    if chosen:
        from .shop import SCENARIOS

        if unknown := chosen - {item.identity.test_class for item in SCENARIOS}:
            raise pytest.UsageError(f"Unknown Shop cases: {', '.join(sorted(unknown))}.")
    keep, remove = [], []
    for item in items:
        if shop:
            selected = bool(item.get_closest_marker("shop")) and (not chosen or item.callspec.id in chosen)
        elif browser:
            selected = bool(item.get_closest_marker("browser"))
        else:
            selected = not (item.get_closest_marker("browser") or item.get_closest_marker("shop"))
        (keep if selected else remove).append(item)
    if remove:
        config.hook.pytest_deselected(items=remove)
        items[:] = keep


@pytest.fixture(scope="session")
def configuration(pytestconfig) -> Configuration:
    engine = pytestconfig.getoption("--engine")
    return Configuration.load(project_root(), {"ui.engine": engine} if engine else None)


@pytest.fixture
def audited_case(request, configuration, record_testsuite_property):
    config = request.config
    owner = config.stash.get(_RUN, None)
    if owner is None:
        name = "Practice Shop" if config.getoption("--shop") else "Browser component contract"
        source_inputs = config.stash[_SOURCE]
        owner = _Run(configuration, Report(configuration, name), source_inputs)
        config.stash[_RUN] = owner
        record_testsuite_property(PYTEST_RUN_ID, owner.report.path.parent.name)

    def invoke(
        identity: CaseIdentity,
        body: Callable[[Ui], None],
        prepare: Callable[[Ui], None] | None = None,
    ):
        if request.node.nodeid in owner.cases:
            raise ValueError("An audited test item owns exactly one browser invocation.")
        owner.cases[request.node.nodeid] = identity
        execute(configuration, owner.report, identity, body, prepare)

    return invoke


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    native = yield
    owner = item.config.stash.get(_RUN, None)
    if owner is not None:
        owner.phases.setdefault(native.nodeid, {})[native.when] = native.outcome
    return native


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session, exitstatus):
    owner = session.config.stash.get(_RUN, None)
    missing = (
        {item.nodeid for item in session.items} - (owner.cases.keys() if owner else set())
        if exitstatus == pytest.ExitCode.OK and session.config.stash.get(_SOURCE, None) is not None
        else set()
    )
    if owner is None and not missing:
        return
    try:
        if owner is not None:
            owner.report.close()
        if missing:
            raise ValueError(
                f"Selected pytest items never entered the audited runner: {', '.join(sorted(missing))}."
            )
        assert owner is not None
        report = owner.report
        execution_source(owner.configuration.root, owner.source_inputs["selection"], owner.source_inputs)
        path = report.path
        receipt = {
            "schemaVersion": 3,
            "runner": "pytest",
            "engine": owner.configuration.engine,
            "runId": path.parent.name,
            "exitCode": int(exitstatus),
            "htmlSha256": sha256(path),
            "auditSha256": sha256(path.with_name("audit.json")),
            "lifecycleSha256": sha256(path.with_name("lifecycle.json")),
            **owner.source_inputs,
            "cases": [
                {
                    "nodeid": node,
                    "testClass": identity.test_class,
                    "method": identity.method,
                    "outcome": native_outcome(owner.phases[node]),
                    "phases": owner.phases[node],
                }
                for node, identity in owner.cases.items()
            ],
        }
        match_run(path.parent, receipt)
        with path.with_name("native.json").open("x", encoding="utf-8") as file:
            file.write(json.dumps(receipt, indent=2) + "\n")
        reporter = session.config.pluginmanager.get_plugin("terminalreporter")
        if reporter:
            reporter.write_line(f"Extent: {path}")
    except Exception as error:
        session.exitstatus = pytest.ExitCode.TESTS_FAILED
        terminal = session.config.pluginmanager.get_plugin("terminalreporter")
        if terminal:
            terminal.write_line(f"REPORT-NATIVE: {error}", red=True)
