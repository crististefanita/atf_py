# Guvernanță

| Control | Regulă | Remediere |
|---|---|---|
| Documentație | Linkuri locale, tabele compacte și legende | Mută comenzile în secțiuni colapsate și susține schemele cu surse. |
| Ediții | Aceleași documente, structură și linkuri | Tradu explicațiile și păstrează conținutul executabil. |
| Calitate Python | Ruff și teste native | Rezolvă cauza, apoi repetă selecția relevantă. |
| Publicare | Binare și artefacte legate de amprente | Reia publicarea din octeții originali. |

Scrie codul, comentariile, mesajele de test și numele tehnice în engleză. În română se traduc documentele, inclusiv legendele, explicațiile și instrucțiunile de remediere.

Un caz de testare are o intenție și așteptări independente. Un verdict negativ păstrează valorile care explică problema.

<details>
<summary><strong>Comenzi de verificare</strong></summary>

```powershell
uv run --locked ruff check --config config/ruff.toml
uv run --locked ruff format --check --config config/ruff.toml
uv run --locked python -m atf_py.governance docs
uv run --locked python -m atf_py.governance docs --english path/to/english
```

</details>

[Biblioteci reutilizate](../../lib/README.md) · [Feedback](../feedback/README.md)
