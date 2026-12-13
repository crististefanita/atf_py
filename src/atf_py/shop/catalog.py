"""Catalogue navigation captures the selected product and the detail page it opens."""

from dataclasses import dataclass
from urllib.parse import urljoin, urlsplit

from ..core import compare
from . import contracts as rules
from .evidence import ShopEvidence
from .settings import ShopSettings


@dataclass(frozen=True, slots=True)
class PreparedProduct:
    identity: str
    expected: rules.OrderExpectation
    marker: int


def inspect_first_product(evidence: ShopEvidence, base: str) -> None:
    evidence.ui.open(base)
    card = evidence.ready("CARDS")
    name = evidence.ready("CARD_NAMES").text
    evidence.click("CARDS", "Open the selected product")
    detail = evidence.ready("PRODUCT_NAME")
    purchase = evidence.observe("ADD_TO_CART")
    expected_route = urlsplit(urljoin(base, card.href)).path
    route = urlsplit(evidence.ui.browser.current_url()).path
    evidence.checkpoint(
        "Product detail preserves catalog identity",
        [
            rules.match(
                "Catalog product identity", "non-empty", name, bool(name.strip())
            ),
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
            rules.match("Price range controls", "at least two", ranges, ranges >= 2),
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
    state = evidence.ui.wait(
        "Product identity settles",
        lambda: evidence.observe("PRODUCT_NAME"),
        lambda item: item.visible and item.text == product,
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
            compare("Configured product name", product, state.text),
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
