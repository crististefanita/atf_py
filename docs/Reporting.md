# Raportare și audit

| Fișier | Proprietar | Ce păstrează |
|---|---|---|
| `extent-report.html` | Publicatorul Extent j31 | Pași, comparații, capturi și rezultat. |
| `audit.json` | Puntea Java | Inventarul cazurilor și amprenta HTML. |
| `native.json` | pytest | Identități, faze și codul de ieșire nativ. |

Rularea nouă își rezervă directorul `<motor>-<UUID>`. Catalogul poate păstra o copie verificată sub numele stabil al motorului.

Java inspectează HTML-ul original după închidere. Python reconciliază verdictul cu fazele pytest, identitățile și amprentele fișierelor.

Când două capturi au octeți identici, Extent inserează prima la punctul de control inițial. Auditul păstrează fiecare captură, iar inspectorul verifică ordinea imaginilor inserate.

## Închiderea transportului

Puntea de raportare transmite cereri și răspunsuri pe linii JSON. O depășire a termenului sau un răspuns invalid oprește puntea.

Închiderea eliberează cele două canale de protocol și canalul de diagnoză chiar dacă un fir depășește timpul de așteptare.

Eroarea inițială a operației rămâne vizibilă. Problemele de cleanup apar ca note.

Cititorul golește stderr și consemnează numărul de octeți, ca ieșirea procesului să nu blocheze publicarea sau să expună datele raportului în mesajul de eroare.

## Paritate Shop offline

Testul de paritate confruntă cele șase identități native Shop, ordinea pașilor, căile și stările API, comparațiile business și prezența capturilor.

Verifică legăturile dintre identificatorii generați și factură în fiecare rulare.

Inventarul surselor și dimensiunea zonei vizibile trebuie să coincidă între motoare. Verificarea citește recipisele native, auditurile și amprentele HTML publicate pentru cohorta Shop existentă.

[Testele de componentă ale transportului](../tests/test_extent_transport.py) · [Testul de paritate Shop](../tests/governance/test_shop_report_parity.py)

## Perimetrul verificării

| Mod | Întrebare | Criterii |
|---|---|---|
| Dovezi păstrate | Dovezile publicate sunt intacte? | Confruntă fazele pytest, identitățile cazurilor, auditul și HTML-ul original. |
| Sursa curentă | Dovezile califică acest checkout? | Aplică aceleași verificări și cere potrivirea exactă a căilor și amprentelor SHA-256 consemnate. |

Commitul producător identifică execuția originală. Verificatorul este checkout-ul din care rulează auditul. Catalogul consemnează producătorul separat de fișierele păstrate.

Inventarul acoperă codul și testele Python, dependențele, proprietățile și punțile Java. O diferență între intrări produce `REPORT-SOURCE`. Pentru raportul istoric, folosește modul pentru dovezi păstrate.

<details>
<summary><strong>Verificarea unei publicări</strong></summary>

```powershell
uv run --locked python -m atf_py.governance reports path/to/run
uv run --locked python -m atf_py.governance reports --current-source path/to/run
```

</details>

[Catalogul de rapoarte](../artifacts/reports/README.md) · [Amprentele publicațiilor](../lib/publications.json)
