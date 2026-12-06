# UI catalog

A case uses the Ui type. At startup the adapter selects a provider; browser SDK calls stay in their respective modules.

| Purpose | Contract | Interpretation |
|---|---|---|
| Navigation | `open(url)` | HTTP(S) URL validated before opening. |
| Interaction | `click`, `fill`, `select` | CSS or XPath. Entered values stay out of action records. |
| Read | `observe`, `wait` | Explicit DOM state and a bounded wait. |
| Validation | `validate` | Expected and observed values plus viewport capture. |
| Traffic | `capture_traffic`, `traffic_since` | Original requests fenced by a marker. |

## One common example

```python
from atf_py.core import compare

ui.fill("Enter catalog query", "#search-query", "Combination Pliers")
ui.click("Submit product search", "[data-test='search-submit']")
product = ui.wait(
    "Configured product appears",
    lambda: ui.observe("a[data-test^='product-']"),
    lambda observation: observation.visible,
)
ui.validate(
    "Catalog query returns a product", [compare("Catalog result is visible", True, product.visible)]
)
```

Playwright allocates an isolated Chromium context. Selenium allocates a Chrome driver and adjusts the window against the desired viewport.

[Playwright](../../src/atf_py/playwright.py) · [Selenium](../../src/atf_py/selenium.py) · [Component check](../../tests/browser/test_provider.py)
