# Feedback and decisions

## Open Shop feedback

| ID | Priority | Owner | Observation and closure criterion |
| --- | --- | --- | --- |
| <a id="shop-terminal-rendering"></a>PY-016 | P2 | [Shop](../testing/README.md) | Payment and confirmation retain their text verdict. The port’s evidence omits the two rendered comparisons that Java measures using element count and area. The component check retains both comparisons in the existing checkpoints and rejects a zero-area observation. The consolidated UI flow keeps them in its one checkpoint. [Implementation](../../src/atf_py/shop/checkout.py#L158) · [Java reference](https://github.com/crististefanita/atf_j8/blob/main/atf-shop/src/main/java/com/atf/shop/flow/CheckoutStage.java#L119) |
| <a id="shop-order-id-type"></a>PY-017 | P2 | [Shop contracts](../testing/README.md) | Order ID type. The numeric branch admits Python booleans. Adopt the shared J8 criterion in the pytest contract selection. The same order passes with a valid text ID and fails the ID comparison for a boolean. [Rule](../../src/atf_py/shop/contracts.py#L190) · [Java rule](https://github.com/crististefanita/atf_j8/blob/main/atf-shop-contracts/src/main/java/com/atf/shop/contracts/ShopApiRules.java#L89) · [Shared fixture](https://github.com/crististefanita/atf_j8/blob/main/atf-governance/contracts/shop/shop-acceptance.json) |

## Delivered

| ID | Change | Evidence |
|---|---|---|
| PY-014 | Pin the Java verifier by resolved path and SHA-256. Refuse a changed launcher before running native verification. | [RAG pilot](../RAG.md) · [Component proof](../../tests/governance/rag_pilot_proof.py) |
| PY-013 | Add the optional LangGraph pilot with a durable checkpoint and native evidence review. | [RAG pilot](../RAG.md) · [Component proof](../../tests/governance/rag_pilot_proof.py) |
| PY-012 | Align live documentation with the UI, Extent and RAG contracts. Record the optional LangGraph integration boundary. | [UI catalog](../architecture/UI.md) · [RAG review](../RAG.md) |
| PY-011 | Bound Extent cleanup and check Shop parity using the retained reports from both engines. | [Reporting](../Reporting.md) · [Testing strategy](../testing/README.md) |
| PY-010 | Integrate the qualified Governance Kit g19 and verify it against the retained RAG and Extent evidence. | [J0 publication](https://github.com/crististefanita/atf_j0/commit/98b18ad0baa03785e233be0db5d03f09b71d9ddd) · [Library pins](../../lib/publications.json) |
| PY-009 | Bind RAG to verified pytest and Extent evidence and map contracts to existing tests. | [RAG](../RAG.md) · [Testing strategy](../testing/README.md) |
| PY-008 | Verify on Windows and Linux and identify the producer of each cataloged report. | [Strategy](../testing/README.md) · [Catalog](../../artifacts/reports/README.md) |
| PY-007 | Adopt Governance Kit g18 through the local bridge and verify the exit status and process streams with pytest. | [Verified test changes](../governance/ATF_Test_Changes_Baseline.md) |
| PY-001 | The shared gate accepts original pytest XML for the exact protected Git change and rejects the same selection without its control. | [Verified test changes](../governance/ATF_Test_Changes_Baseline.md) |
| PY-BASE | One neutral contract for two engines, six Shop identities and a shared Extent bridge. | [Testing strategy](../testing/README.md) |
| PY-RAG | Git citations and replay rejection for changed evidence. | [RAG contract](../RAG.md) |
| PY-003 | Read Playwright layout and count from one DOM query and wait for catalog filters. | [Observation regression](../../tests/test_contracts.py) |
| PY-004 | Admit the demo's `QUERY` search and separate product detail `GET` from CORS preflight. | [Browser API regressions](../../tests/test_contracts.py) |
| PY-005 | Reconcile identical PNGs at their first authored checkpoint, where Extent embeds them. | [Artifact reconciliation](../Reporting.md) |
| PY-006 | Preserve URL observations during Playwright registration redirects. | [Navigation regression](../../tests/test_contracts.py) |
| PY-002 | Qualify both native browser components and all six Shop scenarios on each engine after Windows startup and reporting repairs. | [Original Extent reports and pytest receipts](../../artifacts/reports/README.md) |

<details>
<summary><strong>Shop contract parity approval</strong></summary>

```yaml
testChanges:
  - id: PY-SHOP-PARITY-EN
    status: ACTIVE
    base: 705b6d0c9322634f382ee1c7cca346a6ec6d5622
    expires: 2027-01-08
    reason: Apply the approved Shop contract repair and run the existing native gate for its exact protected paths.
    proof: 'uv run --locked python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/shop_acceptance.json
```

</details>
