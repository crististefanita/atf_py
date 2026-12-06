# Portable configuration

| Setting | Authority | Validation |
|---|---|---|
| Engine and mode | `ui.engine`, `ui.headless` | `playwright` or `selenium`, `true` or `false`. |
| Viewport and deadline | `ui.viewport.*`, `ui.timeout.seconds` | 320–3840 × 200–2160 px, 1–300 s. |
| Target | `app.base.url` and `shop.api.url` | HTTP(S) without credentials or fragments. |
| Files | `reports.directory`, `ui.browser.binary`, `ui.driver.binary` | Paths stay inside the project. Optional binaries must exist. |
| Existing account | `shop.account.file` | Under `config/*.local.properties`, ignored by Git. |

The runtime discovers the checkout from `pyproject.toml` and `config/atf.properties`. pytest applies `--engine` over the file before the provider starts.

For Playwright, install Chromium with the command shipped with the SDK. Selenium can use Selenium Manager or configured Chrome and ChromeDriver binaries. Only Selenium accepts `ui.driver.binary`.

When provisioning Selenium outside the checkout, `SE_BROWSER_PATH` and `SE_CHROMEDRIVER` can select an installed matching pair. Keep these machine paths in the shell environment.

[General properties](../../config/atf.properties) · [Shop properties](../../config/practice-shop.properties) · [Implementation](../../src/atf_py/core.py)
