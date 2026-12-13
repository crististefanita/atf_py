"""Checkout from the configured cart to the observed order and invoice."""

import re
from time import monotonic

from ..api import Exchange
from ..core import compare
from ..ui import Observation
from . import contracts as rules
from .catalog import PreparedProduct
from .controls import CONTROLS as BY
from .evidence import ShopEvidence, control_name
from .settings import ShopSettings


def complete_checkout(
    evidence: ShopEvidence,
    settings: ShopSettings,
    product: PreparedProduct,
    authenticated: bool,
    api: bool,
) -> None:
    cart = _cart(evidence, settings.product, product, api)
    _identity(evidence, settings, authenticated)
    _billing(evidence, settings, authenticated)
    _payment(evidence, settings.payment, api)
    _order(evidence, product, cart, api)


def _cart(
    evidence: ShopEvidence, name: str, product: PreparedProduct, api: bool
) -> str:
    added = evidence.network(
        product.marker,
        "add configured cart item",
        lambda row: (
            row.method == "POST" and re.fullmatch(r"/carts/[^/]+", row.path) is not None
        ),
        unique=True,
    )
    cart = added.path.removeprefix("/carts/")
    evidence.click("CART_LINK", "Open application cart")
    line = evidence.ready("CART_PRODUCT")
    expected = product.expected
    rows = [
        *evidence.controls(
            ("CART_PRODUCT", "CART_QUANTITY", "CART_PROCEED"),
            ("CART_QUANTITY", "CART_PROCEED"),
        ),
        rules.match("Cart product", name, line.text, name in line.text),
        compare(
            "Cart quantity",
            str(expected.quantity),
            evidence.observe("CART_QUANTITY").value,
        ),
        rules.money(
            "Cart unit price", expected.unit, evidence.observe("CART_PRICE").text
        ),
        rules.money(
            "Cart line total", expected.total, evidence.observe("LINE_TOTAL").text
        ),
        rules.money("Cart total", expected.total, evidence.observe("CART_TOTAL").text),
    ]
    network = ()
    if api:
        state = evidence.network(
            product.marker,
            "cart state",
            lambda row: row.method == "GET" and row.path == f"/carts/{cart}",
        )
        network = (
            rules.cart_addition(added, product.identity, expected.quantity),
            rules.cart_state(state, product.identity, expected.quantity),
        )
    evidence.checkpoint(
        "Cart contains the configured product and quantity", rows, network
    )
    evidence.click("CART_PROCEED", "Proceed from cart")
    return cart


def _identity(
    evidence: ShopEvidence, settings: ShopSettings, authenticated: bool
) -> None:
    if authenticated:
        evidence.ready("AUTHENTICATED_PROCEED")
        controls = ("AUTHENTICATED_PROCEED",)
        evidence.checkpoint(
            "Authenticated checkout is ready", evidence.controls(controls, controls)
        )
        evidence.click("AUTHENTICATED_PROCEED", "Proceed as the authenticated customer")
        return
    evidence.ready("GUEST_TAB")
    evidence.click("GUEST_TAB", "Choose guest checkout")
    fields = {
        "GUEST_EMAIL": "email",
        "GUEST_FIRST": "firstName",
        "GUEST_LAST": "lastName",
    }
    for control, key in fields.items():
        evidence.fill(control, settings.guest[key])
    inputs = (*fields, "GUEST_SUBMIT")
    rows = evidence.controls(("GUEST_TAB", *inputs), inputs)
    for control, key in fields.items():
        matches = evidence.observe(control).value == settings.guest[key]
        rows.append(
            rules.match(
                control_name(control),
                "configured synthetic input (redacted)",
                "matching input (redacted)"
                if matches
                else "different input (redacted)",
                matches,
            )
        )
    evidence.checkpoint("Guest identity is complete", rows)
    evidence.click("GUEST_SUBMIT", "Submit guest identity once")
    evidence.ready("GUEST_PROCEED")
    evidence.click("GUEST_PROCEED", "Proceed as the configured guest")


def _billing(
    evidence: ShopEvidence, settings: ShopSettings, authenticated: bool
) -> None:
    a = settings.billing
    evidence.ready("COUNTRY")
    if authenticated:
        evidence.ui.wait(
            "Saved billing address is populated",
            lambda: evidence.observe("POSTAL_CODE"),
            lambda field: field.visible and bool(field.value.strip()),
        )
    marker = evidence.marker()
    evidence.ui.select("Select billing country", BY["COUNTRY"], a["country"])
    evidence.fill("POSTAL_CODE", a["postalCode"])
    evidence.fill("HOUSE_NUMBER", a["houseNumber"])
    # Toolshop debounces the postcode and house number independently for 300 ms.
    lookup_ready_after = monotonic() + 0.3
    lookup = "/postcode-lookup"
    evidence.network(
        marker,
        "billing address settlement",
        lambda row: row.path == lookup and row.method == "GET" and row.status == 200,
    )
    evidence.ui.wait(
        "Billing address lookups have finished",
        lambda: (
            monotonic() >= lookup_ready_after
            and not evidence.ui.browser.has_pending_request(marker, "GET", lookup)
            and not evidence.observe("POSTCODE_LOOKUP_LOADING").visible
        ),
        bool,
    )
    evidence.settle_address(("STREET", "CITY", "STATE"))
    fields = {"STREET": "street", "CITY": "city", "STATE": "state"}
    for key, name in fields.items():
        evidence.fill(key, a[name])
    fields.update({"POSTAL_CODE": "postalCode", "HOUSE_NUMBER": "houseNumber"})
    controls = ("COUNTRY", *fields, "BILLING_PROCEED")
    rows = evidence.controls(controls, controls)
    rows.append(
        compare(
            "Billing country", a["country"], evidence.observe("COUNTRY").selected_text
        )
    )
    rows.extend(
        compare(f"Billing {control_name(key)}", a[name], evidence.observe(key).value)
        for key, name in fields.items()
    )
    evidence.checkpoint("Billing address is complete", rows)
    evidence.click("BILLING_PROCEED", "Proceed to demo payment")


def _payment(evidence: ShopEvidence, payment: str, api: bool) -> None:
    evidence.ready("PAYMENT_METHOD")
    evidence.ui.select("Choose configured demo payment", BY["PAYMENT_METHOD"], payment)
    controls = ("PAYMENT_METHOD", "PAYMENT_CHECK")
    rows = evidence.controls(controls, controls)
    rows.append(
        compare(
            "Payment method", payment, evidence.observe("PAYMENT_METHOD").selected_text
        )
    )
    evidence.checkpoint("Configured payment method is selected", rows)
    marker = evidence.marker()
    evidence.click("PAYMENT_CHECK", "Check configured demo payment once")
    state = evidence.ready("PAYMENT_SUCCESS")
    message = "Payment was successful"
    network = ()
    if api:
        payment_check = evidence.network(
            marker,
            "payment check",
            lambda row: row.method == "POST" and row.path == "/payment/check",
            unique=True,
        )
        network = (rules.payment(payment_check, payment),)
    evidence.checkpoint(
        "Demo payment is accepted",
        [rules.match("Payment check", message, state.text, message in state.text)],
        network,
    )


def _order(
    evidence: ShopEvidence, product: PreparedProduct, cart: str, api: bool
) -> None:
    marker = evidence.marker()
    evidence.click("CONFIRM", "Confirm the demo order once")
    observed = Observation()
    exchanges: list[Exchange] = []
    message = "Thanks for your order!"
    expected = message + " and one complete invoice number"

    def accepted() -> bool:
        nonlocal observed, exchanges
        observed = evidence.observe("CONFIRMATION")
        if api:
            exchanges = [
                row
                for row in evidence.ui.browser.traffic_since(marker)
                if row.method == "POST" and row.path in {"/invoices", "/invoices/guest"}
            ]
            if len(exchanges) > 1 or any(
                not 200 <= row.status < 300 for row in exchanges
            ):
                raise AssertionError("Expected exactly one accepted order mutation.")
        return (
            observed.visible
            and message in observed.text
            and bool(rules.invoice(observed.text))
            and (not api or len(exchanges) == 1)
        )

    try:
        evidence.ui.wait("Order confirmation is displayed", accepted, bool)
    except Exception as original:
        try:
            evidence.checkpoint(
                "Order attempt did not settle",
                [
                    rules.match("Order confirmation", expected, observed.text, False),
                    *(
                        [compare("Observed order mutations", 1, len(exchanges))]
                        if api
                        else []
                    ),
                ],
                tuple(
                    rules.order(row, observed.text, product.expected, cart)
                    for row in exchanges[:2]
                ),
            )
        except Exception as diagnostic:  # noqa: BLE001
            original.add_note(str(diagnostic))
        raise
    rows = [rules.match("Order confirmation", expected, observed.text, True)]
    if api:
        rows.append(compare("Observed order mutations", 1, len(exchanges)))
    evidence.checkpoint(
        "Order confirmation and invoice",
        rows,
        tuple(
            rules.order(row, observed.text, product.expected, cart) for row in exchanges
        ),
    )
