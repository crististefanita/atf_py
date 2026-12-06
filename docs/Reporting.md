# Raportare și audit

| Fișier | Proprietar | Ce păstrează |
|---|---|---|
| `extent-report.html` | Publicatorul Extent j31 | Pași, comparații, capturi și rezultat. |
| `audit.json` | Puntea Java | Inventarul cazurilor și amprenta HTML. |
| `native.json` | pytest | Identități, faze și codul de ieșire nativ. |

Rularea nouă își rezervă directorul `<motor>-<UUID>`. Catalogul poate păstra o copie verificată sub numele stabil al motorului.

Java inspectează HTML-ul original după închidere. Python reconciliază verdictul cu fazele pytest, identitățile și amprentele fișierelor.

Folosește verificarea surselor când califici o publicare pentru checkout-ul curent. Recipisa nativă păstrează amprentele adaptorului, testelor, configurației și punților.

<details>
<summary><strong>Verificarea unei publicări</strong></summary>

```powershell
uv run --locked python -m atf_py.governance reports path/to/run
uv run --locked python -m atf_py.governance reports --current-source path/to/run
```

</details>

[Catalogul de rapoarte](../artifacts/reports/README.md) · [Amprentele publicațiilor](../lib/publications.json)
