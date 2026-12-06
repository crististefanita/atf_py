# Portable configuration

| Setting | Authority | Validation |
|---|---|---|
| Engine | `ui.engine` or `--engine` | Playwright or Selenium. |
| Viewport and deadline | `ui.viewport.*`, `ui.timeout.seconds` | Explicit integer ranges. |
| Target | `app.base.url` and `shop.api.url` | HTTP(S), without credentials in the URL. |
| Files | `reports.directory`, optional binaries | Project-relative and validated before allocation. |
| Existing account | `shop.account.file` | Under `config/*.local.properties`, ignored by Git. |

For Playwright, install Chromium with the command shipped with the SDK. Selenium can use Selenium Manager or locally configured Chrome and ChromeDriver binaries.

When provisioning Selenium outside the checkout, `SE_BROWSER_PATH` and `SE_CHROMEDRIVER` can select an installed matching pair. Keep these machine paths in the shell environment.

[General properties](../../config/atf.properties) · [Shop properties](../../config/practice-shop.properties) · [Implementation](../../src/atf_py/core.py)
