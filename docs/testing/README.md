<a id="strategia-de-testare"></a>

# Inventarul verificărilor

[Strategia de testare](ATF_TestingStrategy.md) stabilește nivelurile și dovezile. Această pagină le leagă de selecțiile existente.

[Alegerea nivelului](ATF_TestingStrategy.md#choose-test-level) · [Selecții native](ATF_TestingStrategy.md#native-selections)

| Selecție | Ce verifică | Dependențe |
|---|---|---|
| Implicită | Configurație, contracte API și Shop, surse RAG, transportul rapoartelor și paritate offline | Python și Git |
| Pilot LangGraph | Checkpoint între procese, reluare nativă și respingerea intrărilor schimbate | Extra opțional `pilot` și puntea de raportare |
| Dovezi păstrate | Audit Extent, recipise pytest, captură și reluare RAG | Java 21 și punțile construite |
| Componentă browser | Acțiuni, trafic și captură în browser real | SDK browser și Java 21 |
| Shop | Catalog și cinci achiziții pe ținta demo | Browser, Java 21 și cont sintetic |
| Documentație | Linkuri, scheme, legende și ediții | Governance Kit g19 |

Rularea implicită nu deschide un browser. Calificarea Shop cere toate cele șase cazuri în aceeași rulare pe fiecare motor.

## Verificare automată

GitHub Actions rulează pe Windows și Linux la push și la cererile de integrare pentru ambele ediții. Verifică instalarea din lockfile, Ruff și selecția pytest implicită.

Același job construiește punțile Java, verifică documentația, auditează rapoartele păstrate și rulează proba RAG pe ele. Componentele în browser și scenariile Shop se selectează explicit.

[Workflow de verificare](../../.github/workflows/verify.yml) · [Perimetrul auditului](../Reporting.md)

## Contract, test și dovadă

Alege cel mai mic test care observă comportamentul. Pentru o execuție reală în browser, deschide catalogul. Rapoartele păstrate descriu commiturile producătoare indicate acolo.

| Contract | Test existent | Dovadă |
|---|---|---|
| Configurație și termene HTTP | [Verificări de configurație și HTTP](../../tests/test_contracts.py) | pytest respinge valorile invalide înainte de alocare și rezolvă căile dintr-un alt checkout. |
| Trafic API pasiv | [Origine, redactare și identitatea cererii](../../tests/test_contracts.py) | pytest verifică redactarea și distinge cererea selectată de preflight. |
| Acțiuni și observații în browser | [`test_real_provider_contract`](../../tests/browser/test_provider.py) | [Componentă Playwright](../../artifacts/reports/component/playwright/extent-report.html) · [Componentă Selenium](../../artifacts/reports/component/selenium/extent-report.html) |
| Identitatea produsului și plasarea comenzii | [Cele șase selecții Shop](../../tests/shop/test_shop.py) | [Catalog și achiziții Shop](../../artifacts/reports/README.md). Fiecare motor păstrează identitățile native și comparațiile Extent. |
| Totalul coșului și corelarea facturii | [Verificări de comandă și factură](../../tests/test_contracts.py) | pytest verifică totalul independent și respinge identificatorii ambigui. Achizițiile UI+API păstrează dovezile corelate. |
| Identitatea și integritatea raportului | [Reconciliere nativă](../../tests/test_contracts.py) | pytest respinge HTML-ul modificat. Fiecare set publicat păstrează recipisa, auditul și Extent. |
| Transport și paritate Shop | [Teste de închidere](../../tests/test_extent_transport.py) · [Test de paritate](../../tests/governance/test_shop_report_parity.py) | pytest verifică închiderea și compară offline seturile Shop păstrate. |
| Captură și reluare RAG | [Verificări pe dovezi native](../../tests/governance/rag_extent_proof.py) | pytest verifică ambele motoare și respinge dovezile schimbate sau HTML-ul invalid. |
| Checkpoint și reluare în pilot | [Proba de componentă LangGraph](../../tests/governance/rag_pilot_proof.py) | Procesele noi verifică ambele rulări Shop păstrate. Pilotul refuză schimbarea căii sau a octeților lansatorului Java și păstrează checkpointul. |

<details>
<summary><strong>Selectori pytest pentru verificări punctuale</strong></summary>

```powershell
uv run --locked pytest tests/test_contracts.py -k 'configuration or http_rejects_negative_budget'
uv run --locked pytest tests/test_contracts.py -k 'traffic_filters_origins or search_admits_original or product_detail_requires'
uv run --locked pytest tests/test_contracts.py -k 'order_contract or invoice_rejects'
uv run --locked pytest tests/test_contracts.py::test_native_reconciliation_rejects_a_modified_original_report
uv run --locked pytest tests/browser/test_provider.py::test_real_provider_contract --browser --engine playwright
uv run --locked pytest 'tests/shop/test_shop.py::test_shop_scenario[CatalogUiIT]' --shop --engine selenium
uv run --locked pytest tests/governance/rag_extent_proof.py
```

</details>

## Selecții cu browser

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
