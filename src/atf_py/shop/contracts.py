"""Independent order arithmetic and application-specific browser API comparisons."""

import json
import re
from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit

from ..api import Exchange
from ..core import Comparison, compare
from ..ui import NetworkValidation


def match(name: str, expected: object, observed: object, accepted: bool) -> Comparison:
    return Comparison(
        name, str(expected), "" if observed is None else str(observed), accepted
    )


def cents(value: str) -> int | None:
    result = re.fullmatch(r"([0-9]{1,14})(?:\.([0-9]{1,2}))?", value.strip())
    if result is None:
        return None
    major, minor = result.groups()
    return int(major) * 100 + int((minor or "").ljust(2, "0"))


def amount(value: int) -> str:
    return f"{value // 100}.{value % 100:02d}"


@dataclass(frozen=True, slots=True)
class OrderExpectation:
    unit: int
    quantity: int

    @property
    def total(self) -> int:
        return self.unit * self.quantity

    @classmethod
    def from_price(cls, displayed: str, quantity: int) -> "OrderExpectation":
        unit = cents(displayed)
        if (
            not unit
            or type(quantity) is not int
            or quantity <= 0
            or unit * quantity > 2**53 - 1
        ):
            raise ValueError(
                "The unit price and quantity must result in a positive exact order total."
            )
        return cls(unit, quantity)


def invoice(confirmation: str) -> str:
    candidates = re.findall(r"(?<![\w-])INV-\S+", confirmation)
    if len(candidates) != 1:
        return ""
    token = candidates[0].rstrip(".,:;!?")
    return token if re.fullmatch(r"INV-[\w-]+", token) else ""


def money(name: str, expected: int, observed: str) -> Comparison:
    value = observed.strip()
    return match(
        name,
        "$" + amount(expected),
        observed,
        value.startswith("$") and cents(value[1:]) == expected,
    )


def _object(raw: str) -> dict:
    value = json.loads(raw) if raw else None
    return value if isinstance(value, dict) else {}


def _rows(container: dict, key: str) -> list[dict]:
    data = container.get(key)
    return (
        [row for row in data if isinstance(row, dict)] if isinstance(data, list) else []
    )


def _validation(
    row: Exchange, *comparisons: Comparison, status: int | None = 200
) -> NetworkValidation:
    correct = row.status == status if status is not None else 200 <= row.status < 300
    return NetworkValidation(
        row,
        (
            match("API HTTP status", status or "HTTP 2xx", row.status, correct),
            match(
                "API response content type",
                "application/json",
                row.content_type,
                "application/json" in row.content_type.lower(),
            ),
            *comparisons,
        ),
    )


def is_catalog_search(row: Exchange) -> bool:
    return row.path == "/products/search" and row.method in {"GET", "QUERY"}


def is_product_detail(row: Exchange, product_id: str) -> bool:
    return row.method == "GET" and row.path == f"/products/{product_id}"


def search(row: Exchange, name: str, identity: str) -> NetworkValidation:
    query = (
        _object(row.request_json).get("q")
        or parse_qs(urlsplit(row.url).query).get("q", [""])[0]
    )
    found = any(
        item.get("id") == identity and item.get("name") == name
        for item in _rows(_object(row.response_json), "data")
    )
    return _validation(
        row,
        compare("API search query", name, query),
        match(
            "API selected product belongs to search",
            f"{name} / {identity}",
            f"{name} / {identity}" if found else "missing from search result",
            found,
        ),
    )


def product(row: Exchange, name: str, identity: str) -> NetworkValidation:
    detail = _object(row.response_json)
    return _validation(
        row,
        compare("API product name", name, detail.get("name")),
        compare("API product id", identity, detail.get("id")),
    )


def registration(row: Exchange) -> NetworkValidation:
    return _validation(
        row,
        compare(
            "Registration request route",
            "POST /users/register",
            f"{row.method} {row.path}",
        ),
        status=None,
    )


def login(row: Exchange) -> NetworkValidation:
    result = _object(row.response_json)
    present = any(
        result.get(key) == "[redacted]"
        for key in ("access_token", "accessToken", "token")
    )
    return _validation(
        row,
        match(
            "API login token",
            "present token, value redacted",
            "present token, value redacted" if present else "token unavailable",
            present,
        ),
    )


def cart_addition(row: Exchange, identity: str, quantity: int) -> NetworkValidation:
    body = _object(row.request_json)
    observed = body.get("quantity")
    return _validation(
        row,
        compare("API cart request product", identity, body.get("product_id")),
        match(
            "API cart request quantity",
            quantity,
            observed,
            type(observed) is int and observed == quantity,
        ),
    )


def cart_state(row: Exchange, identity: str, quantity: int) -> NetworkValidation:
    present = any(
        entry.get("product_id") == identity
        and type(entry.get("quantity")) is int
        and entry["quantity"] == quantity
        for entry in _rows(_object(row.response_json), "cart_items")
    )
    expected = f"{identity} x {quantity}"
    return _validation(
        row,
        match(
            "API cart contains configured line",
            expected,
            expected if present else "matching line absent",
            present,
        ),
    )


def payment(row: Exchange, configured: str) -> NetworkValidation:
    return _validation(
        row,
        compare(
            "API payment method",
            configured.lower().replace(" ", "-"),
            _object(row.request_json).get("payment_method"),
        ),
        compare(
            "API payment confirmation",
            "Payment was successful",
            _object(row.response_json).get("message"),
        ),
    )


def order(
    row: Exchange, confirmation: str, expected: OrderExpectation, cart: str
) -> NetworkValidation:
    body = _object(row.response_json)
    invoice_number = body.get("invoice_number", "")
    order_id, total = body.get("id"), body.get("total")
    return _validation(
        row,
        match(
            "API order id",
            "non-empty",
            order_id,
            isinstance(order_id, (str, int, float)) and bool(str(order_id).strip()),
        ),
        match("API invoice number", "non-empty", invoice_number, bool(invoice_number)),
        compare("UI/API invoice correlation", invoice_number, invoice(confirmation)),
        match(
            "API order total",
            amount(expected.total),
            total,
            type(total) in (int, float) and cents(str(total)) == expected.total,
        ),
        compare(
            "API order uses active cart", cart, _object(row.request_json).get("cart_id")
        ),
        status=None,
    )
