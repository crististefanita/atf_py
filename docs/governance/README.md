# Governance

| Control | Rule | Repair |
|---|---|---|
| Documentation | Local links, compact tables and legends | Collapse commands and support diagrams with references. |
| Editions | Matching documents, structure and links | Translate explanations and retain executable content. |
| Python quality | Ruff and native tests | Address the cause, then rerun the relevant selection. |
| Publication | Fingerprinted binaries and artifacts | Reconcile against original publication bytes. |

Write code, comments, test messages and technical names in English. Translate maintained documents into Romanian, including legends, explanations and repair guidance.

A test case has one intent and independent expectations. A negative verdict keeps the values that explain the problem.

<details>
<summary><strong>Verification commands</strong></summary>

```powershell
uv run --locked ruff check --config config/ruff.toml
uv run --locked ruff format --check --config config/ruff.toml
uv run --locked python -m atf_py.governance docs
uv run --locked python -m atf_py.governance docs --english path/to/english
```

</details>

[Shared libraries](../../lib/README.md) · [Feedback](../feedback/README.md)
