# ATF-PY

The same Shop case runs on Playwright or Selenium. Configuration selects the engine before the browser starts.

The native pytest run records the verdict. Extent explains the result with actions, comparisons and screenshots taken at checkpoints.

## At a glance

| Perspective | What ATF-PY provides | Evidence |
|---|---|---|
| Application | Catalog and five checkout paths | The same six identities |
| Runtime | One UI contract for two engines | Explicit session ownership |
| Reporting | Original Extent and pytest verdict | Reconciliation after closure |

## Evidence flow

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: How a Shop case produces evidence
    accDescr: The case supplies expectations and the browser supplies observations. Validation records the evidence in Extent.
    Shop["Shop case"] -->|drives| UI["Browser"]
    Shop -->|expectations| Checks["Validation"]
    UI -->|observations| Checks
    Checks -->|records| Extent["Extent HTML"]
```

<details>
<summary><strong>Legend — ownership and evidence</strong></summary>

- The Shop case supplies expected values. The browser supplies observed state.
- Validation records comparisons and captures in Extent.
- pytest supplies the native verdict. The receipt ties its phases to the report inventory.

</details>


<details>
<summary><strong>References — sources</strong></summary>

[pytest adapter](src/atf_py/pytest_adapter.py) · [Shop scenario owner](src/atf_py/shop/__init__.py)

</details>

## Technology stack

<details>
<summary><strong>Technology stack — runtime, reporting and verification</strong></summary>

| Technology | Role |
|---|---|
| Python 3.13 and uv | Installable package and locked dependencies |
| pytest | Selection, phases and native verdict |
| Playwright · Selenium | Desktop Chromium and Chrome |
| Java 21 · Maven · [Reporting publication](lib/README.md) | Local bridge and auditable HTML |
| Governance Kit g19 and Ruff | Documentation and Python quality rules |
| LangGraph and SQLite | Optional review checkpoint and resume |

</details>

## Module ownership

| Component | Responsibility | Source |
|---|---|---|
| Core and API | Configuration, deadlines and passive traffic | [Core](src/atf_py/core.py), [API](src/atf_py/api.py) |
| UI and engines | Shared actions, two native sessions | [UI](docs/architecture/UI.md) |
| Shop and contracts | Six cases, arithmetic and invoice correlation | [Shop](docs/PracticeShop.md) |
| pytest and Extent | Lifecycle, verdict and HTML | [Reporting](docs/Reporting.md) |
| RAG and governance | Git citations, rules and reconciliation | [RAG](docs/RAG.md), [Governance](docs/governance/README.md) |

## Getting started and reading routes

<details>
<summary><strong>Install and run default checks</strong></summary>

```powershell
uv sync --locked
mvn -B -ntp -f bridges/reporting/pom.xml validate
mvn -B -ntp -f bridges/reporting/pom.xml package
mvn -B -ntp -f bridges/governance/pom.xml clean package
uv run --locked pytest
```

</details>

Use the testing strategy to choose a selection. The evidence catalog links to the original results for both engines.

[Documentation map](docs/README.md) · [Testing strategy](docs/testing/ATF_TestingStrategy.md) · [Evidence catalog](artifacts/reports/README.md)
