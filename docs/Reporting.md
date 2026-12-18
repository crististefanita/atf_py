# Raportare și audit

| Fișier | Proprietar | Ce păstrează |
|---|---|---|
| `extent-report.html` | Publicatorul Extent selectat | Pași, comparații, capturi și rezultat. |
| `audit.json` | Puntea Java | Inventarul cazurilor și amprenta HTML. |
| `native.json` | pytest | Identități, faze și codul de ieșire nativ. |
| `lifecycle.json` | Adaptorul pytest | Durate monotone pentru achiziție, pregătire și eliberare per invocare și pentru deschiderea și închiderea raportului. |

Rularea nouă își rezervă directorul `<motor>-<UUID>`. Catalogul poate păstra o copie verificată sub numele stabil al motorului.

Java inspectează HTML-ul original după închidere. Python reconciliază verdictul cu fazele pytest, identitățile și amprentele fișierelor. Dovada nativă include SHA-256 pentru fișierul de măsurători la rulările noi.

Când două capturi au octeți identici, Extent inserează prima la punctul de control inițial. Auditul păstrează fiecare captură, iar inspectorul verifică ordinea imaginilor inserate.

Fișierul de măsurători separă închiderea Selenium WebDriver de curățarea profilului. Playwright eliberează contextul, browserul și runtime-ul în această ordine. Prima eroare stabilește verdictul, iar erorile ulterioare apar ca note cu faza lor. Limita UI configurată se aplică pornirii browserului și acțiunilor din pagină.

Pentru un `browser-close` lent, reia [proba cu browser local](testing/README.md) cu `DEBUG=pw:browser`. Compară cererea de închidere, evenimentul de ieșire a procesului raportat de driver și sfârșitul curățării directoarelor temporare. Fișierul de măsurători arată apelul lent, iar urma arată unde a așteptat acel apel.

Selenium închide sesiunea prin comanda W3C, confirmă oprirea driverului local și apoi curăță profilul temporar. Pytest păstrează eroarea de închidere și consemnează orice eroare suplimentară de curățare.

Fiecare fază consemnează durata și rezultatul. Rulările arhivate păstrează durata totală a eliberării.

## Închiderea transportului

| Situație | Comportamentul transportului |
|---|---|
| Termen depășit sau răspuns de protocol invalid | Oprește puntea care comunică pe linii JSON și păstrează eroarea inițială. |
| Închidere | Închide ambele canale de protocol și stderr chiar dacă un fir depășește timpul de așteptare. Problemele de eliberare apar ca note. |
| Diagnosticarea subprocessului | Golește stderr și consemnează numărul de octeți. |

## Paritate Shop offline

Cu două directoare Shop, `reports --shop` admite sursa și rezultatul fiecărei rulări, apoi compară cazurile, checkpointurile și dovezile API în ordine. Identitățile generate sunt verificate în rularea care le-a produs.

```powershell
uv run --locked python -m atf_py.governance reports --shop --current-source path/to/playwright path/to/selenium
```

Fișa versiunii 3 cere proprietatea `atf.report.runId` din XML la admiterea în catalog. Verificarea respinge XML-ul unei alte rulări chiar dacă selecția și verdictele coincid.

[Testele de componentă ale transportului](../tests/test_extent_transport.py) · [Testul de paritate Shop](../tests/governance/test_shop_report_parity.py)

## Perimetrul verificării

| Mod | Întrebare | Criterii |
|---|---|---|
| Dovezi păstrate | Dovezile publicate sunt intacte? | Confruntă fazele pytest, identitățile cazurilor, auditul și HTML-ul original. |
| Selecția Shop | Rularea conține toată selecția Shop? | Adaugă `--shop` pentru a cere verdict de reușită și eliberarea browserului pentru toate cele șase identități din fiecare rulare. |
| Sursa curentă | Dovezile califică acest checkout? | Adaugă `--current-source` pentru a cere căile și amprentele SHA-256 exacte din fișa rulării. |

Commitul producător identifică execuția originală. Verificatorul este checkout-ul din care rulează auditul. Catalogul consemnează producătorul separat de fișierele păstrate.

Pytest captează sursele din commit înainte de colectare și le reverifică după închiderea raportului. Fișa rulării leagă sursele, lockfile-ul, testele selectate, publicațiile fixate și puntea compilată.

`--current-source` cere dovada nouă și aplică verificările Git și SHA-256 folosite de J8. Arhivele existente rămân verificabile în modul pentru dovezi păstrate. [Profilul de sursă](../config/execution-owners.json)

Pentru Toolshop izolat, setează `ATF_APP_BASE_URL`, `ATF_SHOP_API_URL` și `ATF_SHOP_ACCOUNT_FILE`. Folosește câte un fișier `config/*.local.properties` pentru contul fiecărei rulări.

Pentru a verifica sursa unei rulări arhivate, folosește commitul producător din manifest și reconstruiește artefactele de execuție declarate. Păstrează raportul sub identificatorul de rulare consemnat.

`uv run --locked python -m atf_py.governance catalog <dosar>` verifică inventarul, amprentele SHA-256, sursa și eliberarea browserului. Apoi confruntă XML-ul pytest cu dovada nativă și cu Extent.

Suita de guvernanță compară dovezile funcționale dintre motoare. O sesiune auditată poate reuși dacă fiecare test selectat a intrat în runner.

Pe Windows, Selenium reîncearcă în limita de curățare când profilul este blocat temporar. Celelalte erori de permisiune sunt raportate imediat.

Aplicația termină căutările după codul poștal înainte ca scenariul să completeze strada, orașul și regiunea configurate. Ambele motoare aplică aceleași comparații ale câmpurilor și aceleași reguli de evidență.

<details>
<summary><strong>Verificarea unei publicări</strong></summary>

```powershell
uv run --locked python -m atf_py.governance reports path/to/run
uv run --locked python -m atf_py.governance reports --current-source path/to/run
```

</details>

[Catalogul de rapoarte](../artifacts/reports/README.md) · [Amprentele publicațiilor](../lib/publications.json) · [Revizie RAG](RAG.md)
