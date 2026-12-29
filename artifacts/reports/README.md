# Report catalog

<a id="read-shop-report"></a>

## How to read a Shop report

Download the Extent report from the [Shop results](#shop-pliers-flow-parity) and open it in your browser. Find the scenario by title.

- **Actions.** Follow the browser steps from setup to the test body. Locate the first failed event when a run is interrupted.
- **Validations.** Compare expected and observed values for each assertion. The single UI-only flow groups its comparisons in one validation.
- **API evidence.** In scenarios with API checks, read the browser request, response and the comparisons made on them.
- **Verdict.** Match the scenario class in Audit JSON to the bracketed identifier in pytest XML. Audit JSON also preserves the steps and comparisons in order.

<a id="shop-configured-product"></a>

## Shop with a configured product

The six scenarios passed on each engine. Purchases used two in-stock Mini Screwdrivers. Each engine used a fresh synthetic account and passed source verification.

[Run manifest](shop-configured-product/manifest.json)

| Engine | Report | Native result | Audit and timing |
| --- | --- | --- | --- |
| Playwright · 6/6 | [Extent](shop-configured-product/playwright/playwright-489372e7-3b2a-4f86-a535-08576f4ba834/extent-report.html) | [pytest XML](shop-configured-product/playwright/playwright-489372e7-3b2a-4f86-a535-08576f4ba834/pytest.xml) | [Audit JSON](shop-configured-product/playwright/playwright-489372e7-3b2a-4f86-a535-08576f4ba834/audit.json) · [Lifecycle](shop-configured-product/playwright/playwright-489372e7-3b2a-4f86-a535-08576f4ba834/lifecycle.json) |
| Selenium · 6/6 | [Extent](shop-configured-product/selenium/selenium-6b70ab65-fe15-4ee2-b79c-f5c404aeb12c/extent-report.html) | [pytest XML](shop-configured-product/selenium/selenium-6b70ab65-fe15-4ee2-b79c-f5c404aeb12c/pytest.xml) | [Audit JSON](shop-configured-product/selenium/selenium-6b70ab65-fe15-4ee2-b79c-f5c404aeb12c/audit.json) · [Lifecycle](shop-configured-product/selenium/selenium-6b70ab65-fe15-4ee2-b79c-f5c404aeb12c/lifecycle.json) |

<a id="shop-pliers-flow-parity"></a>

## Shop flow qualification

The six scenarios passed on each engine. Purchases used two in-stock Pliers and the account scenarios used fresh synthetic accounts. The source of each run was verified.

[Run manifest](shop-pliers-flow-parity/manifest.json)

| Engine | Extent | Native result | Audit and timing |
| --- | --- | --- | --- |
| Playwright | [Extent](shop-pliers-flow-parity/playwright/playwright-77bef2fe-b480-4ad5-9cea-38b4a48d64bf/extent-report.html) | [pytest XML](shop-pliers-flow-parity/playwright/playwright-77bef2fe-b480-4ad5-9cea-38b4a48d64bf/pytest.xml) | [Audit JSON](shop-pliers-flow-parity/playwright/playwright-77bef2fe-b480-4ad5-9cea-38b4a48d64bf/audit.json) · [Lifecycle](shop-pliers-flow-parity/playwright/playwright-77bef2fe-b480-4ad5-9cea-38b4a48d64bf/lifecycle.json) |
| Selenium | [Extent](shop-pliers-flow-parity/selenium/selenium-f8317541-ec59-4bdc-91f6-19f3107de43f/extent-report.html) | [pytest XML](shop-pliers-flow-parity/selenium/selenium-f8317541-ec59-4bdc-91f6-19f3107de43f/pytest.xml) | [Audit JSON](shop-pliers-flow-parity/selenium/selenium-f8317541-ec59-4bdc-91f6-19f3107de43f/audit.json) · [Lifecycle](shop-pliers-flow-parity/selenium/selenium-f8317541-ec59-4bdc-91f6-19f3107de43f/lifecycle.json) |

<a id="shop-pliers-native-evidence"></a>

<a id="shop-pliers-verified-source"></a>

## Shop on verified source

The existing Shop selection uses in-stock Pliers and a fresh account per engine. The run receipt identifies the producing source and binds the native result to Extent.

[Run manifest](shop-pliers-verified-source/manifest.json)

| Engine | Passed | Original evidence |
| --- | ---: | --- |
| Playwright | 6/6 | [Extent](shop-pliers-verified-source/playwright/playwright-89bd7ed9-4e8d-43b9-817b-fe0a1a8588dd/extent-report.html) · [Native](shop-pliers-verified-source/playwright/playwright-89bd7ed9-4e8d-43b9-817b-fe0a1a8588dd/pytest.xml) · [Audit JSON](shop-pliers-verified-source/playwright/playwright-89bd7ed9-4e8d-43b9-817b-fe0a1a8588dd/audit.json) · [Lifecycle](shop-pliers-verified-source/playwright/playwright-89bd7ed9-4e8d-43b9-817b-fe0a1a8588dd/lifecycle.json) |
| Selenium | 6/6 | [Extent](shop-pliers-verified-source/selenium/selenium-e725aa2c-d6a2-41dc-a309-1b67c28cc7cd/extent-report.html) · [Native](shop-pliers-verified-source/selenium/selenium-e725aa2c-d6a2-41dc-a309-1b67c28cc7cd/pytest.xml) · [Audit JSON](shop-pliers-verified-source/selenium/selenium-e725aa2c-d6a2-41dc-a309-1b67c28cc7cd/audit.json) · [Lifecycle](shop-pliers-verified-source/selenium/selenium-e725aa2c-d6a2-41dc-a309-1b67c28cc7cd/lifecycle.json) |

## Shop evidence by browser

All six scenarios passed on each engine, with in-stock Pliers and a fresh synthetic account for each run.

The pytest result includes separate durations for Playwright context, browser and runtime closure, or Selenium WebDriver shutdown and profile cleanup.

Source verification confirmed that the result came from the recorded code and runtime. [Run manifest](shop-pliers-native-evidence/manifest.json)

| Engine | Extent | Original evidence |
| --- | --- | --- |
| Playwright | [Extent](shop-pliers-native-evidence/playwright/playwright-17914ddc-bc65-4ddb-972e-b81326396d01/extent-report.html) | [pytest XML](shop-pliers-native-evidence/playwright/playwright-17914ddc-bc65-4ddb-972e-b81326396d01/pytest.xml) · [Release timings](shop-pliers-native-evidence/playwright/playwright-17914ddc-bc65-4ddb-972e-b81326396d01/lifecycle.json) · [Source](shop-pliers-native-evidence/playwright/playwright-17914ddc-bc65-4ddb-972e-b81326396d01/native.json) |
| Selenium | [Extent](shop-pliers-native-evidence/selenium/selenium-799459d5-3f4c-47b6-b936-2e12e9b0784d/extent-report.html) | [pytest XML](shop-pliers-native-evidence/selenium/selenium-799459d5-3f4c-47b6-b936-2e12e9b0784d/pytest.xml) · [Release timings](shop-pliers-native-evidence/selenium/selenium-799459d5-3f4c-47b6-b936-2e12e9b0784d/lifecycle.json) · [Source](shop-pliers-native-evidence/selenium/selenium-799459d5-3f4c-47b6-b936-2e12e9b0784d/native.json) |

<a id="shop-pliers-current-source-20261209"></a>

## Pliers with committed execution evidence

The six existing Shop scenarios passed on each engine at revision `2f2af3d`. Each run used two in-stock Pliers and a fresh synthetic account.

`--current-source` verified the producing source and materialized runtime. [Manifest and file digests](shop-pliers-current-source-20261209/manifest.json)

| Engine | Extent | Native result and source proof |
|---|---|---|
| Playwright | [Extent](shop-pliers-current-source-20261209/playwright/playwright-ebc45aa2-bf73-41d9-b108-3f7e049c6bcf/extent-report.html) | [pytest XML](shop-pliers-current-source-20261209/playwright/playwright-ebc45aa2-bf73-41d9-b108-3f7e049c6bcf/pytest.xml) · [SHA-256](shop-pliers-current-source-20261209/playwright/playwright-ebc45aa2-bf73-41d9-b108-3f7e049c6bcf/native.json) |
| Selenium | [Extent](shop-pliers-current-source-20261209/selenium/selenium-0289308d-c37b-4476-87bd-785e2a4b815a/extent-report.html) | [pytest XML](shop-pliers-current-source-20261209/selenium/selenium-0289308d-c37b-4476-87bd-785e2a4b815a/pytest.xml) · [SHA-256](shop-pliers-current-source-20261209/selenium/selenium-0289308d-c37b-4476-87bd-785e2a4b815a/native.json) |

<a id="shop-pliers-20261209"></a>

## Six Shop scenarios on Playwright and Selenium

The archived Pliers qualification passed 6/6 on each engine at revision `fc5cc38`. Each run used two in-stock Pliers and a fresh synthetic account in isolated Toolshop.

The [manifest](shop-pliers-20261209/manifest.json) binds the original files, revision and execution inputs.

| Engine | Extent report | Comparisons | Native result |
| --- | --- | --- | --- |
| Playwright | [Extent](shop-pliers-20261209/playwright/extent-report.html) | [Audit](shop-pliers-20261209/playwright/audit.json) | [6/6](shop-pliers-20261209/playwright/native.json) |
| Selenium | [Extent](shop-pliers-20261209/selenium/extent-report.html) | [Audit](shop-pliers-20261209/selenium/audit.json) | [6/6](shop-pliers-20261209/selenium/native.json) |

For each run, the catalog retains the original Extent HTML, the Java audit and the native pytest result.

| Selection | Engine | Producer commit | Original evidence |
|---|---|---|---|
| Real browser component | Playwright | [`e2ff95b`](https://github.com/crististefanita/atf_py/commit/e2ff95b619c9f79e0c6a0805d0da02e3f6c43782) | [Extent](component/playwright/extent-report.html) · [Audit](component/playwright/audit.json) · [Native pytest](component/playwright/native.json) |
| Real browser component | Selenium | [`de603ac`](https://github.com/crististefanita/atf_py/commit/de603ac0383a59113090bc3dea53cb2853a075dc) | [Extent](component/selenium/extent-report.html) · [Audit](component/selenium/audit.json) · [Native pytest](component/selenium/native.json) |
| Six Shop scenarios | Playwright | [`f40447e`](https://github.com/crististefanita/atf_py/commit/f40447e677326d19125fef1c0f0c6f608cb7cb99) | [Extent](shop/playwright/extent-report.html) · [Audit](shop/playwright/audit.json) · [Native pytest](shop/playwright/native.json) |
| Six Shop scenarios | Selenium | [`f40447e`](https://github.com/crististefanita/atf_py/commit/f40447e677326d19125fef1c0f0c6f608cb7cb99) | [Extent](shop/selenium/extent-report.html) · [Audit](shop/selenium/audit.json) · [Native pytest](shop/selenium/native.json) |

## Verification scope

Each receipt fingerprints 35 files. The commits above identify the original executions. An audit run from a later checkout verifies the retained files.

Use `--current-source` when qualifying the current checkout. This option requires an exact match between its inputs and the receipt.

[Reporting contract](../../docs/Reporting.md) · [Verification selections](../../docs/testing/README.md)

<a id="shop-shared-pliers"></a>

## Pliers on both engines

One ToolShop instance, one product and a fresh account per engine. The manifest connects all 12 verdicts to the original files and producing source. [Run manifest](shop-shared-pliers/manifest.json)

## Playwright release component

The Python and Java driver traces separate the process-exit event from directory cleanup. [Comparison](playwright-close-component/measurement.json) · [Python lifecycle](playwright-close-component/lifecycle.json) · [pytest XML](playwright-close-component/pytest.xml)

<a id="shop-pliers-driver-trace"></a>

## Pliers and browser shutdown

[Run manifest](shop-pliers-driver-trace/manifest.json) · [Playwright driver traces](shop-pliers-driver-trace-playwright-close/measurement.json)

<a id="shop-checkpoint-parity"></a>

## Shop checkpoint parity

Both engines pass the six Shop cases against the same checkpoint and API contract. [Native receipts](shop-checkpoint-parity/manifest.json)
