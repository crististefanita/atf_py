# Review with Git citations

A review answers a question using committed sources and one verified pytest and Extent run. pytest supplies the native verdict.

## Where a review gets its evidence

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Sources of the RAG review
    accDescr: Git supplies citations. The original pytest and Extent report set supplies evidence and the native verdict.
    Git["Git commit"] -->|ranks matching lines| Citations["Citations"]
    Files["Original report set"] -->|reconciles the run| Audit["Native audit"]
    Citations -->|supplies sources| Review["Review JSON"]
    Audit -->|supplies verdict| Review
```

<details>
<summary><strong>Legend — sources and evidence</strong></summary>

- Citations contain a Git commit, path, line and excerpt.
- The required siblings are `native.json`, `audit.json` and `extent-report.html`.
- The review binds file hashes, engine and run ID to the native pytest verdict.

</details>


<details>
<summary><strong>References — implementation and published evidence</strong></summary>

[RAG pipeline](../src/atf_py/rag.py) · [Native verifier](../src/atf_py/governance.py) · [Report catalog](../artifacts/reports/README.md)

</details>

| Stage | Contract |
|---|---|
| Retrieve | Rank matching lines from admitted Git blobs at HEAD. Search `src`, `tests`, `docs`, `config`, `README.md` and `pyproject.toml`. |
| Admit | Snapshot the three siblings inside the project. Verify published dependencies, case identities, phases and hashes. The Java bridge inspects the original HTML. |
| Capture | Record the review commit, citations, digests and native verdict. Refuse changes to Git HEAD or evidence during capture. |
| Replay | Recheck the digests, recapture the review, and require the complete result to match. `RAG-REPLAY` calls for restoring the captured inputs. |

The review commit identifies the cited source. The catalog identifies the producer commit of a retained run. To qualify against the current checkout, use the reporting verifier's current-source mode.

## LangGraph integration pattern

ATF-PY ships a native capture and replay CLI. The following contract describes how an optional external LangGraph workflow can orchestrate that CLI.

| Graph step | Contract |
|---|---|
| Capture | Run the native CLI with a query and the original pytest receipt. Store its review JSON with the reviewed Git commit. |
| Checkpoint | Retain the original review JSON and its report set for the same project checkout. |
| Resume | Run native replay before using a citation or verdict. Route a replay error to human review. |
| Present | Use the verified citations and native verdict for the explanation. Identify historical evidence using its producer commit. |

<details>
<summary><strong>Capture and replay with the reporting bridge built</strong></summary>

```powershell
New-Item -ItemType Directory -Force target | Out-Null
uv run --locked python -m atf_py.rag --capture "invoice comparison" artifacts/reports/shop/playwright/native.json | Set-Content -Encoding ascii target/rag-review.json
uv run --locked python -m atf_py.rag --replay target/rag-review.json
```

</details>

[Verification scope](Reporting.md) · [RAG component proof](../tests/governance/rag_extent_proof.py)
