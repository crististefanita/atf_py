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

[RAG pipeline](../src/atf_py/rag/__init__.py) · [Native verifier](../src/atf_py/governance/__init__.py) · [Report catalog](../artifacts/reports/README.md)

</details>

| Stage | Contract |
|---|---|
| Retrieve | Rank matching lines from admitted Git blobs at HEAD. Search `src`, `tests`, `docs`, `config`, `README.md` and `pyproject.toml`. |
| Admit | Snapshot the three siblings inside the project. Verify published dependencies, case identities, phases and hashes. The Java bridge inspects the original HTML. |
| Capture | Record the review commit, citations, digests and native verdict. Refuse changes to Git HEAD or evidence during capture. |
| Replay | Recheck the digests, recapture the review, and require the complete result to match. `RAG-REPLAY` calls for restoring the captured inputs. |

The review commit identifies the cited source. The catalog identifies the producer commit of a retained run. To qualify against the current checkout, use the reporting verifier's current-source mode.

## LangGraph pilot

The optional pilot pauses after retrieving Git citations. A SQLite checkpoint lets a new process resume the review and verify the original pytest and Extent evidence.

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Checkpoint and native review
    accDescr: Citations are saved before verification. Resuming checks the pinned inputs and routes the native outcome to review or refusal.
    Cite["Citations"] -->|persist| Checkpoint["SQLite"]
    Checkpoint -->|resume| Verify["Native check"]
    Verify -->|pass| Review["Human review"]
    Verify -->|fail| Refusal["Refusal"]
```

<details>
<summary><strong>Legend — checkpoint and verdict</strong></summary>

- The checkpoint binds the commit, query, report paths, three hashes and verifier fingerprint.
- The pilot also pins the resolved Java launcher path and its SHA-256.
- The verifier uses the native pytest phases and exit code and inspects the original Extent HTML.
- `HUMAN_REVIEW` asks for an operator decision. Its scope is `CAPTURED_EVIDENCE_ONLY`.

</details>


<details>
<summary><strong>References — graph and evidence</strong></summary>

[Pilot implementation](../src/atf_py/rag_pilot.py) · [Component proof](../tests/governance/rag_pilot_proof.py) · [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence)

</details>

| Step | Result |
|---|---|
| Pause | Use a new SQLite file outside the checkout. The graph saves citations and returns `PAUSED` with `verify` as its next step. |
| Resume | Supply the same query and receipt. The pilot checks the Java launcher selected by PATH and uses its pinned absolute path to inspect Extent. |
| Retry | Resume the same checkpoint again to recheck the inputs and replay native verification. |
| Refusal | A verified failing run returns `NATIVE_REFUSAL` with exit 1. Input drift or an invalid checkpoint exits 2 with a repair message. |

Use a checkpoint created by your own pilot run. On `PILOT-INPUT-CHANGED`, restore the pinned inputs or pause a new review. Keep the original three report files together.

Changing either the launcher path or its bytes produces `PILOT-INPUT-CHANGED`. For a version 1 checkpoint, pause again in a new file to record the launcher.

<details>
<summary><strong>Build the reporting bridge, then pause and resume</strong></summary>

```powershell
mvn -B -ntp -f bridges/reporting/pom.xml validate
mvn -B -ntp -f bridges/reporting/pom.xml package
uv sync --locked --extra pilot
$reviewDir = (Resolve-Path '<existing-external-directory>').Path
$checkpoint = Join-Path $reviewDir 'shop-review.sqlite'
$review = @('--checkpoint', $checkpoint, '--receipt', 'artifacts/reports/shop/playwright/native.json', '--query', 'invoice comparison')
uv run --locked --extra pilot python -m atf_py.rag_pilot pause @review
uv run --locked --extra pilot python -m atf_py.rag_pilot resume @review
uv run --locked --extra pilot pytest -q tests/governance/rag_pilot_proof.py
```

</details>

<details>
<summary><strong>Capture and replay with the reporting bridge built</strong></summary>

```powershell
New-Item -ItemType Directory -Force target | Out-Null
uv run --locked python -m atf_py.rag --capture "invoice comparison" artifacts/reports/shop/playwright/native.json | Set-Content -Encoding ascii target/rag-review.json
uv run --locked python -m atf_py.rag --replay target/rag-review.json
```

</details>

[Verification scope](Reporting.md) · [RAG component proof](../tests/governance/rag_extent_proof.py)
