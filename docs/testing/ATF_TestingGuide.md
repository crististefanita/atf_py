# Testing guide

## Pick the proof

Start with the [test strategy](ATF_TestingStrategy.md). The matrix maps each boundary to the level that can observe a regression.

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

## Run the selection

| Change | Selection | Evidence |
| --- | --- | --- |
| Configuration, API or business rule | `uv run --locked pytest` | Native pytest result |
| Browser actions or passive traffic | pytest with `--browser --engine playwright` or `selenium` | Local fixture, traffic and capture |
| Shop acceptance | pytest with `--shop --engine playwright` or `selenium` | Six case identities in one run per engine |
| Replay of retained reports | `tests/governance/rag_extent_proof.py` | Native receipts, original Extent and Java audit |
| Documentation | `uv run --locked python -m atf_py.governance docs` | Documentation profile results |

Use the [browser selection recipe](README.md) to prepare the browser and account. Use the [reporting contract](../Reporting.md) to reconcile native pytest and Java evidence from the same run.

## Name the expectation

Declare the independent expected product, total or invoice identity. In a UI and API case, correlate the original browser exchange with the UI observation.

Open the [retained reports](../../artifacts/reports/README.md) for observed runs. Use RAG replay to verify those receipts against their original evidence.
