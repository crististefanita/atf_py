# Review with Git citations

A review searches admitted sources at the commit and attaches the path, line and short text. The verdict comes from the pytest receipt exit code.

| Stage | Contract |
|---|---|
| Admission | Tracked files at the commit, under admitted roots. |
| Capture | Commit, excerpts and native receipt digest. |
| Replay | Rejects changed source, citation or evidence. |

<details>
<summary><strong>Capture and replay</strong></summary>

```powershell
uv run --locked python -m atf_py.rag --capture "invoice comparison" path/to/native.json
uv run --locked python -m atf_py.rag --replay path/to/review.json
```

</details>

[Review engine](../src/atf_py/rag.py) · [Component checks](../tests/test_contracts.py)
