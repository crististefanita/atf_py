# Guvernanță

| Control | Regulă | Remediere |
|---|---|---|
| Documentație | Linkuri locale, tabele compacte și legende | Mută comenzile în secțiuni colapsate și susține schemele cu surse. |
| Ediții | Aceleași documente, structură și linkuri | Tradu explicațiile și păstrează conținutul executabil. |
| Calitate Python | Ruff și teste native | Rezolvă cauza, apoi repetă selecția relevantă. |
| Publicare | Binare și artefacte legate de amprente | Reia publicarea din octeții originali. |
| Modificări protejate ale testelor | Domeniu Git și recipise pytest originale | Actualizează controlul din feedback, apoi înregistrează recipisele de acceptare și respingere. |

Scrie codul, comentariile, mesajele de test și numele tehnice în engleză. În română se traduc documentele, inclusiv legendele, explicațiile și instrucțiunile de remediere.

Un caz de testare are o intenție și așteptări independente. Un verdict negativ păstrează valorile care explică problema.

Comanda de documentație aplică pragul J0 de opt fișiere Python pe director. Fiecare grup Markdown are un index și cel mult opt intrări directe.

## Reguli de documentație și remedieri

| Semnal | Indicație pentru autor |
|---|---|
| Un paragraf amestecă decizii | Păstrează o decizie per paragraf și cel mult 224 de caractere vizibile. Folosește o listă pentru o succesiune sau un tabel pentru o comparație. |
| Un tabel se parcurge greu | Folosește între două și patru coloane. Dă fiecărei coloane un singur rol și mută instrucțiunile lungi într-o secțiune dedicată. |
| O diagramă se urmărește greu | Folosește profilul Mermaid compact cu `flowchart LR`. Arată cel puțin trei noduri și două tranziții. Prima diagramă din README are cel mult șase noduri și cinci etape. |
| O diagramă duce lipsă de context | Pune imediat sub ea o legendă colapsată cu două până la cinci puncte. Grupează sursele într-o secțiune colapsată separată. |
| Comenzile întrerup explicația | Pune comenzile de execuție într-o secțiune colapsată. Lasă vizibilă o explicație scurtă despre când se rulează. |

[Profilul de documentație](../../bridges/governance/src/main/java/com/atf/governance/bridge/DocumentationProfile.java) · [Exemplul de arhitectură](../architecture/Architecture.md)

<a id="protected-test-changes"></a>

## Modificări protejate ale testelor

[Căile protejate](../../config/test-change-paths.txt) acoperă configurația pytest și testele. Controlul comun le verifică față de o bază Git imuabilă.

[Puntea ATF-PY](../../bridges/governance/src/main/java/com/atf/governance/bridge/TestChangeAudit.java) verifică biblioteca fixată și transmite codul de ieșire. Proba nativă verifică acceptarea pe stdout și respingerea pe stderr cu codul 1.

- Păstrează XML-ul original pentru același caz și aceeași amprentă pregătită.
- Rulează cu controlul activ pentru a dovedi acceptarea. Scoate-l și verifică dacă respingerea numește o cale protejată.
- Pune amprenta SHA-256 în [registrul verificat](ATF_Test_Changes_Baseline.md).

Setează `$base` la commitul revizuit și `$control` la ID-ul din feedback. Folosește căi absolute în afara copiei de lucru pentru arhivă, domeniu și ambele fișiere XML.

<details>
<summary><strong>Comenzi de verificare</strong></summary>

```powershell
uv run --locked ruff check --config config/ruff.toml
uv run --locked ruff format --check --config config/ruff.toml
uv run --locked python -m atf_py.governance docs
uv run --locked python -m atf_py.governance docs --english path/to/english
```

</details>

<details>
<summary><strong>Comenzi pentru revizia modificărilor protejate</strong></summary>

```powershell
$env:ATF_CHANGE_BASE = $base
$env:ATF_CHANGE_ARCHIVE = $archive
uv run --locked python -m atf_py.governance changes preflight $base $archive
$env:ATF_CHANGE_PROOF = uv run --locked python -m atf_py.governance changes prepare $base $archive $control $scope
$case = 'tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
uv run --locked python -m pytest -o junit_family=xunit1 $case "--junitxml=$passing"
```

În copia de revizie, scoate controlul activ din feedback pentru rularea de respingere. Restaurează-l înainte de înregistrarea perechii.

```powershell
uv run --locked python -m pytest -o junit_family=xunit1 $case "--junitxml=$rejected"
# Restore the active control before recording.
uv run --locked python -m atf_py.governance changes record $base $archive $control $scope $passing $rejected
```

Mută controlul în registrul verificat cu amprenta returnată și verifică reluarea.

```powershell
uv run --locked python -m atf_py.governance changes check $base $archive
```

</details>

[Biblioteci reutilizate](../../lib/README.md) · [Feedback](../feedback/README.md)
