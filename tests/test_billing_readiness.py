from unittest.mock import Mock, call

from atf_py.shop.checkout import _identity
from atf_py.ui import Observation


def test_authenticated_checkout_hydrates_the_saved_address_before_advancing():
    evidence = Mock()
    evidence.observe.return_value = Observation(visible=False, value="90210")

    def wait_for_address(_label, observe, is_ready):
        assert not is_ready(Observation(visible=False, value=" "))
        assert is_ready(observe())

    evidence.ui.wait.side_effect = wait_for_address

    _identity(evidence, Mock(), authenticated=True)

    assert [entry[0] for entry in evidence.mock_calls[:3]] == ["ui.wait", "observe", "ready"]
    assert evidence.mock_calls[1] == call.observe("POSTAL_CODE")
    evidence.click.assert_called_once_with("AUTHENTICATED_PROCEED", "Proceed as the authenticated customer")
