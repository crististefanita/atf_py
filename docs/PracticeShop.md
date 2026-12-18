# Contractul Practice Shop

| Identitate | Experiență | Verdict principal |
|---|---|---|
| `CatalogUiIT` | Primul produs din catalog | Numele și ruta se păstrează. |
| `ShopPurchaseUiIT` | Achiziție ca invitat, UI și API | O comandă, total exact și factură corelată. |
| `ShopUiOnlyPurchaseUiIT` | Achiziție ca invitat, dovezi UI | Comparații UI pe puncte de control. |
| `ShopSingleFlowUiIT` | Achiziție ca invitat, flux consolidat | Un singur punct de control UI. |
| `ShopNewAccountUiIT` | Înregistrare și achiziție | Sesiune activă și comandă corelată. |
| `ShopAuthenticatedUiIT` | Cont existent și achiziție | Identitate cunoscută și comandă corelată. |

Plata este demo. Prețul unitar observat înainte de adăugare și cantitatea configurată determină totalul independent. Pe traseele UI+API verificăm mutația și factura din aceeași sesiune.

Traseele cu dovezi exclusiv UI pot folosi trafic pentru sincronizare. Contul existent se pregătește separat și rămâne local.

Căutarea păstrează un termen JSON explicit gol. Suma urmează imediat după semnul dolarului. Comanda cere un ID textual nevid. [Probele de contract pytest](../tests/test_contracts.py)

Setează `ATF_SHOP_PRODUCT_NAME` la numele exact al unui produs în stoc înainte de calificare. Păstrează produsul și cantitatea pe ambele motoare și consemnează identitatea în dovada rulării.

Titlul produsului și eticheta ECO sunt citite separat. Numele rămâne o comparație exactă, iar ruta și identitatea din API se verifică în continuare.

[Cazuri și pași](../src/atf_py/shop/__init__.py) · [Comparații de aplicație](../src/atf_py/shop/contracts.py)
