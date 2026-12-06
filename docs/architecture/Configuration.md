# Configurație portabilă

| Setare | Autoritate | Validare |
|---|---|---|
| Motor | `ui.engine` sau `--engine` | Playwright sau Selenium. |
| Fereastră și termen | `ui.viewport.*`, `ui.timeout.seconds` | Domenii întregi și limite explicite. |
| Țintă | `app.base.url` și `shop.api.url` | HTTP(S), fără credențiale în URL. |
| Fișiere | `reports.directory`, executabile opționale | Relative la proiect și verificate înaintea alocării. |
| Cont existent | `shop.account.file` | Numai `config/*.local.properties`, ignorat de Git. |

Pe Playwright, instalează Chromium prin comanda distribuită cu SDK-ul. Selenium poate utiliza Selenium Manager sau binare Chrome și ChromeDriver configurate local.

Pentru instalarea Selenium în afara checkout-ului, `SE_BROWSER_PATH` și `SE_CHROMEDRIVER` pot selecta o pereche compatibilă. Păstrează aceste căi în mediul shellului.

[Proprietăți generale](../../config/atf.properties) · [Proprietăți Shop](../../config/practice-shop.properties) · [Implementare](../../src/atf_py/core.py)
