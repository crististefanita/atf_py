# Catalogul UI

Un caz folosește tipul Ui. La pornire, adaptorul selectează un provider; API-urile browserelor rămân în modulele lor.

| Scop | Contract | Interpretare |
|---|---|---|
| Navigare | `open(url)` | URL HTTP(S) verificat înainte de deschidere. |
| Interacțiune | `click`, `fill`, `select` | CSS sau XPath. Valorile introduse lipsesc din jurnalul acțiunilor. |
| Citire | `observe`, `wait` | Stare DOM explicită și așteptare cu termen. |
| Validare | `validate` | Valori așteptate și observate, plus captura viewportului. |
| Trafic | `capture_traffic`, `traffic_since` | Cereri originale, delimitate prin marcaj. |

## Un exemplu comun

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

Playwright alocă un context Chromium izolat. Selenium alocă un driver Chrome și ajustează dimensiunea ferestrei după viewport.

[Playwright](../../src/atf_py/playwright.py) · [Selenium](../../src/atf_py/selenium.py) · [Proba de componentă](../../tests/browser/test_provider.py)
