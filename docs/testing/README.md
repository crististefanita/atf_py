# Strategia de testare

| Selecție | Ce verifică | Dependențe |
|---|---|---|
| Implicită | Configurație, API, contracte Shop, RAG și dovezi | Python și Git |
| Componentă browser | Acțiuni, trafic și captură în browser real | SDK browser și Java 21 |
| Shop | Catalog și cinci achiziții pe ținta demo | Browser, Java 21 și cont sintetic |
| Documentație | Linkuri, scheme, legende și ediții | Governance Kit g17 |

Rularea implicită nu deschide un browser. Calificarea Shop cere toate cele șase cazuri în aceeași rulare pe fiecare motor.

<details>
<summary><strong>Comenzi pentru selecții explicite</strong></summary>

```powershell
uv run --locked playwright install --no-shell chromium
uv run --locked pytest --browser --engine playwright
uv run --locked pytest --browser --engine selenium
uv run --locked python -m atf_py.shop_settings
uv run --locked pytest --shop --engine playwright
uv run --locked pytest --shop --engine selenium
```

</details>

[Contractul aplicației](../PracticeShop.md) · [Dovezi publicate](../../artifacts/reports/README.md)
