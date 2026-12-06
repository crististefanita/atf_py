import pytest

from atf_py.shop import SCENARIOS, Journey
from atf_py.shop_settings import ShopSettings


@pytest.mark.shop
@pytest.mark.parametrize("scenario", SCENARIOS, ids=lambda item: item.identity.test_class)
def test_shop_scenario(configuration, audited_case, scenario):
    journey = Journey(scenario, configuration.base_url, ShopSettings.load(configuration.root))
    audited_case(scenario.identity, journey.run, journey.prepare)
