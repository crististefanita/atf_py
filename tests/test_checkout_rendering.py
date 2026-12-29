from dataclasses import replace

import pytest

from atf_py.core import Comparison
from atf_py.shop.evidence import rendered
from atf_py.ui import Observation


@pytest.mark.parametrize(
    "control,label,text",
    [
        ("PAYMENT_SUCCESS", "payment success", "Payment was successful"),
        ("CONFIRMATION", "confirmation", "Thanks for your order! INV-123"),
    ],
)
def test_checkout_records_the_measured_box_and_refuses_zero_area(control, label, text):
    observed = Observation(count=1, visible=True, text=text, width=120.5, height=24)
    assert rendered(control, observed) == Comparison(
        f"Rendered · {label}", "count >= 1 and area > 0", "count=1; area=121x24", True
    )
    assert not rendered(control, replace(observed, width=0)).passed
    assert not rendered(control, replace(observed, height=0)).passed
    assert not rendered(control, replace(observed, count=0)).passed
    assert not rendered(control, replace(observed, visible=False)).passed
