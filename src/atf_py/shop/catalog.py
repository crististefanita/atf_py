"""Catalogue navigation captures the selected product and the detail page it opens."""

import re
from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

from ..core import compare
from . import contracts as rules
from .controls import CONTROLS as BY
from .evidence import ShopEvidence
from .settings import ShopSettings


@dataclass(frozen=True, slots=True)
class PreparedProduct:
    identity: str
    expected: rules.OrderExpectation
    marker: int


def _observe_product_name(evidence: ShopEvidence) -> str:
    heading = evidence.observe("PRODUCT_NAME")
    if not heading.visible:
        return ""
    if not heading.text.endswith("ECO"):
        return heading.text
    badge = evidence.ui.observe(BY["PRODUCT_NAME"] + " > [data-test='eco-badge']")
    return (
        re.sub(r"\s+ECO\Z", "", heading.text)
        if badge.visible and badge.text == "ECO"
        else heading.text
    )


def inspect_first_product(evidence: ShopEvidence, base: str) -> None:
    evidence.ui.open(base)
    name = evidence.ready("CARD_NAMES").text
    name_check = "Catalog product has a name"
    evidence.checkpoint(name_check, [rules.match(name_check, "nonblank text", name, bool(name.strip()))])

    card = evidence.ready("CARDS")
    expected_route = urlsplit(urljoin(evidence.ui.browser.current_url(), card.href)).path
    evidence.click("CARDS", "Open the selected product")
    route = evidence.ui.wait(
        "Product page opens",
        lambda: urlsplit(evidence.ui.browser.current_url()).path,
        lambda path: path.startswith("/product/"),
    )
    evidence.checkpoint("Product detail preserves catalog route", [compare("Selected product route", expected_route, route)])

    detail = evidence.ui.wait(
        "Product detail name appears", lambda: _observe_product_name(evidence), lambda value: bool(value.strip())
    )
    name_preserved = "Selected product name is preserved"
    evidence.checkpoint(name_preserved, [compare(name_preserved, name, detail)])

    purchase = evidence.observe("ADD_TO_CART")
    purchase_action = "Product detail offers its purchase action"
    evidence.checkpoint(purchase_action, [rules.match(
        purchase_action, "Add to cart", purchase.text, purchase.visible and purchase.text == "Add to cart"
    )])


def prepare_product(
    evidence: ShopEvidence, base: str, settings: ShopSettings, api: bool
) -> PreparedProduct:
    evidence.ui.open(base)
    evidence.ready("CARDS")
    evidence.checkpoint(
        "Catalog home structure",
        [
            *evidence.controls(("NAVIGATION", "BRAND", "BANNER")),
            compare(
                "Navigation display", "flex", evidence.observe("NAVIGATION").display
            ),
            compare(
                "Banner visibility", "visible", evidence.observe("BANNER").visibility
            ),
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
        evidence.ready(control)
    ranges = evidence.observe("PRICE_RANGE").count
    evidence.checkpoint(
        "Catalog filters",
        [
            *evidence.controls(filters),
            rules.match("Price range controls", ">= 2", ranges, ranges >= 2),
            compare("Sort display", "block", evidence.observe("SORT").display),
            compare(
                "Search visibility", "visible", evidence.observe("SEARCH").visibility
            ),
        ],
    )
    count = evidence.observe("CARDS").count
    grid = ("CARDS", "CARD_NAMES", "CARD_IMAGES", "PAGINATION", "FOOTER")
    evidence.checkpoint(
        "Catalog product grid",
        [
            *evidence.controls(grid),
            compare("Product card names", count, evidence.observe("CARD_NAMES").count),
            compare(
                "Product card images", count, evidence.observe("CARD_IMAGES").count
            ),
            compare("Product card display", "flex", evidence.observe("CARDS").display),
            compare("Footer display", "block", evidence.observe("FOOTER").display),
        ],
    )
    product = settings.product
    marker = evidence.marker()
    evidence.fill("SEARCH", product)
    evidence.click("SEARCH_SUBMIT", "Submit product search")
    search = evidence.network(marker, "catalog search", rules.is_catalog_search)
    pieces = product.split("'")
    literal = "concat(" + ',"\'",'.join(f"'{part}'" for part in pieces) + ",'')"
    selected = (
        "xpath=//a[starts-with(@data-test,'product-')][.//*[@data-test='product-name' and normalize-space(.)="
        + literal
        + "]]"
    )
    card = evidence.ui.wait(
        "Configured product appears",
        lambda: evidence.ui.observe(selected),
        lambda row: row.visible,
    )
    path = urlsplit(urljoin(base, card.href)).path
    product_id = path.rsplit("/", 1)[-1]
    marker = evidence.marker()
    evidence.ui.click("Open configured product", selected)
    name = evidence.ui.wait(
        "Product identity settles",
        lambda: _observe_product_name(evidence),
        lambda value: value == product,
    )
    actual_path = urlsplit(evidence.ui.browser.current_url()).path
    route_matches = (
        path.startswith("/product/") and bool(product_id) and path == actual_path
    )
    rows = evidence.controls(
        ("PRODUCT_NAME", "PRICE", "DESCRIPTION", "QUANTITY", "ADD_TO_CART"),
        ("QUANTITY", "ADD_TO_CART"),
    )
    rows.extend(
        [
            compare("Configured product name", product, name),
            rules.match(
                "Selected product route",
                path,
                actual_path,
                route_matches,
            ),
        ]
    )
    detail = (
        evidence.network(
            marker,
            "selected product detail",
            lambda row: rules.is_product_detail(row, product_id),
        )
        if api and route_matches
        else None
    )
    network = (
        (
            rules.search(search, product, product_id),
            rules.product(detail, product, product_id),
        )
        if detail
        else ()
    )
    evidence.checkpoint("Configured product is ready to buy", rows, network)
    expected = rules.OrderExpectation.from_price(
        evidence.observe("PRICE").text, settings.quantity
    )
    evidence.fill("QUANTITY", str(expected.quantity))
    marker = evidence.marker()
    evidence.click("ADD_TO_CART", "Add configured product to cart")
    return PreparedProduct(product_id, expected, marker)
