# Report catalog

Each publication retains the original Extent HTML alongside the Java inventory and native pytest verdict. Verification runs against the retained files.

| Selection | Engine | Original evidence |
|---|---|---|
| Real browser component | Playwright | [Extent](component/playwright/extent-report.html), [Audit](component/playwright/audit.json), [Native pytest](component/playwright/native.json) |
| Real browser component | Selenium | [Extent](component/selenium/extent-report.html), [Audit](component/selenium/audit.json), [Native pytest](component/selenium/native.json) |
| Six Shop scenarios | Playwright | [Extent](shop/playwright/extent-report.html), [Audit](shop/playwright/audit.json), [Native pytest](shop/playwright/native.json) |
| Six Shop scenarios | Selenium | [Extent](shop/selenium/extent-report.html), [Audit](shop/selenium/audit.json), [Native pytest](shop/selenium/native.json) |

Each receipt retains 35 source fingerprints. The component runs use `e2ff95b` for Playwright and `de603ac` for Selenium. Both Shop runs use `f40447e`.

[Reporting contract](../../docs/Reporting.md) · [Verification selections](../../docs/testing/README.md)
