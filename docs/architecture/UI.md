# UI catalog

A case uses the `Ui` contract. The adapter selects a provider before browser startup. SDK calls stay in the provider.

## One contract, two engines

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: One UI contract across browser engines
    accDescr: The test calls Ui, which delegates browser operations to either Playwright or Selenium.
    Case["Test case"] -->|uses| Ui["Ui"]
    Ui -->|delegates to| Browser["Browser"]
    Browser -->|can use| Pw["Playwright"]
    Browser -->|can use| Se["Selenium"]
```

<details>
<summary><strong>Legend — provider boundaries</strong></summary>

- Playwright opens an isolated Chromium context.
- Selenium starts a Chrome driver and adjusts the window to the configured viewport.
- The case owns locators and expected values. The provider returns observations.

</details>


<details>
<summary><strong>References — contract and providers</strong></summary>

[UI contract](../../src/atf_py/ui.py) · [Playwright](../../src/atf_py/playwright.py) · [Selenium](../../src/atf_py/selenium.py)

</details>

| Purpose | Contract | Behavior |
|---|---|---|
| Navigation | `open(url)` | Validates the HTTP(S) URL before navigation. |
| Interaction | `click`, `fill`, `select` | CSS or `xpath=` locators. The action record keeps only the action label and locator. |
| Observation | `observe`, `wait` | Reads DOM state and polls until the predicate succeeds or the wait expires. |
| Checkpoint | `validate` | Records explicit comparisons and a screenshot. It also accepts network comparisons. |
| Traffic | `ui.browser.capture_traffic`, `traffic_marker`, `traffic_since` | Admits original requests from the selected origin and uses a marker to select recent observations. |

## Example from the provider test

The existing component test supplies `component_url` and the audited case supplies `ui`. The excerpt shows the DOM check. The full test also verifies the status, response and sensitive-field masking.

```python
from atf_py.core import compare

ui.open(component_url)
ui.fill("Enter the component value", "#input", "ATF")
ui.select("Choose the second option", "#selector", "Second")
ui.click("Read the component result", "#action")
result = ui.wait(
    "Component result settles", lambda: ui.observe("#result"), lambda value: bool(value.text)
)
ui.validate(
    "Component reports the chosen value",
    [compare("UI result", "ATF / Second / confirmed", result.text)],
)
```

<details>
<summary><strong>Run the existing component test on either engine</strong></summary>

```powershell
uv run --locked pytest --browser --engine playwright tests/browser/test_provider.py::test_real_provider_contract
uv run --locked pytest --browser --engine selenium tests/browser/test_provider.py::test_real_provider_contract
```

</details>

[Complete component test](../../tests/browser/test_provider.py) · [Browser configuration](Configuration.md)
