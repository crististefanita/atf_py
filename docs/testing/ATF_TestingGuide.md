# Ghid de testare

## Alege proba

Pornește de la [strategia de testare](ATF_TestingStrategy.md). Matricea leagă fiecare zonă de nivelul care poate observa o regresie.

| Zonă | Verificări implicite | Verificări explicite |
| --- | --- | --- |
| [Core și API](../../tests/test_contracts.py) | Unitar · configurare, limite de cereri și mascarea datelor | — |
| [Playwright și Selenium](../../tests/browser/test_provider.py) | — | Componentă · acțiuni în browser, trafic pasiv și captură |
| [Contract Shop](../../tests/test_contracts.py) și [cazuri Shop](../../tests/shop/test_shop.py) | Unitar · totaluri independente și corelarea facturii | E2E · catalog și cinci achiziții |
| [Transport Extent](../../tests/test_extent_transport.py) și [paritate Shop](../../tests/governance/test_shop_report_parity.py) | Integrare · închiderea transportului și paritate offline | Dovezi păstrate · recepții native și audit Java |
| [Captură și reluare RAG](../../tests/governance/rag_extent_proof.py) | Verificarea surselor | Reluare pe ambele rulări de browser păstrate |
| [Pilot LangGraph](../../tests/governance/rag_pilot_proof.py) | — | Componentă · reluare în alt proces și respingerea intrărilor schimbate |
| [Documentație](../governance/README.md) | — | Guvernanță · linkuri, diagrame, legende și ediții |

[Inventarul verificărilor](README.md) arată cazurile exacte, dependențele și dovezile păstrate pentru aceste verificări.

## Rulează selecția

| Schimbare | Selecție | Dovadă |
| --- | --- | --- |
| Configurare, API sau regulă de domeniu | `uv run --locked pytest` | Rezultat nativ pytest |
| Acțiuni în browser sau trafic pasiv | pytest cu `--browser --engine playwright` sau `selenium` | Pagină locală, trafic și captură |
| Acceptanță Shop | pytest cu `--shop --engine playwright` sau `selenium` | Șase identități de caz într-o rulare per motor |
| Reluarea rapoartelor păstrate | `tests/governance/rag_extent_proof.py` | Recepții native, Extent original și audit Java |
| Documentație | `uv run --locked python -m atf_py.governance docs` | Rezultatele profilului de documentație |

[Pașii de selectare a browserului](README.md) arată cum pregătești browserul și contul. [Contractul de raportare](../Reporting.md) explică reconcilierea dovezilor native pytest și Java din aceeași rulare.

## Numește așteptarea

Declară produsul, totalul sau identitatea facturii așteptate în mod independent. Într-un caz UI și API, corelează traficul original din browser cu observația din interfață.

Deschide [rapoartele păstrate](../../artifacts/reports/README.md) pentru rulările observate. Folosește reluarea RAG pentru a verifica recepțiile față de dovezile originale.
