# ATF testing strategy

[Choose the test level](#choose-test-level) · [Module matrix](#module-test-matrix) · [Native selections](#native-selections) · [UI proof](#ui-operation-proof)

## Scope

ATF Python verifies one Practice Shop contract through Playwright and Selenium. pytest observes the native result. The Java reporting bridge writes the original Extent evidence.

<a id="choose-test-level"></a>

## Select the lowest useful level

| Level | What it verifies |
| --- | --- |
| Unit | Configuration, request budgets and independent Shop comparisons on fixed inputs. |
| Component | Browser actions, traffic and captures on a local fixture, through the real provider. |
| Integration | Reporting transport and reconciliation of the original Extent with native pytest evidence. |
| E2E | Catalog and five purchase cases in one qualification run per engine on the configured Shop. |

Use the [verification map and selectors](README.md). The default selection runs without a browser. Browser component and public Shop qualifications are explicit.

## Interpret and retain evidence

Match the native result, original Extent HTML and Java audit from the same run. Retain the producer commit and browser profile.

RAG may replay retained evidence and reject changes to it. The original qualification still owns the verdict.

[Reporting contract](../Reporting.md) · [Retained reports](../../artifacts/reports/README.md)

<a id="module-test-matrix"></a>

## Module matrix

| Boundary | Default checks | Opt-in checks |
| --- | --- | --- |
| [Core and API](../../tests/test_contracts.py) | Unit · configuration, request limits and redaction | — |
| [Playwright and Selenium](../../tests/browser/test_provider.py) | — | Component · browser actions, passive HTTP and capture |
| [Shop contract](../../tests/test_contracts.py) and [Shop cases](../../tests/shop/test_shop.py) | Unit · independent totals and invoice correlation | E2E · catalog and five purchases |
| [Extent transport](../../tests/test_extent_transport.py) and [Shop parity](../../tests/governance/test_shop_report_parity.py) | Integration · transport cleanup and offline parity | Retained evidence · native receipts and Java audit |
| [RAG capture and replay](../../tests/governance/rag_extent_proof.py) | Source guards | Evidence replay against both retained browser runs |
| [LangGraph pilot](../../tests/governance/rag_pilot_proof.py) | — | Component · cross-process resume and changed-input rejection |
| [Documentation](../governance/README.md) | — | Governance · links, diagrams, legends and editions |

The [verification inventory](README.md) lists the exact cases, dependencies and retained evidence for these checks.

<a id="native-selections"></a>

## Native selections

| Change | Selection | Evidence |
| --- | --- | --- |
| Configuration, API or business rule | `uv run --locked pytest` | Native pytest result |
| Browser actions or passive traffic | pytest with `--browser --engine playwright` or `selenium` | Local fixture, traffic and capture |
| Shop acceptance | pytest with `--shop --engine playwright` or `selenium` | Six case identities in one run per engine |
| Replay of retained reports | `tests/governance/rag_extent_proof.py` | Native receipts, original Extent and Java audit |
| Documentation | `uv run --locked python -m atf_py.governance docs` | Documentation profile results |

Use the [browser selection recipe](README.md) to prepare the browser and account. Use the [reporting contract](../Reporting.md) to reconcile native pytest and Java evidence from the same run.

<a id="ui-operation-proof"></a>

## UI proof

Declare the independent expected product, total or invoice identity. In a UI and API case, correlate the original browser exchange with the UI observation.

Open the [retained reports](../../artifacts/reports/README.md) for observed runs. Use RAG replay to verify those receipts against their original evidence.

- **Catalog.** Record the selected name, detail route, matching name and purchase action in four ordered checkpoints. [Catalog](../../src/atf_py/shop/catalog.py) · [Wrong-product refusal](../../tests/test_contracts.py)
- **Rendering.** A visible match must have positive area. Payment and confirmation take text and dimensions from the same observation. Parity checks the rule and preserves the original measurements. [Evidence](../../src/atf_py/shop/evidence.py) · [Parity](../../src/atf_py/governance/shop_parity.py) · [Zero-area refusal](../../tests/governance/test_shop_report_parity.py)
- **Checkout.** The consolidated flow publishes one checkpoint. A duplicate order leaves failure evidence. [Checkout](../../src/atf_py/shop/checkout.py)

[Shop contracts](../../tests/shop/test_shop.py).
