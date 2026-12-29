<a id="testing-strategy"></a>

# Verification inventory

The [test strategy](ATF_TestingStrategy.md) owns test levels and evidence. This page maps them to the existing selections.

[Choose the test level](ATF_TestingStrategy.md#choose-test-level) · [Native selections](ATF_TestingStrategy.md#native-selections)

| Selection | What it checks | Dependencies |
|---|---|---|
| Default | Configuration, API and Shop contracts, RAG source guards, reporting transport and offline parity | Python and Git |
| LangGraph pilot | Cross-process checkpoint, native replay and rejection of changed inputs | Optional `pilot` extra and reporting bridge |
| Retained evidence | Original Extent audit, pytest receipts and RAG capture/replay | Java 21 and built bridges |
| Browser component | Actions, traffic and capture in a real browser | Browser SDK and Java 21 |
| Shop | Catalog and five purchases on the demo target | Browser, Java 21 and synthetic account |
| Documentation | Links, diagrams, legends and editions | Governance Kit g19 |

The default run does not open a browser. Shop qualification requires all six cases together in one run per engine.

## Automated verification

GitHub Actions runs on Windows and Linux for pushes and pull requests targeting both editions. It checks installation from the lockfile, Ruff and the default pytest selection.

The same job builds the Java bridges, checks documentation, audits retained reports and runs the RAG proof against them. Select browser components and Shop scenarios explicitly.

[Verification workflow](../../.github/workflows/verify.yml) · [Audit scope](../Reporting.md)

## Contract, test and evidence

Choose the smallest test that observes the behavior. Open the catalog for an original browser execution. The retained reports describe the producer commits listed there.

| Contract | Existing test | Evidence |
|---|---|---|
| Configuration and request budgets | [Configuration and HTTP controls](../../tests/test_contracts.py) | pytest refuses invalid input before allocation and resolves paths from an alternate checkout. |
| Passive API traffic | [Origin, redaction and request identity](../../tests/test_contracts.py) | pytest checks redaction and distinguishes the selected request from preflight. |
| Browser actions and observations | [`test_real_provider_contract`](../../tests/browser/test_provider.py) | [Playwright component](../../artifacts/reports/component/playwright/extent-report.html) · [Selenium component](../../artifacts/reports/component/selenium/extent-report.html) |
| Product identity and checkout | [Six Shop selections](../../tests/shop/test_shop.py) | [Shop catalog and purchases](../../artifacts/reports/README.md). Each engine retains the native identities and Extent comparisons. |
| Cart total and invoice correlation | [Order and invoice assertions](../../tests/test_contracts.py) | pytest checks independent totals and rejects ambiguous invoice identifiers. The UI+API purchases retain correlated evidence. |
| Report identity and integrity | [Native reconciliation](../../tests/test_contracts.py) | pytest rejects changed HTML. Each published set retains the native receipt, audit and Extent. |
| Transport and Shop parity | [Cleanup tests](../../tests/test_extent_transport.py) · [Parity test](../../tests/governance/test_shop_report_parity.py) | pytest checks shutdown and compares the retained Shop sets offline. |
| RAG capture and replay | [Native evidence checks](../../tests/governance/rag_extent_proof.py) | pytest verifies both engines and refuses altered evidence or invalid HTML. |
| Pilot checkpoint and resume | [LangGraph component proof](../../tests/governance/rag_pilot_proof.py) | New processes check both retained Shop runs. The pilot refuses a changed Java launcher path or bytes and preserves the checkpoint. |

<details>
<summary><strong>Targeted pytest selectors</strong></summary>

```powershell
uv run --locked pytest tests/test_contracts.py -k 'configuration or http_rejects_negative_budget'
uv run --locked pytest tests/test_contracts.py -k 'traffic_filters_origins or search_admits_original or product_detail_requires'
uv run --locked pytest tests/test_contracts.py -k 'order_contract or invoice_rejects'
uv run --locked pytest tests/test_contracts.py::test_native_reconciliation_rejects_a_modified_original_report
uv run --locked pytest tests/browser/test_provider.py::test_real_provider_contract --browser --engine playwright
uv run --locked pytest 'tests/shop/test_shop.py::test_shop_scenario[CatalogUiIT]' --shop --engine selenium
uv run --locked pytest tests/governance/rag_extent_proof.py
```

</details>

## Browser selections

<details>
<summary><strong>Explicit selection commands</strong></summary>

```powershell
uv run --locked playwright install --no-shell chromium
uv run --locked pytest --browser --engine playwright
uv run --locked pytest --browser --engine selenium
uv run --locked python -m atf_py.shop_settings
uv run --locked pytest --shop --engine playwright
uv run --locked pytest --shop --engine selenium
```

</details>

[Application contract](../PracticeShop.md) · [Published evidence](../../artifacts/reports/README.md)
