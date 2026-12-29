import asyncio
import json
import subprocess
from types import SimpleNamespace

import pytest
from playwright.sync_api import Error as PlaywrightError

from atf_py import rag, selenium, shop_contracts
from atf_py.api import Exchange, Traffic, exchange, safe_json
from atf_py.core import Configuration, compare, project_root
from atf_py.governance import (
    inspect_documents,
    match_run,
    native_outcome,
    verify_publications,
)
from atf_py.playwright import PlaywrightBrowser
from atf_py.reporting import sha256
from atf_py.shop import SCENARIOS, Journey
from atf_py.shop_controls import CONTROLS
from atf_py.shop_settings import ShopSettings
from atf_py.ui import Observation, Ui


@pytest.mark.parametrize(
    "key,value",
    [
        ("ui.engine", "phantom"),
        ("ui.headless", "yes"),
        ("ui.timeout.seconds", "-1"),
        ("ui.viewport.width", "0"),
        ("ui.viewport.height", "4000"),
        ("reports.directory", "../foreign"),
        ("reports.directory", "C:\\foreign"),
        ("app.base.url", "https://customer:password@example.test"),
    ],
)
def test_configuration_rejects_invalid_values_before_allocation(key, value):
    with pytest.raises(ValueError, match=key):
        Configuration.load(overrides={key: value})


def test_configuration_resolves_output_from_an_alternate_checkout(tmp_path, monkeypatch):
    root = project_root()
    (tmp_path / "config").mkdir()
    for name in ("pyproject.toml", "config/atf.properties"):
        (tmp_path / name).write_bytes((root / name).read_bytes())
    monkeypatch.chdir(tmp_path / "config")
    assert Configuration.load().reports == tmp_path.resolve() / "artifacts/runs"


@pytest.mark.parametrize("unlock_after", [25, None])
def test_selenium_profile_cleanup_honors_the_browser_wait_budget(monkeypatch, unlock_after):
    elapsed = 0.0

    def sleep(seconds):
        nonlocal elapsed
        elapsed += seconds

    def cleanup():
        if unlock_after is None or elapsed < unlock_after:
            failure = PermissionError("Chrome still owns the profile")
            failure.winerror = 32
            raise failure

    monkeypatch.setattr(selenium, "monotonic", lambda: elapsed)
    monkeypatch.setattr(selenium, "sleep", sleep)
    browser = selenium.SeleniumBrowser.__new__(selenium.SeleniumBrowser)
    browser.timeout = 30
    browser.profile = SimpleNamespace(cleanup=cleanup)

    if unlock_after is None:
        with pytest.raises(PermissionError, match="Chrome still owns the profile"):
            browser._remove_profile()
        assert elapsed == browser.timeout
    else:
        browser._remove_profile()
        assert elapsed == unlock_after


def test_selenium_profile_cleanup_does_not_retry_permanent_permissions(monkeypatch):
    def cleanup():
        raise PermissionError("Profile is not writable")

    def unexpected_retry(_seconds):
        pytest.fail("A permanent permission error must be reported immediately")

    monkeypatch.setattr(selenium, "sleep", unexpected_retry)
    browser = selenium.SeleniumBrowser.__new__(selenium.SeleniumBrowser)
    browser.timeout = 20
    browser.profile = SimpleNamespace(cleanup=cleanup)

    with pytest.raises(PermissionError, match="Profile is not writable"):
        browser._remove_profile()


def test_passive_traffic_filters_origins_and_redacts_every_retained_payload():
    traffic = Traffic()
    traffic.capture("https://api.example.test")

    def network(event, request):
        assert event == "Network.getResponseBody" and request == {"requestId": "owned"}
        return {"body": '{"token":"private","total":12.5}', "base64Encoded": False}

    for identifier, origin in [
        ("foreign", "https://other.example.test"),
        ("owned", "https://api.example.test"),
    ]:
        traffic.observe(
            "requestWillBeSent",
            {
                "requestId": identifier,
                "request": {
                    "method": "POST",
                    "url": origin + "/orders?email=private",
                    "postData": '{"password":"private"}',
                },
            },
            network,
        )
        traffic.observe(
            "responseReceived",
            {"requestId": identifier, "response": {"status": 201, "mimeType": "application/json"}},
            network,
        )
        traffic.observe("loadingFinished", {"requestId": identifier}, network)
    (result,) = traffic.since(0)
    assert result.path == "/orders" and result.status == 201 and not traffic.since(result.sequence)
    assert "private" not in result.url + result.request_json + result.response_json
    assert json.loads(result.response_json) == {"token": "[redacted]", "total": 12.5}
    assert safe_json("invalid-json containing private data") == ""


def test_postcode_lookup_remains_pending_until_the_last_response_finishes():
    traffic = Traffic()
    traffic.capture("https://api.example.test")
    path = "/postcode-lookup"

    def cdp(_method, _params):
        return {}

    request = {"method": "GET", "url": "https://api.example.test" + path}
    for identifier in ("postcode", "house-number"):
        traffic.observe("requestWillBeSent", {"requestId": identifier, "request": request}, cdp)
        traffic.observe("responseReceived", {"requestId": identifier, "response": {"status": 200}}, cdp)

    traffic.observe("loadingFinished", {"requestId": "postcode"}, cdp)
    assert traffic.has_pending(0, "GET", path)
    assert not traffic.has_pending(0, "POST", path)
    assert not traffic.has_pending(traffic.sequence, "GET", path)

    traffic.observe("loadingFinished", {"requestId": "house-number"}, cdp)
    assert not traffic.has_pending(0, "GET", path)
    assert len(traffic.since(0)) == 2


def test_http_rejects_negative_budget_before_network_allocation():
    with pytest.raises(ValueError, match="HTTP timeout"):
        asyncio.run(exchange("GET", "http://127.0.0.1:1/", -1))


@pytest.mark.parametrize(
    "confirmation", ["INV-", "INVOICE-12", "INV-1 and INV-2", "INV-ABC/DEF", "prefix-INV-12"]
)
def test_invoice_rejects_incomplete_ambiguous_or_embedded_codes(confirmation):
    assert not shop_contracts.invoice(confirmation)


def test_order_contract_keeps_an_independent_total_and_correlates_invoice():
    order = shop_contracts.OrderExpectation.from_price("12.50", 2)
    assert order.total == 2500 and shop_contracts.money("Line total", 2500, "$25.00").passed
    event = Exchange(
        1,
        "POST",
        "https://shop.example.test/invoices",
        201,
        '{"cart_id":"c1"}',
        '{"id":"1","invoice_number":"INV-A-2","total":25}',
        "application/json",
        1,
    )
    assert all(
        row.passed for row in shop_contracts.order(event, "Thanks! INV-A-2.", order, "c1").comparisons
    )
    assert not all(
        row.passed for row in shop_contracts.order(event, "Thanks! INV-A-3.", order, "c1").comparisons
    )


def test_shop_acceptance_matches_the_java_fixture():
    fixture = json.loads((project_root() / "tests/shop_acceptance.json").read_text(encoding="utf-8"))
    assert fixture["schemaVersion"] == 1
    for cart in fixture["cart"]:
        line = '{"product_id":' + json.dumps(cart["product"]) + ',"quantity":' + cart["quantity"] + "}"
        exchange = Exchange(
            1,
            "POST",
            "https://shop.example.test/carts/cart-a",
            200,
            safe_json(line),
            safe_json('{"cart_items":[' + line + "]}"),
            "application/json",
            1,
        )
        added = shop_contracts.cart_addition(exchange, "product-a", 1)
        saved = shop_contracts.cart_state(exchange, "product-a", 1)
        assert all(row.passed for row in added.comparisons) is cart["accepted"], line
        assert all(row.passed for row in saved.comparisons) is cart["accepted"], line
    for order in fixture["orders"]:
        exchange = Exchange(
            1,
            "POST",
            "https://shop.example.test/invoices",
            201,
            safe_json(json.dumps({"cart_id": order["cart"]})),
            safe_json(
                json.dumps({"id": order["orderId"], "invoice_number": order["invoice"], "total": 10})
            ),
            "application/json",
            1,
        )
        expected = shop_contracts.OrderExpectation.from_price("10.00", 1)
        result = shop_contracts.order(exchange, "Thanks for your order! INV-123", expected, "cart-a")
        assert all(row.passed for row in result.comparisons) is order["accepted"], order


def test_catalog_requires_the_selected_product_route_and_purchase_action():
    root = project_root()
    fixture = json.loads((root / "tests/shop_acceptance.json").read_text(encoding="utf-8"))
    base = "https://shop.example.test"
    selected = f"{base}/product/product-a"
    action_check = "Product detail offers its purchase action"
    route_check = "Selected product route"
    cases = [(case, selected, action_check) for case in fixture["catalog"]]
    cases.append(
        (
            {"action": "Add to cart", "visible": True, "accepted": False},
            f"{base}/product/product-b",
            route_check,
        )
    )
    for case, current_url, rejected_check in cases:
        observations = {
            CONTROLS["CARDS"]: Observation(visible=True, href=selected),
            CONTROLS["CARD_NAMES"]: Observation(visible=True, text="Pliers"),
            CONTROLS["PRODUCT_NAME"]: Observation(visible=True, text="Pliers"),
            CONTROLS["ADD_TO_CART"]: Observation(visible=case["visible"], text=case["action"]),
        }
        recorded = []
        browser = SimpleNamespace(
            navigate=lambda _: None,
            click=lambda _: None,
            observe=observations.__getitem__,
            current_url=lambda: current_url,
            screenshot=lambda: b"checkpoint",
        )
        ui = Ui(browser, recorded.append, 1)
        journey = Journey(SCENARIOS[0], base, ShopSettings.load(root))
        journey.prepare(ui)
        if case["accepted"]:
            journey.run(ui)
            assert [event.title for event in recorded if event.comparisons] == [
                "Catalog product has a name",
                "Product detail preserves catalog route",
                "Selected product name is preserved",
                "Product detail offers its purchase action",
            ]
        else:
            with pytest.raises(AssertionError, match=rejected_check):
                journey.run(ui)
        failures = [row.name for row in recorded[-1].comparisons if not row.passed]
        assert failures == ([] if case["accepted"] else [rejected_check])


@pytest.mark.parametrize(
    "method,accepted", [("GET", True), ("QUERY", True), ("OPTIONS", False), ("POST", False)]
)
def test_catalog_search_admits_original_requests_and_excludes_preflight(method, accepted):
    candidate = Exchange(
        1, method, "https://shop.example.test/products/search", 200, "", "", "application/json", 1
    )
    assert shop_contracts.is_catalog_search(candidate) is accepted


def test_product_detail_requires_the_selected_get_and_excludes_preflight():
    url = "https://shop.example.test/products/selected"
    preflight = Exchange(1, "OPTIONS", url, 204, "", "", "", 1)
    detail = Exchange(2, "GET", url, 200, "", "{}", "application/json", 1)
    assert not shop_contracts.is_product_detail(preflight, "selected")
    assert shop_contracts.is_product_detail(detail, "selected")
    assert not shop_contracts.is_product_detail(detail, "different")


def test_actions_keep_values_private_and_failed_comparison_remains_auditable():
    observed = []
    browser = SimpleNamespace(fill=lambda *_: None, screenshot=lambda: b"checkpoint")
    ui = Ui(browser, observed.append, 1)
    ui.fill("Enter credentials", "#password", "private")
    with pytest.raises(AssertionError, match="Expected amount"):
        ui.validate("Compare totals", [compare("Expected amount", 30, 25)])
    assert "private" not in repr(observed)
    assert observed[1].image == b"checkpoint" and observed[1].comparisons[0].actual == "25"


def test_playwright_reads_count_and_layout_in_one_observation():
    calls = []

    def evaluate_all(script):
        calls.append(script)
        return {"count": 2, "visible": True, "display": "block"}

    browser = object.__new__(PlaywrightBrowser)
    browser.page = SimpleNamespace(locator=lambda selector: SimpleNamespace(evaluate_all=evaluate_all))
    snapshot = browser.observe("select")
    assert snapshot.count == 2 and snapshot.visible and snapshot.display == "block"
    assert len(calls) == 1 and "elements.length" in calls[0]


def test_playwright_can_sample_the_url_during_document_replacement():
    browser = object.__new__(PlaywrightBrowser)

    def transitioning(_expression):
        raise PlaywrightError("Execution context was destroyed, most likely because of a navigation")

    browser.page = SimpleNamespace(evaluate=transitioning, url="https://shop.example.test/auth/login")
    assert browser.current_url() == "https://shop.example.test/auth/login"


def test_identity_and_native_outcome_contract():
    assert len({case.identity.test_class for case in SCENARIOS}) == 6
    assert {case.policy for case in SCENARIOS} == {
        "catalog",
        "guest-api",
        "guest-ui",
        "guest-flow",
        "new-account",
        "existing-account",
    }
    assert native_outcome({"setup": "passed", "call": "passed", "teardown": "failed"}) == "FAIL"
    assert native_outcome({"setup": "skipped"}) == "SKIP"
    with pytest.raises(ValueError, match="complete native"):
        native_outcome({"call": "passed"})


def test_library_files_match_the_pinned_producer_publications():
    verify_publications(project_root())


def test_native_reconciliation_rejects_a_modified_original_report(tmp_path):
    html = tmp_path / "extent-report.html"
    html.write_text("original", encoding="utf-8")
    identity = "playwright-aa1be668-184a-4a56-bc83-b5db69c2a61e"
    case = {"testClass": "SameIdentity", "method": "sameMethod", "outcome": "PASS"}
    audit = tmp_path / "audit.json"
    audit.write_text(
        json.dumps(
            {
                "schemaVersion": 2,
                "engine": "playwright",
                "runId": identity,
                "htmlSha256": sha256(html),
                "cases": [case],
            }
        ),
        encoding="utf-8",
    )
    native = {
        "schemaVersion": 1,
        "runner": "pytest",
        "engine": "playwright",
        "runId": identity,
        "htmlSha256": sha256(html),
        "auditSha256": sha256(audit),
        "exitCode": 0,
        "cases": [
            case
            | {
                "nodeid": "test_component",
                "phases": {key: "passed" for key in ("setup", "call", "teardown")},
            }
        ],
    }
    assert match_run(tmp_path, native)["runId"] == identity
    with_source = native | {
        "schemaVersion": 2,
        "inputPolicy": "selected-owner-inputs-v2",
        "selection": "browser",
        "sourceCommit": "a" * 40,
        "sourceInputs": {"src/atf_py/ui.py": "b" * 64},
        "runtimeInputs": {"target/Bridge.class": "c" * 64},
    }
    assert match_run(tmp_path, with_source)["runId"] == identity
    with pytest.raises(ValueError, match="REPORT-SOURCE"):
        match_run(tmp_path, with_source | {"runtimeInputs": {}})
    html.write_text("replacement", encoding="utf-8")
    with pytest.raises(ValueError, match="restore the original HTML"):
        match_run(tmp_path, native)


def test_rag_cites_only_committed_blobs(tmp_path):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q")
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "design.md").write_text("checkout committed design\n", encoding="utf-8")
    git("add", ".")
    git("-c", "user.name=ATF", "-c", "user.email=atf@example.test", "commit", "-qm", "Baseline")
    (docs / "design.md").write_text("checkout changed\n", encoding="utf-8")
    (docs / "untracked.md").write_text("checkout checkout checkout\n", encoding="utf-8")
    assert [entry.text for entry in rag.retrieve(tmp_path, "checkout")] == ["checkout committed design"]
    receipt = tmp_path / "native.json"
    receipt.write_text('{"runner":"pytest","exitCode":0}', encoding="utf-8")
    with pytest.raises(ValueError, match=r"restore the original audit\.json"):
        rag.capture(tmp_path, "checkout", [receipt])


def test_rag_refuses_a_receipt_outside_the_project(tmp_path):
    root = project_root()
    directory = tmp_path / "outside"
    directory.mkdir()
    with pytest.raises(ValueError, match="inside the project"):
        rag.capture(root, "checkout", [directory / "native.json"])


def test_documentation_requires_the_canonical_strategy(tmp_path, monkeypatch):
    strategy = tmp_path / "docs" / "testing" / "ATF_TestingStrategy.md"
    with pytest.raises(ValueError, match="DOC-TESTING-STRATEGY"):
        inspect_documents(tmp_path)

    strategy.parent.mkdir(parents=True)
    strategy.write_text("# Testing strategy\n", encoding="utf-8")
    monkeypatch.setattr("atf_py.governance._java", lambda *args, **kwargs: kwargs["payload"])
    assert "docs/testing/ATF_TestingStrategy.md" in inspect_documents(tmp_path)["documents"]
