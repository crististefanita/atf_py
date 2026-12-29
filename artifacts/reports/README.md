# Catalogul rapoartelor

<a id="read-shop-report"></a>

## Cum citești un raport Shop

Descarcă raportul Extent din [rezultatele Shop](#shop-pliers-flow-parity) și deschide-l în browser. Caută scenariul după titlu.

- **Acțiuni.** Urmărește pașii din browser, de la pregătire la corpul testului. Un clic consemnează o acțiune.
- **Validări.** Compară valoarea așteptată cu cea observată la fiecare aserțiune. Fluxul exclusiv UI grupează comparațiile într-o singură validare.
- **Dovadă API.** În scenariile cu verificări API, găsești cererea din browser, răspunsul și comparațiile făcute pe baza lor.
- **Verdict.** Caută clasa scenariului din Audit JSON între parantezele drepte din XML-ul pytest. Audit JSON păstrează și ordinea pașilor și comparațiilor.

<a id="shop-configured-product"></a>

## Shop cu produs configurabil

Cele șase scenarii au trecut pe fiecare motor. Cumpărările au folosit două bucăți Mini Screwdriver din stoc. Fiecare motor a folosit un cont sintetic proaspăt și a trecut verificarea sursei.

[Manifestul rulărilor](shop-configured-product/manifest.json)

| Motor | Raport | Rezultat nativ | Audit și timpi |
| --- | --- | --- | --- |
| Playwright · 6/6 | [Extent](shop-configured-product/playwright/playwright-489372e7-3b2a-4f86-a535-08576f4ba834/extent-report.html) | [pytest XML](shop-configured-product/playwright/playwright-489372e7-3b2a-4f86-a535-08576f4ba834/pytest.xml) | [Audit JSON](shop-configured-product/playwright/playwright-489372e7-3b2a-4f86-a535-08576f4ba834/audit.json) · [Lifecycle](shop-configured-product/playwright/playwright-489372e7-3b2a-4f86-a535-08576f4ba834/lifecycle.json) |
| Selenium · 6/6 | [Extent](shop-configured-product/selenium/selenium-6b70ab65-fe15-4ee2-b79c-f5c404aeb12c/extent-report.html) | [pytest XML](shop-configured-product/selenium/selenium-6b70ab65-fe15-4ee2-b79c-f5c404aeb12c/pytest.xml) | [Audit JSON](shop-configured-product/selenium/selenium-6b70ab65-fe15-4ee2-b79c-f5c404aeb12c/audit.json) · [Lifecycle](shop-configured-product/selenium/selenium-6b70ab65-fe15-4ee2-b79c-f5c404aeb12c/lifecycle.json) |

<a id="shop-pliers-flow-parity"></a>

## Calificarea fluxului Shop

Cele șase scenarii au trecut pe fiecare motor. Cumpărările au folosit două bucăți Pliers din stoc, iar scenariile de cont au folosit conturi sintetice proaspete. Sursa fiecărei rulări a fost verificată.

[Manifestul rulărilor](shop-pliers-flow-parity/manifest.json)

| Motor | Extent | Rezultat nativ | Audit și timpi |
| --- | --- | --- | --- |
| Playwright | [Extent](shop-pliers-flow-parity/playwright/playwright-77bef2fe-b480-4ad5-9cea-38b4a48d64bf/extent-report.html) | [pytest XML](shop-pliers-flow-parity/playwright/playwright-77bef2fe-b480-4ad5-9cea-38b4a48d64bf/pytest.xml) | [Audit JSON](shop-pliers-flow-parity/playwright/playwright-77bef2fe-b480-4ad5-9cea-38b4a48d64bf/audit.json) · [Timpi](shop-pliers-flow-parity/playwright/playwright-77bef2fe-b480-4ad5-9cea-38b4a48d64bf/lifecycle.json) |
| Selenium | [Extent](shop-pliers-flow-parity/selenium/selenium-f8317541-ec59-4bdc-91f6-19f3107de43f/extent-report.html) | [pytest XML](shop-pliers-flow-parity/selenium/selenium-f8317541-ec59-4bdc-91f6-19f3107de43f/pytest.xml) | [Audit JSON](shop-pliers-flow-parity/selenium/selenium-f8317541-ec59-4bdc-91f6-19f3107de43f/audit.json) · [Timpi](shop-pliers-flow-parity/selenium/selenium-f8317541-ec59-4bdc-91f6-19f3107de43f/lifecycle.json) |

<a id="shop-pliers-native-evidence"></a>

<a id="shop-pliers-verified-source"></a>

## Shop pe sursa verificată

Selecția Shop folosește Pliers din stoc și un cont proaspăt pentru fiecare motor. Recipisa identifică sursa care a produs rularea și leagă rezultatul nativ de Extent.

[Manifestul rulărilor](shop-pliers-verified-source/manifest.json)

| Motor | Trecute | Dovezi originale |
| --- | ---: | --- |
| Playwright | 6/6 | [Extent](shop-pliers-verified-source/playwright/playwright-89bd7ed9-4e8d-43b9-817b-fe0a1a8588dd/extent-report.html) · [Rezultat nativ](shop-pliers-verified-source/playwright/playwright-89bd7ed9-4e8d-43b9-817b-fe0a1a8588dd/pytest.xml) · [Audit JSON](shop-pliers-verified-source/playwright/playwright-89bd7ed9-4e8d-43b9-817b-fe0a1a8588dd/audit.json) · [Timpi](shop-pliers-verified-source/playwright/playwright-89bd7ed9-4e8d-43b9-817b-fe0a1a8588dd/lifecycle.json) |
| Selenium | 6/6 | [Extent](shop-pliers-verified-source/selenium/selenium-e725aa2c-d6a2-41dc-a309-1b67c28cc7cd/extent-report.html) · [Rezultat nativ](shop-pliers-verified-source/selenium/selenium-e725aa2c-d6a2-41dc-a309-1b67c28cc7cd/pytest.xml) · [Audit JSON](shop-pliers-verified-source/selenium/selenium-e725aa2c-d6a2-41dc-a309-1b67c28cc7cd/audit.json) · [Timpi](shop-pliers-verified-source/selenium/selenium-e725aa2c-d6a2-41dc-a309-1b67c28cc7cd/lifecycle.json) |

## Dovezile Shop pe motoare

Toate cele șase scenarii au trecut pe fiecare motor, cu Pliers din stoc și un cont sintetic nou pentru fiecare rulare.

Rezultatul pytest păstrează timpi separați pentru închiderea contextului, a browserului și a runtime-ului Playwright sau pentru oprirea WebDriver și curățarea profilului Selenium.

Verificarea sursei a confirmat că rezultatul provine din codul și mediul de execuție consemnate. [Manifestul rulărilor](shop-pliers-native-evidence/manifest.json)

| Motor | Extent | Dovezi originale |
| --- | --- | --- |
| Playwright | [Extent](shop-pliers-native-evidence/playwright/playwright-17914ddc-bc65-4ddb-972e-b81326396d01/extent-report.html) | [pytest XML](shop-pliers-native-evidence/playwright/playwright-17914ddc-bc65-4ddb-972e-b81326396d01/pytest.xml) · [Timpi de eliberare](shop-pliers-native-evidence/playwright/playwright-17914ddc-bc65-4ddb-972e-b81326396d01/lifecycle.json) · [Sursă](shop-pliers-native-evidence/playwright/playwright-17914ddc-bc65-4ddb-972e-b81326396d01/native.json) |
| Selenium | [Extent](shop-pliers-native-evidence/selenium/selenium-799459d5-3f4c-47b6-b936-2e12e9b0784d/extent-report.html) | [pytest XML](shop-pliers-native-evidence/selenium/selenium-799459d5-3f4c-47b6-b936-2e12e9b0784d/pytest.xml) · [Timpi de eliberare](shop-pliers-native-evidence/selenium/selenium-799459d5-3f4c-47b6-b936-2e12e9b0784d/lifecycle.json) · [Sursă](shop-pliers-native-evidence/selenium/selenium-799459d5-3f4c-47b6-b936-2e12e9b0784d/native.json) |

<a id="shop-pliers-current-source-20261209"></a>

## Pliers cu dovada sursei de execuție

Cele șase scenarii Shop existente au trecut pe fiecare motor pentru revizia `2f2af3d`. Calificarea a folosit două produse Pliers din stoc și un cont sintetic nou per rulare.

Verificarea `--current-source` a confirmat sursa și artefactele de execuție. [Manifestul și amprentele fișierelor](shop-pliers-current-source-20261209/manifest.json)

| Motor | Extent | Rezultat nativ și dovada sursei |
|---|---|---|
| Playwright | [Extent](shop-pliers-current-source-20261209/playwright/playwright-ebc45aa2-bf73-41d9-b108-3f7e049c6bcf/extent-report.html) | [pytest XML](shop-pliers-current-source-20261209/playwright/playwright-ebc45aa2-bf73-41d9-b108-3f7e049c6bcf/pytest.xml) · [SHA-256](shop-pliers-current-source-20261209/playwright/playwright-ebc45aa2-bf73-41d9-b108-3f7e049c6bcf/native.json) |
| Selenium | [Extent](shop-pliers-current-source-20261209/selenium/selenium-0289308d-c37b-4476-87bd-785e2a4b815a/extent-report.html) | [pytest XML](shop-pliers-current-source-20261209/selenium/selenium-0289308d-c37b-4476-87bd-785e2a4b815a/pytest.xml) · [SHA-256](shop-pliers-current-source-20261209/selenium/selenium-0289308d-c37b-4476-87bd-785e2a4b815a/native.json) |

<a id="shop-pliers-20261209"></a>

## Șase scenarii Shop pe Playwright și Selenium

Calificarea Pliers arhivată a trecut 6/6 pe fiecare motor la revizia `fc5cc38`. Fiecare rulare a folosit două produse Pliers din stoc și un cont sintetic nou în instanța izolată Toolshop.

[Manifestul](shop-pliers-20261209/manifest.json) leagă fișierele originale, revizia și datele de intrare.

| Motor | Raport Extent | Comparații | Rezultat nativ |
| --- | --- | --- | --- |
| Playwright | [Extent](shop-pliers-20261209/playwright/extent-report.html) | [Audit](shop-pliers-20261209/playwright/audit.json) | [6/6](shop-pliers-20261209/playwright/native.json) |
| Selenium | [Extent](shop-pliers-20261209/selenium/extent-report.html) | [Audit](shop-pliers-20261209/selenium/audit.json) | [6/6](shop-pliers-20261209/selenium/native.json) |

Catalogul păstrează HTML-ul Extent original, auditul Java și rezultatul nativ pytest pentru fiecare rulare.

| Selecție | Motor | Commit producător | Dovezi originale |
|---|---|---|---|
| Componentă în browser real | Playwright | [`e2ff95b`](https://github.com/crististefanita/atf_py/commit/e2ff95b619c9f79e0c6a0805d0da02e3f6c43782) | [Extent](component/playwright/extent-report.html) · [Audit](component/playwright/audit.json) · [Verdict pytest](component/playwright/native.json) |
| Componentă în browser real | Selenium | [`de603ac`](https://github.com/crististefanita/atf_py/commit/de603ac0383a59113090bc3dea53cb2853a075dc) | [Extent](component/selenium/extent-report.html) · [Audit](component/selenium/audit.json) · [Verdict pytest](component/selenium/native.json) |
| Șase scenarii Shop | Playwright | [`f40447e`](https://github.com/crististefanita/atf_py/commit/f40447e677326d19125fef1c0f0c6f608cb7cb99) | [Extent](shop/playwright/extent-report.html) · [Audit](shop/playwright/audit.json) · [Verdict pytest](shop/playwright/native.json) |
| Șase scenarii Shop | Selenium | [`f40447e`](https://github.com/crististefanita/atf_py/commit/f40447e677326d19125fef1c0f0c6f608cb7cb99) | [Extent](shop/selenium/extent-report.html) · [Audit](shop/selenium/audit.json) · [Verdict pytest](shop/selenium/native.json) |

## Perimetrul verificării

Fiecare recipisă păstrează amprentele a 35 de fișiere. Commiturile de mai sus identifică execuțiile originale. Auditul rulat dintr-un checkout ulterior verifică fișierele păstrate.

Folosește `--current-source` când califici checkout-ul curent. Opțiunea cere potrivirea exactă a intrărilor cu recipisa.

[Contractul de raportare](../../docs/Reporting.md) · [Selecțiile de verificare](../../docs/testing/README.md)

<a id="shop-shared-pliers"></a>

## Pliers pe ambele motoare

Aceeași instanță ToolShop, același produs și câte un cont proaspăt pe motor. Manifestul leagă cele 12 verdicte de fișierele originale și de sursa rulării. [Manifestul rulărilor](shop-shared-pliers/manifest.json)

## Probă de componentă pentru închiderea Playwright

Urmele driverului în Python și Java separă ieșirea procesului de curățarea directoarelor. [Comparație](playwright-close-component/measurement.json) · [Jurnalul Python](playwright-close-component/lifecycle.json) · [XML pytest](playwright-close-component/pytest.xml)

<a id="shop-pliers-driver-trace"></a>

## Pliers și închiderea browserului

[Manifestul rulărilor](shop-pliers-driver-trace/manifest.json) · [Urmele driverului Playwright](shop-pliers-driver-trace-playwright-close/measurement.json)

<a id="shop-checkpoint-parity"></a>

## Paritatea checkpointurilor Shop

Ambele motoare trec cele șase cazuri Shop cu același contract pentru checkpointuri și API. [Recipise native](shop-checkpoint-parity/manifest.json)
