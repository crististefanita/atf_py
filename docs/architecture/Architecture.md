# Arhitectură

ATF-PY se distribuie ca un pachet Python. Modulele separă scenariul, furnizorul browserului, verdictul nativ și publicarea raportului.

## Cine deține sesiunea

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Responsabilitățile cazului și browserului
    accDescr: pytest pornește adaptorul, care inițializează furnizorul, execută cazul și publică dovezile în Extent.
    Native["pytest"] -->|declanșează| Adapter["Adaptor"]
    Adapter -->|deschide| Engine["Provider UI"]
    Adapter -->|execută| Shop["Caz Shop"]
    Shop -->|folosește| Engine
    Adapter -->|publică| Artifact["Extent"]
```

<details>
<summary><strong>Legendă — durată de viață</strong></summary>

- Adaptorul deschide un browser pentru fiecare caz auditat și îl eliberează la finalul cazului.
- Cazurile auditate dintr-o rulare pytest folosesc o singură sesiune Extent. Puntea Java închide și verifică HTML-ul la finalul rulării.
- pytest consemnează în recipisă fazele native și codul de ieșire.

</details>


<details>
<summary><strong>Referințe — proprietari</strong></summary>

[Ciclul de viață al cazului și al raportului](../../src/atf_py/pytest_adapter.py) · [Contract UI](../../src/atf_py/ui.py) · [Verificarea dovezilor](../Reporting.md)

</details>

## Granițe

| Graniță | Regula de proiectare |
|---|---|
| Caz → UI | Cazul stabilește așteptările. Furnizorul returnează observații DOM și trafic de browser cu datele sensibile mascate. |
| pytest → Extent | Publicarea păstrează punctele de control. Verificarea confruntă identitățile, rezultatele și amprentele cu recipisa. |
| RAG → Git și dovezi | Revizia citează obiectele Git admise și leagă setul original de rapoarte de verdictul nativ. |
