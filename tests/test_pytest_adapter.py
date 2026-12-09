from types import SimpleNamespace

import pytest

from atf_py.core import Configuration
from atf_py.pytest_adapter import execute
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
