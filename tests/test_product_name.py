from types import SimpleNamespace

import pytest

from atf_py.shop.catalog import _observe_product_name
from atf_py.shop.controls import CONTROLS as BY
from atf_py.ui import Observation


@pytest.mark.parametrize(
    ("heading", "visible", "badge", "expected"),
    [
        ("Wood Saw\nECO", True, "ECO", "Wood Saw"),
        ("Other Saw ECO", True, "ECO", "Other Saw"),
        ("Wood Saw ECO", False, "ECO", "Wood Saw ECO"),
        ("Wood Saw ECO", True, "SALE", "Wood Saw ECO"),
        ("Wood Saw ECOPRO", True, "ECO", "Wood Saw ECOPRO"),
    ],
)
def test_projects_only_an_observed_eco_badge(heading, visible, badge, expected):
    def observe_badge(selector):
        assert selector == BY["PRODUCT_NAME"] + " > [data-test='eco-badge']"
        return Observation(text=badge, visible=visible)

    evidence = SimpleNamespace(
        observe=lambda _: Observation(text=heading, visible=True),
        ui=SimpleNamespace(observe=observe_badge),
    )
    assert _observe_product_name(evidence) == expected
