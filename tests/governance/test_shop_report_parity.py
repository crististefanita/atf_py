"""Compare the original Practice Shop evidence from both browser engines offline."""

import json
import re
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from atf_py.core import project_root
from atf_py.governance import match_run, verify_shop_cohort
from atf_py.reporting import sha256
from atf_py.shop import SCENARIOS
from atf_py.shop_contracts import invoice

_ULID = re.compile(r"[0-7][0-9A-HJKMNP-TV-Z]{25}", re.IGNORECASE)
_CONFIRMATION = "Order confirmation"
_ORDER_ID = "API order id"
_INVOICE_ID = "API invoice number"
_INVOICE_LINK = "UI/API invoice correlation"
_CART_LINK = "API order uses active cart"
_API_POLICIES = {"existing-account", "new-account", "guest-api"}
_API_IDENTITIES = {_ORDER_ID, _INVOICE_ID, _INVOICE_LINK, _CART_LINK}


def _retained_run(directory: Path, engine: str, expected: dict):
    native = json.loads((directory / "native.json").read_text(encoding="utf-8"))
    audit = match_run(directory, native)
    assert native["engine"] == engine and native["exitCode"] == 0
    cases = {(row["testClass"], row["method"]): row for row in audit["cases"]}
    assert cases.keys() == expected.keys(), f"{engine}: the native Shop selection differs"
    assert all(row["outcome"] == "PASS" and row["releaseStatus"] == "RELEASED" for row in cases.values())
    return (
        cases,
        native["sourceInputs"],
        (audit["viewportWidth"], audit["viewportHeight"]),
    )


def _project_case(case: dict, policy: str):
    events = case["events"]
    exchanges = [exchange for event in events for exchange in event["exchanges"]]
    comparisons = [row for event in events for row in event["comparisons"]]
    comparisons += [row for exchange in exchanges for row in exchange["comparisons"]]
    issued = [row for row in comparisons if row["name"] in _API_IDENTITIES | {_CONFIRMATION}]
    dynamic = {row["name"]: row for row in issued}
    assert len(issued) == len(dynamic), "An issued identity must have one original comparison"
    expected = {_CONFIRMATION} if policy != "catalog" else set()
    if policy in _API_POLICIES:
        expected.update(_API_IDENTITIES)
    assert dynamic.keys() == expected, f"{policy}: the declared generated comparisons differ"
    assert bool(exchanges) == (policy in _API_POLICIES), f"{policy}: offline API evidence scope differs"

    replacements = {}
    cart = None
    if _CONFIRMATION in dynamic:
        confirmation = dynamic[_CONFIRMATION]
        token = invoice(confirmation["actual"])
        assert token, f"{policy}: the confirmation must contain a complete invoice number"
        replacements[_CONFIRMATION] = (
            confirmation["expected"],
            confirmation["actual"].replace(token, "<invoice>", 1),
        )
    if policy in _API_POLICIES:
        order_id, api_invoice = dynamic[_ORDER_ID], dynamic[_INVOICE_ID]
        linked_invoice, linked_cart = dynamic[_INVOICE_LINK], dynamic[_CART_LINK]
        cart = linked_cart["actual"]
        assert _ULID.fullmatch(order_id["actual"]) and _ULID.fullmatch(cart)
        assert linked_cart["expected"] == cart, f"{policy}: the order must use the active cart"
        assert api_invoice["actual"] == linked_invoice["expected"] == linked_invoice["actual"] == token, (
            f"{policy}: the UI and API must refer to the issued invoice"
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
                *replacements.get(row["name"], (row["expected"], row["actual"])),
                row["passed"],
            )
            for row in rows
        ]

    def project_exchange(exchange):
        path = urlsplit(exchange["url"]).path
        if path.startswith("/carts/"):
            assert cart and path == f"/carts/{cart}", (
                f"{policy}: the cart exchange must use the active cart"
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


def test_source_qualified_cohort_rejects_an_unrelated_producing_revision():
    directory = project_root() / "artifacts/reports/shop-pliers-current-source-20261209"
    manifest = json.loads((directory / "manifest.json").read_bytes())
    manifest["sourceRevision"] = "0" * 40
    with pytest.raises(ValueError, match="source, release or pytest outcomes differ"):
        verify_shop_cohort(directory, manifest)


@pytest.mark.parametrize("cohort", ["shop", "shop-pliers-20261209", "shop-pliers-current-source-20261209"])
def test_retained_shop_reports_match_across_engines(cohort):
    expected = {
        (scenario.identity.test_class, scenario.identity.method): scenario.policy for scenario in SCENARIOS
    }
    directory = project_root() / "artifacts/reports" / cohort
    if cohort == "shop-pliers-20261209":
        manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
        revision = manifest["sourceRevision"]
        assert manifest["schemaVersion"] == 1 and re.fullmatch(r"[a-f0-9]{40}", revision)
        assert sorted(run["name"] for run in manifest["engines"]) == [
            "playwright",
            "selenium",
        ]
        names = {
            "audit.json",
            "extent-report.html",
            "native.json",
            "pytest.xml",
            "qualification-inputs.json",
        }
        for run in manifest["engines"]:
            folder = directory / run["name"]
            assert folder.is_dir() and not folder.is_symlink() and not folder.is_junction()
            assert run["passed"] == len(expected)
            assert run["caseMethods"] == [method for _, method in expected]
            assert run["files"].keys() == names == {path.name for path in folder.iterdir()}
            assert all(path.is_file() and not path.is_symlink() for path in folder.iterdir())
            assert {name: sha256(folder / name) for name in names} == run["files"]
            inputs = json.loads((folder / "qualification-inputs.json").read_text(encoding="utf-8"))
            assert inputs["engine"] == run["name"] and inputs["sourceRevision"] == revision
    folders = (
        verify_shop_cohort(directory)
        if cohort == "shop-pliers-current-source-20261209"
        else (directory / "playwright", directory / "selenium")
    )
    playwright, playwright_inputs, playwright_viewport = _retained_run(folders[0], "playwright", expected)
    selenium, selenium_inputs, selenium_viewport = _retained_run(folders[1], "selenium", expected)

    assert playwright_inputs == selenium_inputs, "Compare runs produced from the same execution inputs"
    assert playwright_viewport == selenium_viewport, "Compare runs captured at the same viewport"
    for identity, policy in expected.items():
        assert _project_case(playwright[identity], policy) == _project_case(selenium[identity], policy), (
            f"{identity[0]}#{identity[1]}: retained Playwright and Selenium business evidence differs"
        )
