# Strategia de testare ATF

[Alegerea nivelului](#choose-test-level) · [Matricea modulelor](#module-test-matrix) · [Selecții native](#native-selections) · [Dovada UI](#ui-operation-proof)

## Perimetru

ATF Python verifică un singur contract Practice Shop prin Playwright și Selenium. pytest observă rezultatul nativ. Puntea Java de raportare scrie dovezile Extent originale.

<a id="choose-test-level"></a>

## Alege cel mai mic nivel util

| Nivel | Ce verifică |
| --- | --- |
| Unitar | Configurarea, bugetele cererilor și comparațiile Shop independente pe intrări fixe. |
| Componentă | Acțiunile, traficul și capturile prin furnizorul real, pe un fixture local. |
| Integrare | Transportul de raportare și reconcilierea raportului Extent original cu dovezile native pytest. |
| E2E | Catalogul și cele cinci achiziții într-o calificare per motor, pe Shop-ul configurat. |

Folosește [harta verificărilor și selectorii](README.md). Selecția implicită rulează fără browser. Componentele din browser și calificarea Shop-ului public se selectează explicit.

## Interpretează și păstrează dovezile

Corelează rezultatul nativ, HTML-ul Extent original și auditul Java din aceeași rulare. Păstrează commitul producătorului și profilul browserului.

RAG poate relua dovezile păstrate și respinge modificarea lor. Calificarea originală deține verdictul.

[Contractul de raportare](../Reporting.md) · [Rapoartele păstrate](../../artifacts/reports/README.md)

<a id="module-test-matrix"></a>

## Matricea modulelor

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

<a id="native-selections"></a>

## Selecții native

| Schimbare | Selecție | Dovadă |
| --- | --- | --- |
| Configurare, API sau regulă de domeniu | `uv run --locked pytest` | Rezultat nativ pytest |
| Acțiuni în browser sau trafic pasiv | pytest cu `--browser --engine playwright` sau `selenium` | Pagină locală, trafic și captură |
| Acceptanță Shop | pytest cu `--shop --engine playwright` sau `selenium` | Șase identități de caz într-o rulare per motor |
| Reluarea rapoartelor păstrate | `tests/governance/rag_extent_proof.py` | Recepții native, Extent original și audit Java |
| Documentație | `uv run --locked python -m atf_py.governance docs` | Rezultatele profilului de documentație |

[Pașii de selectare a browserului](README.md) arată cum pregătești browserul și contul. [Contractul de raportare](../Reporting.md) explică reconcilierea dovezilor native pytest și Java din aceeași rulare.

<a id="ui-operation-proof"></a>

## Dovada UI

Declară produsul, totalul sau identitatea facturii așteptate în mod independent. Într-un caz UI și API, corelează traficul original din browser cu observația din interfață.

Deschide [rapoartele păstrate](../../artifacts/reports/README.md) pentru rulările observate. Folosește reluarea RAG pentru a verifica recepțiile față de dovezile originale.

- **Catalog.** Înregistrează numele selectat, ruta de detaliu, numele păstrat și acțiunea de cumpărare în patru checkpointuri ordonate. [Catalog](../../src/atf_py/shop/catalog.py) · [Refuzul altui produs](../../tests/test_contracts.py)
- **Randare.** Un element vizibil trebuie să aibă arie pozitivă. Plata și confirmarea preiau textul și dimensiunile din aceeași observare. Paritatea verifică regula și păstrează măsurătorile originale. [Dovada UI](../../src/atf_py/shop/evidence.py) · [Paritate](../../src/atf_py/governance/shop_parity.py) · [Refuzul ariei zero](../../tests/governance/test_shop_report_parity.py)
- **Checkout.** Fluxul consolidat publică un checkpoint. O comandă duplicată rămâne în dovada de eșec. [Checkout](../../src/atf_py/shop/checkout.py)

[Contractele Shop](../../tests/shop/test_shop.py).
