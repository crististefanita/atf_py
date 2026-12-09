from types import SimpleNamespace

import pytest

from atf_py.core import Configuration
from atf_py.pytest_adapter import _RUN, _SOURCE, execute, pytest_sessionfinish
from atf_py.reporting import CaseIdentity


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
    browser = SimpleNamespace(
        description="Component",
        screenshot=lambda: b"",
        close=lambda: observed.append("browser-closed"),
    )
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
    assert observed[-4:] == ["cleanup", "browser-closed", "released", "finish"]
    assert len(invocations) == 1
    assert invocations[0]["releaseStatus"] == "RELEASED"
    assert all(invocations[0][phase] >= 0 for phase in ("acquireMillis", "prepareMillis", "releaseMillis"))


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
                get_plugin=lambda _: SimpleNamespace(write_line=lambda message, **_: diagnostics.append(message)),
            ),
        ),
    )
    pytest_sessionfinish(session, pytest.ExitCode.OK)
    assert session.exitstatus == pytest.ExitCode.TESTS_FAILED
    assert len(closed) == int(owned)
    assert "test_missing" in diagnostics[0]
