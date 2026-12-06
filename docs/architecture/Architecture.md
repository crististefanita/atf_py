# Arhitectură

Distribuția Python are un singur pachet instalabil. Modulele izolează proprietatea și dependențele fără să impună un proces de distribuire pentru fiecare fișier.

## Cine deține sesiunea

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    Native["pytest"] -->|declanșează| Adapter["Adaptor"]
    Adapter -->|deschide| Engine["Provider UI"]
    Adapter -->|execută| Shop["Caz Shop"]
    Shop -->|folosește| Engine
    Adapter -->|publică| Artifact["Extent"]
```

<details>
<summary><strong>Legendă — durată de viață</strong></summary>

- Un caz deține un browser și îl eliberează chiar dacă pregătirea sau verificarea eșuează.
- Adaptorul Extent serializează observațiile prin puntea Java. pytest păstrează verdictul propriu.

</details>


<details>
<summary><strong>Referințe — proprietari</strong></summary>

[Inițializare și eliberare](../../src/atf_py/pytest_adapter.py) · [Contract UI](../../src/atf_py/ui.py)

</details>

## Granițe

| Graniță | Regula de proiectare |
|---|---|
| Caz → UI | Locatorii și observațiile pot fi folosite cu ambele motoare. |
| UI → API | Traficul real este observat și redactat la sursă. |
| pytest → Extent | Fazele native se reconciliază cu identitățile publicate. |
| RAG → Git | Citările provin din blob-uri validate ale commitului. |
