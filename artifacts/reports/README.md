# Catalogul rapoartelor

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
