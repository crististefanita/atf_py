# ATF-PY

Un caz Shop declară ce așteaptă și ce a observat. Configurația selectează Playwright sau Selenium înaintea pornirii browserului.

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
    Py["pytest"] -->|selectează| Shop["Caz Shop"]
    Shop -->|observă| UI["Browser"]
    UI -->|furnizează| Rows["Comparații"]
    Rows -->|explică| Extent["Extent HTML"]
    Rows -->|susține| Verdict["Verdict pytest"]
```

<details>
<summary><strong>Legendă — proprietate și dovezi</strong></summary>

- Adaptorul de testare închide browserul înainte de verdictul final.
- Calculele și criteriile de acceptare aparțin cazului Shop.
- Recipisa leagă fazele pytest de inventarul raportului HTML.

</details>


<details>
<summary><strong>Referințe — surse</strong></summary>

[Adaptor pytest](src/atf_py/pytest_adapter.py) · [Implementarea scenariilor Shop](src/atf_py/shop.py)

</details>

## Tehnologii

<details>
<summary><strong>Tehnologii — execuție, raportare și verificare</strong></summary>

| Tehnologie | Rol |
|---|---|
| Python 3.13 și uv | Pachet instalabil și dependențe blocate |
| pytest | Selecție, faze și verdict nativ |
| Playwright · Selenium | Chromium și Chrome desktop |
| Java 21 · Maven · Extent j31 | Punte locală și HTML auditabil |
| Governance Kit g19 și Ruff | Reguli de documentație și calitate Python |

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

Pentru browser și Shop, urmează selecțiile din strategia de testare. Ghidul UI arată aceleași operații pe ambele motoare.

[Harta documentației](docs/README.md) · [Strategia de testare](docs/testing/README.md) · [Catalogul dovezilor](artifacts/reports/README.md)
