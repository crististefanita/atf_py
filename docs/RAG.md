# Revizie cu citări Git

Revizia leagă sursele Git citate de o rulare originală pytest și Extent. pytest furnizează verdictul. Verificatorul de raportare confirmă că dovezile aparțin aceleiași rulări.

| Etapă | Contract |
|---|---|
| Sursă | Caută în fișierele urmărite la commitul reviziei. Păstrează calea, linia și fragmentul. |
| Dovezi | Citește `native.json`, `audit.json` și `extent-report.html` din același director. |
| Admitere | Confruntă fazele native, cazurile, motorul, ID-ul rulării și amprentele fișierelor. Inspectează Extent prin verificatorul Java. |
| Reluare | Reverifică cele trei amprente, raportul și sursa Git citată. Oprește reluarea când o intrare se schimbă. |

Revizia consemnează motorul, ID-ul rulării și fiecare amprentă. Commitul ei identifică sursa revizuită. Catalogul indică separat commitul producător pentru fiecare rulare istorică.

Recapturează reviziile care conțin doar recipisa, folosind directorul complet. Ghidul de raportare explică verificarea dovezilor față de sursa curentă.

<details>
<summary><strong>Captură și reluare cu puntea de raportare construită</strong></summary>

```powershell
New-Item -ItemType Directory -Force target | Out-Null
uv run --locked python -m atf_py.rag --capture "invoice comparison" artifacts/reports/shop/playwright/native.json | Set-Content -Encoding ascii target/rag-review.json
uv run --locked python -m atf_py.rag --replay target/rag-review.json
```

</details>

[Catalogul rapoartelor](../artifacts/reports/README.md) · [Perimetrul verificării](Reporting.md) · [Proba RAG de componentă](../tests/governance/rag_extent_proof.py)
