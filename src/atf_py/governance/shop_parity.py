"""Reconcile the ordered Shop expectations of two admitted browser runs."""

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from . import match_run

_ULID = re.compile(r"[0-7][0-9A-HJKMNP-TV-Z]{25}", re.IGNORECASE)
_RENDERED_LABEL = re.compile(r"(?:^| · )Rendered · [^·]+$")
_RENDERED_BOX = re.compile(r"count=[1-9][0-9]*; area=[1-9][0-9]*x[1-9][0-9]*")
_RENDERED_EXPECTATION = "count >= 1 and area > 0"
_CONFIRMATION = "Order confirmation"
_ORDER_ID = "API order id"
_INVOICE_ID = "API invoice number"
_INVOICE_LINK = "UI/API invoice correlation"
_CART_LINK = "API order uses active cart"
_API_POLICIES = {"existing-account", "new-account", "guest-api"}
_API_IDENTITIES = {_ORDER_ID, _INVOICE_ID, _INVOICE_LINK, _CART_LINK}


def _require(condition, explanation: str) -> None:
    if not condition:
        raise ValueError(f"REPORT-ENGINE-PARITY: {explanation}")


def _comparison_name(label: str) -> str:
    return label.rsplit(" · ", 1)[-1]


def _comparison_values(row):
    expected, actual = row["expected"], row["actual"]
    if expected != _RENDERED_EXPECTATION or not _RENDERED_LABEL.search(row["name"]):
        return expected, actual
    _require(
        isinstance(actual, str) and _RENDERED_BOX.fullmatch(actual),
        f"{row['name']}: expected a positive measured area",
    )
    return expected, "<positive area>"


def _project_case(case: dict, policy: str):
    from ..shop_contracts import invoice

    events = case["events"]
    exchanges = [exchange for event in events for exchange in event["exchanges"]]
    comparisons = [row for event in events for row in event["comparisons"]]
    comparisons += [row for exchange in exchanges for row in exchange["comparisons"]]
    issued = [
        row
        for row in comparisons
        if _comparison_name(row["name"]) in _API_IDENTITIES | {_CONFIRMATION}
    ]
    dynamic = {_comparison_name(row["name"]): row for row in issued}
    expected = {_CONFIRMATION} if policy != "catalog" else set()
    if policy in _API_POLICIES:
        expected.update(_API_IDENTITIES)
    _require(
        len(issued) == len(dynamic) and dynamic.keys() == expected,
        f"{policy}: generated comparisons differ",
    )
    _require(
        bool(exchanges) == (policy in _API_POLICIES),
        f"{policy}: API evidence scope differs",
    )
    _require(
        all(row["passed"] is True for row in comparisons),
        f"{policy}: a business comparison failed",
    )

    replacements = {}
    cart = token = None
    if _CONFIRMATION in dynamic:
        confirmation = dynamic[_CONFIRMATION]
        token = invoice(confirmation["actual"])
        _require(
            token, f"{policy}: the confirmation must contain a complete invoice number"
        )
        replacements[_CONFIRMATION] = (
            confirmation["expected"],
            confirmation["actual"].replace(token, "<invoice>", 1),
        )
    if policy in _API_POLICIES:
        order_id, api_invoice = dynamic[_ORDER_ID], dynamic[_INVOICE_ID]
        linked_invoice, linked_cart = dynamic[_INVOICE_LINK], dynamic[_CART_LINK]
        cart = linked_cart["actual"]
        _require(
            _ULID.fullmatch(order_id["actual"]) and _ULID.fullmatch(cart),
            f"{policy}: invalid issued identity",
        )
        _require(
            linked_cart["expected"] == cart,
            f"{policy}: the order must use the active cart",
        )
        _require(
            api_invoice["actual"]
            == linked_invoice["expected"]
            == linked_invoice["actual"]
            == token,
            f"{policy}: the UI and API must refer to the issued invoice",
        )
        replacements.update(
            {
                _ORDER_ID: (order_id["expected"], "<order>"),
                _INVOICE_ID: (api_invoice["expected"], "<invoice>"),
                _INVOICE_LINK: ("<invoice>", "<invoice>"),
                _CART_LINK: ("<cart>", "<cart>"),
            }
        )

    def project_comparisons(rows):
        return [
            (
                row["name"],
                *replacements.get(
                    _comparison_name(row["name"]), _comparison_values(row)
                ),
                row["passed"],
            )
            for row in rows
        ]

    def project_exchange(exchange):
        path = urlsplit(exchange["url"]).path
        if path.startswith("/carts/"):
            _require(
                cart and path == f"/carts/{cart}",
                f"{policy}: the exchange must use the active cart",
            )
            path = "/carts/<cart>"
        return (
            exchange["method"],
            path,
            exchange["status"],
            project_comparisons(exchange["comparisons"]),
        )

    return [
        (
            event["phase"],
            event["kind"],
            event["title"],
            event["target"],
            bool(event["screenshotSha256"]),
            project_comparisons(event["comparisons"]),
            [project_exchange(exchange) for exchange in event["exchanges"]],
        )
        for event in events
    ]


def compare_shop_runs(first: Path, second: Path) -> None:
    """Compare two native selections after reconciling each with its own original report."""
    from ..shop import SCENARIOS

    expected = {
        (case.identity.test_class, case.identity.method): case.policy
        for case in SCENARIOS
    }
    receipts = [
        json.loads((directory / "native.json").read_bytes())
        for directory in (first, second)
    ]
    audits = [
        match_run(directory, native)
        for directory, native in zip((first, second), receipts, strict=True)
    ]
    _require(
        {item["engine"] for item in receipts} == {"playwright", "selenium"},
        "choose both engines",
    )
    _require(
        all(item["exitCode"] == 0 for item in receipts),
        "both native selections must pass",
    )
    for key in ("sourceCommit", "sourceInputs", "runtimeInputs"):
        _require(
            receipts[0].get(key) == receipts[1].get(key),
            f"the two runs used different {key}",
        )
    for key in ("viewportWidth", "viewportHeight"):
        _require(audits[0][key] == audits[1][key], f"the two runs used different {key}")

    cases = [
        {(row["testClass"], row["method"]): row for row in audit["cases"]}
        for audit in audits
    ]
    for inventory in cases:
        _require(
            inventory.keys() == expected.keys(),
            "the two runs must contain the six owned Shop cases",
        )
        _require(
            all(
                row["outcome"] == "PASS" and row["releaseStatus"] == "RELEASED"
                for row in inventory.values()
            ),
            "each owned browser must pass and release",
        )
    for identity, policy in expected.items():
        left, right = (
            _project_case(inventory[identity], policy) for inventory in cases
        )
        _require(
            left == right,
            f"{identity[0]}#{identity[1]}: ordered business evidence differs",
        )
