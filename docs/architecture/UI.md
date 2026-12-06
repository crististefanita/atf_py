# Catalogul UI

Cazul folosește contractul `Ui`. Adaptorul alege furnizorul înainte să pornească browserul. Apelurile SDK rămân în furnizor.

## Un contract, două motoare

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Un contract UI pentru ambele motoare
    accDescr: Testul apelează Ui, care deleagă operațiile de browser către Playwright sau Selenium.
    Case["Caz de test"] -->|folosește| Ui["Ui"]
    Ui -->|apelează| Browser["Browser"]
    Browser -->|poate folosi| Pw["Playwright"]
    Browser -->|poate folosi| Se["Selenium"]
```

<details>
<summary><strong>Legendă — granițele furnizorului</strong></summary>

- Playwright deschide un context Chromium izolat.
- Selenium pornește un driver Chrome și ajustează fereastra la dimensiunile configurate pentru zona vizibilă.
- Cazul stabilește locatorii și valorile așteptate. Furnizorul returnează observațiile.

</details>


<details>
<summary><strong>Referințe — contract și furnizori</strong></summary>

[Contract UI](../../src/atf_py/ui.py) · [Playwright](../../src/atf_py/playwright.py) · [Selenium](../../src/atf_py/selenium.py)

</details>

| Scop | Contract | Comportament |
|---|---|---|
| Navigare | `open(url)` | Validează adresa HTTP(S) înainte de navigare. |
| Interacțiune | `click`, `fill`, `select` | Locatori CSS sau `xpath=`. Jurnalul păstrează doar eticheta acțiunii și locatorul. |
| Observare | `observe`, `wait` | Citește starea DOM și o verifică repetat până la îndeplinirea condiției sau expirarea termenului. |
| Punct de control | `validate` | Consemnează comparații explicite și o captură. Acceptă și comparații pe trafic. |
| Trafic | `ui.browser.capture_traffic`, `traffic_marker`, `traffic_since` | Admite cereri originale din originea selectată și folosește un marcaj pentru a selecta observațiile recente. |

## Exemplu din testul furnizorului

Testul de componentă existent furnizează `component_url`, iar cazul auditat furnizează `ui`. Fragmentul arată verificarea DOM. Testul integral verifică și codul HTTP, răspunsul și mascarea datelor sensibile.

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
<summary><strong>Rulează testul de componentă existent pe oricare motor</strong></summary>

```powershell
uv run --locked pytest --browser --engine playwright tests/browser/test_provider.py::test_real_provider_contract
uv run --locked pytest --browser --engine selenium tests/browser/test_provider.py::test_real_provider_contract
```

</details>

[Testul integral de componentă](../../tests/browser/test_provider.py) · [Configurația browserului](Configuration.md)
