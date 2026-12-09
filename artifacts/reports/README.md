# Catalogul rapoartelor

<a id="shop-pliers-20261209"></a>

## Șase scenarii Shop pe Playwright și Selenium

Rularea din 9 decembrie 2026 a trecut 6/6 pe fiecare motor pe revizia `fc5cc38`. Fiecare rulare a folosit două produse Pliers din stoc și un cont sintetic proaspăt în instanța izolată Toolshop Sprint 5.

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
