# Review with Git citations

A review connects cited Git sources to one original pytest and Extent run. pytest supplies the verdict. The reporting verifier checks that the original evidence belongs to that run.

| Stage | Contract |
|---|---|
| Source | Search tracked Git blobs at the review commit. Retain the path, line and excerpt. |
| Evidence | Read sibling `native.json`, `audit.json` and `extent-report.html` from the same directory. |
| Admission | Reconcile the native phases, case identities, engine, run ID and file hashes. Inspect Extent through the Java verifier. |
| Replay | Recheck the three file digests, the report and the cited Git source. Stop when an input changes. |

The review records the engine, run ID and each evidence digest. Its Git commit identifies the reviewed source. The catalog identifies the commit that produced each historical run.

Capture receipt-only reviews again from the complete report directory. Use the reporting guide to qualify evidence against the current source.

<details>
<summary><strong>Capture and replay with the reporting bridge built</strong></summary>

```powershell
New-Item -ItemType Directory -Force target | Out-Null
uv run --locked python -m atf_py.rag --capture "invoice comparison" artifacts/reports/shop/playwright/native.json | Set-Content -Encoding ascii target/rag-review.json
uv run --locked python -m atf_py.rag --replay target/rag-review.json
```

</details>

[Report catalog](../artifacts/reports/README.md) · [Verification scope](Reporting.md) · [RAG component proof](../tests/governance/rag_extent_proof.py)
