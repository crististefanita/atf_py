# Raportare și audit

| Fișier | Proprietar | Ce păstrează |
|---|---|---|
| `extent-report.html` | Publicatorul Extent j31 | Pași, comparații, capturi și rezultat. |
| `audit.json` | Puntea Java | Inventarul cazurilor și amprenta HTML. |
| `native.json` | pytest | Identități, faze și codul de ieșire nativ. |

Rularea nouă își rezervă directorul `<motor>-<UUID>`. Catalogul poate păstra o copie verificată sub numele stabil al motorului.

Java inspectează HTML-ul original după închidere. Python reconciliază verdictul cu fazele pytest, identitățile și amprentele fișierelor.

Când două capturi au octeți identici, Extent inserează prima la punctul de control inițial. Auditul păstrează fiecare captură, iar inspectorul verifică ordinea imaginilor inserate.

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
