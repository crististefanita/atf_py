# Revizie cu citări Git

O revizie răspunde la o întrebare folosind surse din Git și o rulare pytest cu raport Extent verificat. pytest furnizează verdictul nativ.

## De unde provin dovezile reviziei

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Sursele reviziei RAG
    accDescr: Git furnizează citările. Rapoartele originale pytest și Extent furnizează dovezile și verdictul nativ.
    Git["Commit Git"] -->|ordonează liniile relevante| Citations["Citări"]
    Files["Rapoarte originale"] -->|reconciliază rularea| Audit["Audit nativ"]
    Citations -->|furnizează surse| Review["Revizie JSON"]
    Audit -->|furnizează verdictul| Review
```

<details>
<summary><strong>Legendă — surse și dovezi</strong></summary>

- O citare conține commitul Git, calea, linia și fragmentul citat.
- `native.json`, `audit.json` și `extent-report.html` trebuie să fie în același director.
- Revizia leagă amprentele fișierelor, motorul și ID-ul rulării de verdictul nativ pytest.

</details>


<details>
<summary><strong>Referințe — implementare și dovezi publicate</strong></summary>

[Fluxul RAG](../src/atf_py/rag.py) · [Verificator nativ](../src/atf_py/governance.py) · [Catalogul rapoartelor](../artifacts/reports/README.md)

</details>

| Etapă | Contract |
|---|---|
| Căutare | Ordonează liniile relevante din obiectele Git admise la HEAD. Caută în `src`, `tests`, `docs`, `config`, `README.md` și `pyproject.toml`. |
| Admitere | Copiază temporar cele trei fișiere din proiect. Verifică dependențele publicate, identitățile, fazele și amprentele. Puntea Java inspectează HTML-ul original. |
| Captură | Consemnează commitul reviziei, citările, amprentele și verdictul nativ. Respinge schimbările de Git HEAD sau dovezi în timpul capturii. |
| Reluare | Reverifică amprentele, reface revizia și cere ca rezultatul complet să coincidă. La `RAG-REPLAY`, restaurează intrările capturate. |

Commitul reviziei identifică sursa citată. Catalogul indică producătorul rulării păstrate. Pentru calificarea checkoutului curent, folosește modul pentru sursa curentă din verificatorul de raportare.

## Model de integrare cu LangGraph

ATF-PY oferă comenzi native de captură și reluare. Contractul de mai jos arată cum le poate orchestra un flux extern opțional în LangGraph.

| Pas | Contract |
|---|---|
| Captură | Rulează comanda nativă cu o întrebare și recipisa pytest originală. Păstrează revizia JSON împreună cu commitul revizuit. |
| Punct de reluare | Păstrează revizia JSON originală și setul de rapoarte asociat pentru același checkout al proiectului. |
| Reluare | Rulează verificarea nativă înainte de a folosi o citare sau verdictul. Trimite erorile de reluare la revizie umană. |
| Prezentare | Explică rezultatul pe baza citărilor verificate și a verdictului nativ. Identifică dovezile istorice prin commitul producător. |

<details>
<summary><strong>Captură și reluare cu puntea de raportare construită</strong></summary>

```powershell
New-Item -ItemType Directory -Force target | Out-Null
uv run --locked python -m atf_py.rag --capture "invoice comparison" artifacts/reports/shop/playwright/native.json | Set-Content -Encoding ascii target/rag-review.json
uv run --locked python -m atf_py.rag --replay target/rag-review.json
```

</details>

[Perimetrul verificării](Reporting.md) · [Proba RAG de componentă](../tests/governance/rag_extent_proof.py)
