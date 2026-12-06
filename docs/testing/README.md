# Testing strategy

| Selection | What it checks | Dependencies |
|---|---|---|
| Default | Configuration, API, Shop contracts, RAG and evidence | Python and Git |
| Browser component | Actions, traffic and capture in a real browser | Browser SDK and Java 21 |
| Shop | Catalog and five purchases on the demo target | Browser, Java 21 and synthetic account |
| Documentation | Links, diagrams, legends and editions | Governance Kit g17 |

The default run does not open a browser. Shop qualification requires all six cases together in one run per engine.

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
