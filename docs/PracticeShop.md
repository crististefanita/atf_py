# Practice Shop contract

| Identity | Experience | Main verdict |
|---|---|---|
| `CatalogUiIT` | First product in the catalog | Name and route remain consistent. |
| `ShopPurchaseUiIT` | Guest purchase, UI and API | One order, exact total and correlated invoice. |
| `ShopUiOnlyPurchaseUiIT` | Guest purchase, UI evidence | UI comparisons across checkpoints. |
| `ShopSingleFlowUiIT` | Guest purchase, consolidated flow | One consolidated UI checkpoint. |
| `ShopNewAccountUiIT` | Registration and purchase | Active session and correlated order. |
| `ShopAuthenticatedUiIT` | Existing account and purchase | Known identity and correlated order. |

Payment is a demo operation. The unit price observed before adding and the configured quantity determine the independent total. UI+API paths check the mutation and invoice from the same session.

UI evidence paths can use traffic for synchronization. The existing account is prepared separately and stays local.

Search preserves an explicit empty JSON query. The amount follows the dollar sign directly. Orders require a nonblank JSON string ID. [pytest contract checks](../tests/test_contracts.py)

Set `ATF_SHOP_PRODUCT_NAME` to the exact name of an in-stock purchase product before qualification. Keep that product and quantity for both engines and record the selected identity with the original results.

The product heading and ECO badge are read separately. The name comparison remains exact and the selected route and API identity are still checked.

[Cases and steps](../src/atf_py/shop/__init__.py) · [Application comparisons](../src/atf_py/shop/contracts.py)
