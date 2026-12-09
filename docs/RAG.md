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

[Fluxul RAG](../src/atf_py/rag/__init__.py) · [Verificator nativ](../src/atf_py/governance/__init__.py) · [Catalogul rapoartelor](../artifacts/reports/README.md)

</details>

| Etapă | Contract |
|---|---|
| Căutare | Ordonează liniile relevante din obiectele Git admise la HEAD. Caută în `src`, `tests`, `docs`, `config`, `README.md` și `pyproject.toml`. |
| Admitere | Copiază temporar cele trei fișiere din proiect. Verifică dependențele publicate, identitățile, fazele și amprentele. Puntea Java inspectează HTML-ul original. |
| Captură | Consemnează commitul reviziei, citările, amprentele și verdictul nativ. Respinge schimbările de Git HEAD sau dovezi în timpul capturii. |
| Reluare | Reverifică amprentele, reface revizia și cere ca rezultatul complet să coincidă. La `RAG-REPLAY`, restaurează intrările capturate. |

Commitul reviziei identifică sursa citată. Catalogul indică producătorul rulării păstrate. Pentru calificarea checkoutului curent, folosește modul pentru sursa curentă din verificatorul de raportare.

## Pilotul LangGraph

Pilotul opțional se oprește după recuperarea citărilor Git. Un checkpoint SQLite permite unui proces nou să reia revizia și să verifice dovezile originale pytest și Extent.

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Checkpoint și revizie nativă
    accDescr: Citările sunt salvate înaintea verificării. La reluare se verifică intrările fixate, iar verdictul nativ duce la revizie sau refuz.
    Cite["Citări"] -->|salvează| Checkpoint["SQLite"]
    Checkpoint -->|reia| Verify["Verificare nativă"]
    Verify -->|reușită| Review["Revizie umană"]
    Verify -->|eșec| Refusal["Refuz"]
```

<details>
<summary><strong>Legendă — checkpoint și verdict</strong></summary>

- Checkpointul fixează commitul, întrebarea, căile rapoartelor, cele trei amprente și amprenta verificatorului.
- Pilotul fixează și calea rezolvată a lansatorului Java, împreună cu amprenta SHA-256.
- Verificatorul folosește fazele și codul de ieșire pytest și inspectează HTML-ul Extent original.
- `HUMAN_REVIEW` cere decizia unui operator. Verdictul are domeniul `CAPTURED_EVIDENCE_ONLY`.

</details>


<details>
<summary><strong>Referințe — graf și dovezi</strong></summary>

[Implementarea pilotului](../src/atf_py/rag_pilot.py) · [Proba de componentă](../tests/governance/rag_pilot_proof.py) · [Persistență LangGraph](https://docs.langchain.com/oss/python/langgraph/persistence)

</details>

| Pas | Rezultat |
|---|---|
| Pauză | Folosește un fișier SQLite nou, în afara checkoutului. Graful salvează citările și întoarce `PAUSED`, cu `verify` ca pas următor. |
| Reluare | Furnizează aceeași întrebare și recipisă. Pilotul verifică lansatorul Java selectat prin PATH și folosește calea absolută fixată pentru a inspecta Extent. |
| Reîncercare | Reia același checkpoint pentru a reconfirma intrările și a repeta verificarea nativă. |
| Refuz | O rulare verificată cu verdict de eșec întoarce `NATIVE_REFUSAL` și codul 1. Intrările schimbate sau checkpointul invalid întorc codul 2 și o indicație de remediere. |

Folosește un checkpoint creat de rularea ta. La `PILOT-INPUT-CHANGED`, restaurează intrările fixate sau pornește o nouă revizie. Păstrează cele trei fișiere originale împreună.

Schimbarea căii sau a octeților lansatorului produce `PILOT-INPUT-CHANGED`. Pentru un checkpoint versiunea 1, pornește o nouă pauză într-un alt fișier pentru a înregistra lansatorul.

<details>
<summary><strong>Construiește puntea de raportare, apoi pune revizia pe pauză și reia-o</strong></summary>

```powershell
mvn -B -ntp -f bridges/reporting/pom.xml validate
mvn -B -ntp -f bridges/reporting/pom.xml package
uv sync --locked --extra pilot
$reviewDir = (Resolve-Path '<existing-external-directory>').Path
$checkpoint = Join-Path $reviewDir 'shop-review.sqlite'
$review = @('--checkpoint', $checkpoint, '--receipt', 'artifacts/reports/shop/playwright/native.json', '--query', 'invoice comparison')
uv run --locked --extra pilot python -m atf_py.rag_pilot pause @review
uv run --locked --extra pilot python -m atf_py.rag_pilot resume @review
uv run --locked --extra pilot pytest -q tests/governance/rag_pilot_proof.py
```

</details>

<details>
<summary><strong>Captură și reluare cu puntea de raportare construită</strong></summary>

```powershell
New-Item -ItemType Directory -Force target | Out-Null
uv run --locked python -m atf_py.rag --capture "invoice comparison" artifacts/reports/shop/playwright/native.json | Set-Content -Encoding ascii target/rag-review.json
uv run --locked python -m atf_py.rag --replay target/rag-review.json
```

</details>

[Perimetrul verificării](Reporting.md) · [Proba RAG de componentă](../tests/governance/rag_extent_proof.py)
