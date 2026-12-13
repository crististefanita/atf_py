"""Practice Shop scenario inventory and journey for either browser provider."""

from dataclasses import dataclass

from ..reporting import CaseIdentity
from ..ui import Ui
from .account import register_account, sign_in
from .catalog import PreparedProduct as PreparedProduct
from .catalog import inspect_first_product, prepare_product
from .checkout import complete_checkout
from .evidence import ShopEvidence
from .settings import ShopSettings, existing_account, synthetic_account


@dataclass(frozen=True, slots=True)
class Scenario:
    identity: CaseIdentity
    policy: str


SCENARIOS = (
    Scenario(
        CaseIdentity(
            "CatalogUiIT",
            "selectedProductKeepsItsIdentityOnTheDetailPage",
            "Selected product keeps its identity on the detail page",
        ),
        "catalog",
    ),
    Scenario(
        CaseIdentity(
            "ShopPurchaseUiIT",
            "configuredGuestCanCompletePurchase",
            "Configured guest can complete a demo purchase",
        ),
        "guest-api",
    ),
    Scenario(
        CaseIdentity(
            "ShopUiOnlyPurchaseUiIT",
            "configuredGuestCanCompletePurchaseWithUiEvidenceOnly",
            "Configured guest completes a purchase using UI evidence only",
        ),
        "guest-ui",
    ),
    Scenario(
        CaseIdentity(
            "ShopSingleFlowUiIT",
            "configuredGuestCompletesOneUiOnlyFlow",
            "Configured guest completes one auditable UI purchase flow",
        ),
        "guest-flow",
    ),
    Scenario(
        CaseIdentity(
            "ShopNewAccountUiIT",
            "newAccountCanCompletePurchase",
            "A newly registered and signed-in customer completes a purchase",
        ),
        "new-account",
    ),
    Scenario(
        CaseIdentity(
            "ShopAuthenticatedUiIT",
            "existingAccountCanCompletePurchase",
            "An existing customer signs in and completes a purchase",
        ),
        "existing-account",
    ),
)


class Journey:
    def __init__(self, scenario: Scenario, base: str, settings: ShopSettings) -> None:
        self.policy = scenario.policy
        self.base = base
        self.settings = settings
        self.authenticated = self.policy in {"new-account", "existing-account"}
        self.api = self.authenticated or self.policy == "guest-api"

    def prepare(self, ui: Ui) -> None:
        self.evidence = ShopEvidence(ui, self.policy == "guest-flow")
        if self.policy == "catalog":
            return
        ui.browser.capture_traffic(self.settings.api)
        if self.authenticated:
            account = (
                synthetic_account()
                if self.policy == "new-account"
                else existing_account(self.settings.account)
            )
            if self.policy == "new-account":
                register_account(self.evidence, self.base, self.settings, account)
            sign_in(self.evidence, self.base, account)

    def run(self, ui: Ui) -> None:
        if self.evidence.ui is not ui:
            raise ValueError("Prepare and run the Shop case in the same browser.")
        if self.policy == "catalog":
            inspect_first_product(self.evidence, self.base)
            return
        try:
            product = prepare_product(self.evidence, self.base, self.settings, self.api)
            complete_checkout(
                self.evidence, self.settings, product, self.authenticated, self.api
            )
            self.evidence.finish()
        except Exception as failure:
            self.evidence.interrupted(failure)
            raise
