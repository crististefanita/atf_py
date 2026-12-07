# ATF testing strategy

## Scope

ATF Python verifies one Practice Shop contract through Playwright and Selenium. pytest observes the native result. The Java reporting bridge writes the original Extent evidence.

## Select the lowest useful level

| Level | What it verifies |
| --- | --- |
| Unit | Configuration, request budgets and independent Shop comparisons on fixed inputs. |
| Component | Browser actions, traffic and captures on a local fixture, through the real provider. |
| Integration | Reporting transport and reconciliation of the original Extent with native pytest evidence. |
| E2E | Catalog and five purchase cases in one qualification run per engine on the configured Shop. |

Use the [verification map and selectors](README.md). The default selection runs without a browser. Browser component and public Shop qualifications are explicit.

See the [testing guide](ATF_TestingGuide.md) for the matrix and commands.

## Interpret and retain evidence

Match the native result, original Extent HTML and Java audit from the same run. Retain the producer commit and browser profile.

RAG may replay retained evidence and reject changes to it. The original qualification still owns the verdict.

[Reporting contract](../Reporting.md) · [Retained reports](../../artifacts/reports/README.md)
