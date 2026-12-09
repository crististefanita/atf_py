# Report catalog

<a id="shop-pliers-20261209"></a>

## Six Shop scenarios on Playwright and Selenium

The December 9, 2026 cohort passed 6/6 on each engine at revision `fc5cc38`. The isolated Toolshop Sprint 5 deployment used in-stock Pliers, a quantity of two and a fresh synthetic account for each run. The [manifest](shop-pliers-20261209/manifest.json) binds the original files, revision and execution inputs.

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
