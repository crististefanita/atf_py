# Reporting and audit

| File | Owner | What it retains |
|---|---|---|
| `extent-report.html` | Extent j31 publisher | Steps, comparisons, screenshots and result. |
| `audit.json` | Java bridge | Case inventory and HTML digest. |
| `native.json` | pytest | Identities, phases and native exit code. |

A new run reserves a `<engine>-<UUID>` directory. The catalog can retain a validated copy under the stable engine name.

Java inspects the original HTML after closure. Python reconciles the verdict with pytest phases, identities, and file digests.

When two captures contain identical bytes, Extent embeds the first at its authored checkpoint. The audit still records each capture and the inspector checks the authored order of the embedded images.

Use the source check when qualifying a publication for the current checkout. The native receipt fingerprints the runner, test inputs, configuration and bridge sources.

<details>
<summary><strong>Verify a publication</strong></summary>

```powershell
uv run --locked python -m atf_py.governance reports path/to/run
uv run --locked python -m atf_py.governance reports --current-source path/to/run
```

</details>

[Report catalog](../artifacts/reports/README.md) · [Publication pins](../lib/publications.json)
