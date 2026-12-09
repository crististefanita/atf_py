"""One Practice Shop scenario inventory and implementation for either browser provider."""

import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from time import monotonic
from urllib.parse import urljoin, urlsplit

from . import shop_contracts as rules
from .api import Exchange
from .core import Comparison, compare
from .reporting import CaseIdentity
from .shop_controls import CONTROLS as BY
from .shop_settings import Account, ShopSettings, existing_account, synthetic_account
from .ui import NetworkValidation, Observation, Ui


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


def _name(control: str) -> str:
    return control.lower().replace("_", " ")


@dataclass(frozen=True, slots=True)
class PreparedProduct:
    identity: str
    expected: rules.OrderExpectation
    marker: int


class Journey:
    def __init__(self, scenario: Scenario, base: str, settings: ShopSettings) -> None:
        self.policy = scenario.policy
        self.base = base
        self.settings = settings
        self.authenticated = self.policy in {"new-account", "existing-account"}
        self.api = self.authenticated or self.policy == "guest-api"
        self.pending: list[Comparison] = []

    def prepare(self, ui: Ui) -> None:
        self.ui = ui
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
                self._register(account)
            self._sign_in(account)

    def run(self, ui: Ui) -> None:
        if self.ui is not ui:
            raise ValueError("Prepare and run the Shop case in the same browser.")
        if self.policy == "catalog":
            self._catalog()
            return
        product = self._prepare_product()
        cart = self._cart(product)
        self._identity()
        self._billing()
        self._payment()
        self._order(product, cart)
        if self.policy == "guest-flow":
            ui.validate("Complete configured guest purchase flow", self.pending)

    def _observe(self, control: str) -> Observation:
        return self.ui.observe(BY[control])

    def _ready(self, control: str) -> Observation:
        return self.ui.wait(
            f"{_name(control)} appears", lambda: self._observe(control), lambda state: state.visible
        )

    def _controls(self, names: Sequence[str], interactive: Sequence[str] = ()) -> list[Comparison]:
        rows = []
        for name in names:
            state = self._observe(name)
            enabled = name in interactive
            rows.append(
                rules.match(
                    _name(name),
                    "visible and enabled" if enabled else "visible",
                    f"visible={state.visible}, enabled={state.enabled}",
                    state.visible and (state.enabled or not enabled),
                )
            )
        return rows

    def _checkpoint(
        self, title: str, rows: list[Comparison], network: Sequence[NetworkValidation] = ()
    ) -> None:
        if self.policy != "guest-flow":
            self.ui.validate(title, rows, network)
        else:
            if network:
                raise ValueError("A consolidated UI-only case cannot publish API validation.")
            self.pending.extend(rows)
            if any(not row.passed for row in rows):
                self.ui.validate(title, self.pending)

    def _fill(self, control: str, value: str) -> None:
        self.ui.fill(f"Enter {_name(control)}", BY[control], value)

    def _click(self, control: str, title: str) -> None:
        self.ui.click(title, BY[control])

    def _marker(self) -> int:
        return self.ui.browser.traffic_marker()

    def _network(
        self, marker: int, name: str, predicate: Callable[[Exchange], bool], unique: bool = False
    ) -> Exchange:
        rows = self.ui.wait(
            name, lambda: [row for row in self.ui.browser.traffic_since(marker) if predicate(row)], bool
        )
        if unique and len(rows) != 1:
            raise AssertionError(f"Expected exactly one original browser mutation for {name}.")
        return rows[0]

    def _settle_address(self, fields: Sequence[str]) -> None:
        self.ui.wait(
            "Address lookup populates fields",
            lambda: all(self._observe(name).value.strip() for name in fields),
            bool,
        )

    def _catalog(self) -> None:
        self.ui.open(self.base)
        card = self._ready("CARDS")
        name = self._ready("CARD_NAMES").text
        self._click("CARDS", "Open the selected product")
        detail = self._ready("PRODUCT_NAME")
        purchase = self._observe("ADD_TO_CART")
        expected_route = urlsplit(card.href).path
        route = urlsplit(self.ui.browser.current_url()).path
        self._checkpoint(
            "Product detail preserves catalog identity",
            [
                rules.match("Catalog product identity", "non-empty", name, bool(name.strip())),
                compare("Product name on detail page", name, detail.text),
                rules.match(
                    "Selected product route",
                    expected_route,
                    route,
                    route.startswith("/product/") and route == expected_route,
                ),
                rules.match(
                    "Product detail offers its purchase action",
                    "Add to cart",
                    purchase.text,
                    purchase.visible and purchase.text == "Add to cart",
                ),
            ],
        )

    def _prepare_product(self) -> PreparedProduct:
        self.ui.open(self.base)
        self._ready("CARDS")
        self._checkpoint(
            "Catalog home structure",
            [
                *self._controls(("NAVIGATION", "BRAND", "BANNER")),
                compare("Navigation display", "flex", self._observe("NAVIGATION").display),
                compare("Banner visibility", "visible", self._observe("BANNER").visibility),
            ],
        )
        filters = (
            "SORT",
            "PRICE_RANGE",
            "SEARCH",
            "SEARCH_RESET",
            "SEARCH_SUBMIT",
            "CATEGORIES",
            "BRANDS",
            "ECO",
        )
        for control in ("SORT", "SEARCH", "PRICE_RANGE", "CATEGORIES", "BRANDS", "ECO"):
            self._ready(control)
        ranges = self._observe("PRICE_RANGE").count
        self._checkpoint(
            "Catalog filters",
            [
                *self._controls(filters),
                rules.match("Price range controls", "at least two", ranges, ranges >= 2),
                compare("Sort display", "block", self._observe("SORT").display),
                compare("Search visibility", "visible", self._observe("SEARCH").visibility),
            ],
        )
        count = self._observe("CARDS").count
        grid = ("CARDS", "CARD_NAMES", "CARD_IMAGES", "PAGINATION", "FOOTER")
        self._checkpoint(
            "Catalog product grid",
            [
                *self._controls(grid),
                compare("Product card names", count, self._observe("CARD_NAMES").count),
                compare("Product card images", count, self._observe("CARD_IMAGES").count),
                compare("Product card display", "flex", self._observe("CARDS").display),
                compare("Footer display", "block", self._observe("FOOTER").display),
            ],
        )
        product = self.settings.product
        marker = self._marker()
        self._fill("SEARCH", product)
        self._click("SEARCH_SUBMIT", "Submit product search")
        search = self._network(marker, "catalog search", rules.is_catalog_search)
        pieces = product.split("'")
        literal = "concat(" + ',"\'",'.join(f"'{part}'" for part in pieces) + ",'')"
        selected = (
            "xpath=//a[starts-with(@data-test,'product-')][.//*[@data-test='product-name' and normalize-space(.)="
            + literal
            + "]]"
        )
        card = self.ui.wait(
            "Configured product appears", lambda: self.ui.observe(selected), lambda row: row.visible
        )
        path = urlsplit(card.href).path
        product_id = path.rsplit("/", 1)[-1]
        marker = self._marker()
        self.ui.click("Open configured product", selected)
        state = self.ui.wait(
            "Product identity settles",
            lambda: self._observe("PRODUCT_NAME"),
            lambda item: item.visible and item.text == product,
        )
        rows = self._controls(
            ("PRODUCT_NAME", "PRICE", "DESCRIPTION", "QUANTITY", "ADD_TO_CART"), ("QUANTITY", "ADD_TO_CART")
        )
        rows.extend(
            [
                compare("Configured product name", product, state.text),
                rules.match(
                    "Selected product route",
                    "/product/{id}",
                    path,
                    path.startswith("/product/") and bool(product_id),
                ),
            ]
        )
        detail = (
            self._network(
                marker, "selected product detail", lambda row: rules.is_product_detail(row, product_id)
            )
            if self.api
            else None
        )
        network = (
            (rules.search(search, product, product_id), rules.product(detail, product, product_id))
            if detail
            else ()
        )
        self._checkpoint("Configured product is ready to buy", rows, network)
        expected = rules.OrderExpectation.from_price(self._observe("PRICE").text, self.settings.quantity)
        self._fill("QUANTITY", str(expected.quantity))
        marker = self._marker()
        self._click("ADD_TO_CART", "Add configured product to cart")
        return PreparedProduct(product_id, expected, marker)

    def _cart(self, product: PreparedProduct) -> str:
        added = self._network(
            product.marker,
            "add configured cart item",
            lambda row: row.method == "POST" and re.fullmatch(r"/carts/[^/]+", row.path) is not None,
            unique=True,
        )
        cart = added.path.removeprefix("/carts/")
        self._click("CART_LINK", "Open application cart")
        line = self._ready("CART_PRODUCT")
        expected = product.expected
        name = self.settings.product
        rows = [
            *self._controls(
                ("CART_PRODUCT", "CART_QUANTITY", "CART_PROCEED"), ("CART_QUANTITY", "CART_PROCEED")
            ),
            rules.match("Cart product", name, line.text, name in line.text),
            compare("Cart quantity", str(expected.quantity), self._observe("CART_QUANTITY").value),
            rules.money("Cart unit price", expected.unit, self._observe("CART_PRICE").text),
            rules.money("Cart line total", expected.total, self._observe("LINE_TOTAL").text),
            rules.money("Cart total", expected.total, self._observe("CART_TOTAL").text),
        ]
        network = ()
        if self.api:
            state = self._network(
                product.marker,
                "cart state",
                lambda row: row.method == "GET" and row.path == f"/carts/{cart}",
            )
            network = (
                rules.cart_addition(added, product.identity, expected.quantity),
                rules.cart_state(state, product.identity, expected.quantity),
            )
        self._checkpoint("Cart contains the configured product and quantity", rows, network)
        self._click("CART_PROCEED", "Proceed from cart")
        return cart

    def _identity(self) -> None:
        if self.authenticated:
            self._ready("AUTHENTICATED_PROCEED")
            controls = ("AUTHENTICATED_PROCEED",)
            self._checkpoint("Authenticated checkout is ready", self._controls(controls, controls))
            self._click("AUTHENTICATED_PROCEED", "Proceed as the authenticated customer")
            return
        self._ready("GUEST_TAB")
        self._click("GUEST_TAB", "Choose guest checkout")
        fields = {"GUEST_EMAIL": "email", "GUEST_FIRST": "firstName", "GUEST_LAST": "lastName"}
        for control, key in fields.items():
            self._fill(control, self.settings.guest[key])
        inputs = (*fields, "GUEST_SUBMIT")
        rows = self._controls(("GUEST_TAB", *inputs), inputs)
        for control, key in fields.items():
            matches = self._observe(control).value == self.settings.guest[key]
            rows.append(
                rules.match(
                    _name(control),
                    "configured synthetic input (redacted)",
                    "matching input (redacted)" if matches else "different input (redacted)",
                    matches,
                )
            )
        self._checkpoint("Guest identity is complete", rows)
        self._click("GUEST_SUBMIT", "Submit guest identity once")
        self._ready("GUEST_PROCEED")
        self._click("GUEST_PROCEED", "Proceed as the configured guest")

    def _billing(self) -> None:
        a = self.settings.billing
        self._ready("COUNTRY")
        if self.authenticated:
            self.ui.wait(
                "Saved billing address is populated",
                lambda: self._observe("POSTAL_CODE"),
                lambda field: field.visible and bool(field.value.strip()),
            )
        marker = self._marker()
        self.ui.select("Select billing country", BY["COUNTRY"], a["country"])
        self._fill("POSTAL_CODE", a["postalCode"])
        self._fill("HOUSE_NUMBER", a["houseNumber"])
        # Toolshop debounces the postcode and house number independently for 300 ms.
        lookup_ready_after = monotonic() + 0.3
        lookup = "/postcode-lookup"
        self._network(
            marker,
            "billing address settlement",
            lambda row: row.path == lookup and row.method == "GET" and row.status == 200,
        )
        self.ui.wait(
            "Billing address lookups have finished",
            lambda: (
                monotonic() >= lookup_ready_after
                and not self.ui.browser.has_pending_request(marker, "GET", lookup)
                and not self._observe("POSTCODE_LOOKUP_LOADING").visible
            ),
            bool,
        )
        self._settle_address(("STREET", "CITY", "STATE"))
        fields = {"STREET": "street", "CITY": "city", "STATE": "state"}
        for key, name in fields.items():
            self._fill(key, a[name])
        fields.update({"POSTAL_CODE": "postalCode", "HOUSE_NUMBER": "houseNumber"})
        controls = ("COUNTRY", *fields, "BILLING_PROCEED")
        rows = self._controls(controls, controls)
        rows.append(compare("Billing country", a["country"], self._observe("COUNTRY").selected_text))
        rows.extend(
            compare(f"Billing {_name(key)}", a[name], self._observe(key).value)
            for key, name in fields.items()
        )
        self._checkpoint("Billing address is complete", rows)
        self._click("BILLING_PROCEED", "Proceed to demo payment")

    def _payment(self) -> None:
        payment = self.settings.payment
        self._ready("PAYMENT_METHOD")
        self.ui.select("Choose configured demo payment", BY["PAYMENT_METHOD"], payment)
        controls = ("PAYMENT_METHOD", "PAYMENT_CHECK")
        rows = self._controls(controls, controls)
        rows.append(compare("Payment method", payment, self._observe("PAYMENT_METHOD").selected_text))
        self._checkpoint("Configured payment method is selected", rows)
        marker = self._marker()
        self._click("PAYMENT_CHECK", "Check configured demo payment once")
        state = self._ready("PAYMENT_SUCCESS")
        message = "Payment was successful"
        network = ()
        if self.api:
            payment_check = self._network(
                marker,
                "payment check",
                lambda row: row.method == "POST" and row.path == "/payment/check",
                unique=True,
            )
            network = (rules.payment(payment_check, payment),)
        self._checkpoint(
            "Demo payment is accepted",
            [rules.match("Payment check", message, state.text, message in state.text)],
            network,
        )

    def _order(self, product: PreparedProduct, cart: str) -> None:
        marker = self._marker()
        self._click("CONFIRM", "Confirm the demo order once")
        observed = Observation()
        exchanges: list[Exchange] = []
        message = "Thanks for your order!"
        expected = message + " and one complete invoice number"

        def accepted() -> bool:
            nonlocal observed, exchanges
            observed = self._observe("CONFIRMATION")
            if self.api:
                exchanges = [
                    row
                    for row in self.ui.browser.traffic_since(marker)
                    if row.method == "POST" and row.path in {"/invoices", "/invoices/guest"}
                ]
                if len(exchanges) > 1 or any(not 200 <= row.status < 300 for row in exchanges):
                    raise AssertionError("Expected exactly one accepted order mutation.")
            return (
                observed.visible
                and message in observed.text
                and bool(rules.invoice(observed.text))
                and (not self.api or len(exchanges) == 1)
            )

        try:
            self.ui.wait("Order confirmation is displayed", accepted, bool)
        except Exception as original:
            try:
                self._checkpoint(
                    "Order attempt did not settle",
                    [
                        rules.match("Order confirmation", expected, observed.text, False),
                        *([compare("Observed order mutations", 1, len(exchanges))] if self.api else []),
                    ],
                    tuple(rules.order(row, observed.text, product.expected, cart) for row in exchanges[:2]),
                )
            except Exception as diagnostic:
                original.add_note(str(diagnostic))
            raise
        rows = [rules.match("Order confirmation", expected, observed.text, True)]
        if self.api:
            rows.append(compare("Observed order mutations", 1, len(exchanges)))
        self._checkpoint(
            "Order confirmation and invoice",
            rows,
            tuple(rules.order(row, observed.text, product.expected, cart) for row in exchanges),
        )

    def _register(self, account: Account) -> None:
        self.ui.open(urljoin(self.base, "/auth/register"))
        self._ready("REGISTER_FIRST")
        self._fill("REGISTER_FIRST", account.first_name)
        self._fill("REGISTER_LAST", account.last_name)
        self._fill("REGISTER_DOB", "1990-01-15")
        a = self.settings.billing
        self.ui.select("Select registration country", BY["REGISTER_COUNTRY"], a["country"])
        self._fill("REGISTER_POSTAL", a["postalCode"])
        self._fill("REGISTER_HOUSE", a["houseNumber"])
        self._settle_address(("REGISTER_STREET", "REGISTER_CITY", "REGISTER_STATE"))
        for name in ("street", "city", "state"):
            self._fill("REGISTER_" + name.upper(), a[name])
        self._fill("REGISTER_PHONE", "2025550108")
        self._fill("REGISTER_EMAIL", account.email)
        self._fill("REGISTER_PASSWORD", account.password)
        marker = self._marker()
        self._click("REGISTER_SUBMIT", "Submit registration once")
        registered = self._network(
            marker,
            "new account registration",
            lambda row: row.method == "POST" and row.path == "/users/register",
            unique=True,
        )
        controls = ("LOGIN_EMAIL", "LOGIN_PASSWORD", "LOGIN_SUBMIT")
        if 200 <= registered.status < 300:
            self.ui.wait(
                "Registration returns to sign in",
                self.ui.browser.current_url,
                lambda url: urlsplit(url).path.startswith("/auth/login"),
            )
            for control in controls:
                self._ready(control)
        self._checkpoint(
            "A new synthetic account is registered",
            self._controls(controls, controls),
            (rules.registration(registered),),
        )

    def _sign_in(self, account: Account) -> None:
        self.ui.open(urljoin(self.base, "/auth/login"))
        self._ready("LOGIN_EMAIL")
        controls = ("LOGIN_EMAIL", "LOGIN_PASSWORD", "LOGIN_SUBMIT")
        self._checkpoint("Customer sign-in controls are ready", self._controls(controls, controls))
        self._fill("LOGIN_EMAIL", account.email)
        self._fill("LOGIN_PASSWORD", account.password)
        marker = self._marker()
        self._click("LOGIN_SUBMIT", "Submit credentials once")
        login = self._network(
            marker,
            "account login",
            lambda row: row.method == "POST" and row.path == "/users/login",
            unique=True,
        )
        heading = self._observe("ACCOUNT")
        if login.status == 200:
            heading = self.ui.wait(
                "Account page is displayed",
                lambda: self._observe("ACCOUNT"),
                lambda state: state.visible and state.text == "My account",
            )
        self._checkpoint(
            "Customer session is confirmed",
            [compare("Account heading", "My account", heading.text)],
            (rules.login(login),),
        )
