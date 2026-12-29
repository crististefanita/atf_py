# ATF-PY

Același caz Shop rulează în Playwright sau Selenium. Configurația alege motorul înainte să pornească browserul.

Rularea nativă pytest înregistrează verdictul. Extent explică rezultatul prin acțiuni, comparații și capturi realizate la punctele de control.

## Pe scurt

| Perspectivă | Ce oferă ATF-PY | Dovadă |
|---|---|---|
| Aplicație | Catalog și cinci achiziții | Același set de șase identități |
| Execuție | Un contract UI pentru două motoare | Proprietar explicit al sesiunii |
| Raport | Extent original și verdict pytest | Reconciliere după închidere |

## Traseul dovezii

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Cum produce dovezi un caz Shop
    accDescr: Cazul furnizează așteptările, browserul furnizează observațiile, iar validarea consemnează dovezile în Extent.
    Shop["Caz Shop"] -->|folosește| UI["Browser"]
    Shop -->|așteptări| Checks["Validare"]
    UI -->|observații| Checks
    Checks -->|consemnează| Extent["Extent HTML"]
```

<details>
<summary><strong>Legendă — proprietate și dovezi</strong></summary>

- Cazul Shop furnizează valorile așteptate. Browserul furnizează starea observată.
- Validarea consemnează comparațiile și capturile în Extent.
- pytest furnizează verdictul nativ. Recipisa îi leagă fazele de inventarul raportului.

</details>


<details>
<summary><strong>Referințe — surse</strong></summary>

[Adaptor pytest](src/atf_py/pytest_adapter.py) · [Implementarea scenariilor Shop](src/atf_py/shop/__init__.py)

</details>

## Tehnologii

<details>
<summary><strong>Tehnologii — execuție, raportare și verificare</strong></summary>

| Tehnologie | Rol |
|---|---|
| Python 3.13 și uv | Pachet instalabil și dependențe blocate |
| pytest | Selecție, faze și verdict nativ |
| Playwright · Selenium | Chromium și Chrome desktop |
| Java 21 · Maven · [Publicația Reporting](lib/README.md) | Punte locală și HTML auditabil |
| Governance Kit g19 și Ruff | Reguli de documentație și calitate Python |
| LangGraph și SQLite | Checkpoint opțional și reluarea reviziei |

</details>

## Responsabilitățile componentelor

| Componentă | Responsabilitate | Sursă |
|---|---|---|
| Core și API | Configurație, termene și trafic pasiv | [Core](src/atf_py/core.py), [API](src/atf_py/api.py) |
| UI și motoare | Acțiuni comune, două sesiuni native | [UI](docs/architecture/UI.md) |
| Shop și contracte | Șase cazuri, calcule și corelare factură | [Shop](docs/PracticeShop.md) |
| pytest și Extent | Ciclul de viață, verdict și HTML | [Raportare](docs/Reporting.md) |
| RAG și guvernanță | Citări Git, reguli și reconciliere | [RAG](docs/RAG.md), [Guvernanță](docs/governance/README.md) |

## Pornire și orientare

<details>
<summary><strong>Instalare și teste implicite</strong></summary>

```powershell
uv sync --locked
mvn -B -ntp -f bridges/reporting/pom.xml validate
mvn -B -ntp -f bridges/reporting/pom.xml package
mvn -B -ntp -f bridges/governance/pom.xml clean package
uv run --locked pytest
```

</details>

Alege o selecție din strategia de testare. Catalogul dovezilor trimite la rezultatele originale pentru ambele motoare.

[Harta documentației](docs/README.md) · [Strategia de testare](docs/testing/ATF_TestingStrategy.md) · [Catalogul dovezilor](artifacts/reports/README.md)
