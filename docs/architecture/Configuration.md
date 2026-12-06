# Configurație portabilă

| Setare | Autoritate | Validare |
|---|---|---|
| Motor și mod | `ui.engine`, `ui.headless` | `playwright` sau `selenium`, `true` sau `false`. |
| Zonă vizibilă și termen | `ui.viewport.*`, `ui.timeout.seconds` | 320–3840 × 200–2160 px, 1–300 s. |
| Țintă | `app.base.url` și `shop.api.url` | HTTP(S) fără credențiale sau fragmente. |
| Fișiere | `reports.directory`, `ui.browser.binary`, `ui.driver.binary` | Căile rămân în proiect. Binarele opționale trebuie să existe. |
| Cont existent | `shop.account.file` | Numai `config/*.local.properties`, ignorat de Git. |

Execuția identifică proiectul după `pyproject.toml` și `config/atf.properties`. pytest aplică `--engine` peste valoarea din fișier înainte să pornească furnizorul.

Pentru Playwright, instalează Chromium prin comanda distribuită cu SDK-ul. Selenium poate folosi Selenium Manager sau binarele Chrome și ChromeDriver configurate. Doar Selenium acceptă `ui.driver.binary`.

Pentru instalarea Selenium în afara checkout-ului, `SE_BROWSER_PATH` și `SE_CHROMEDRIVER` pot selecta o pereche compatibilă. Păstrează aceste căi în mediul shellului.

[Proprietăți generale](../../config/atf.properties) · [Proprietăți Shop](../../config/practice-shop.properties) · [Implementare](../../src/atf_py/core.py)
