# Architecture

The Python distribution has one installable package. Modules isolate ownership and dependencies without a separate release process for each file.

## Who owns the session

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    Native["pytest"] -->|starts| Adapter["Adapter"]
    Adapter -->|opens| Engine["UI provider"]
    Adapter -->|executes| Shop["Shop case"]
    Shop -->|uses| Engine
    Adapter -->|publishes| Artifact["Extent"]
```

<details>
<summary><strong>Legend — lifecycle</strong></summary>

- A case owns a browser and releases it even when preparation or validation fails.
- The Extent adapter serializes observations through the Java bridge. pytest retains its own verdict.

</details>


<details>
<summary><strong>References — owners</strong></summary>

[Setup and release](../../src/atf_py/pytest_adapter.py) · [UI contract](../../src/atf_py/ui.py)

</details>

## Boundaries

| Boundary | Design rule |
|---|---|
| Case → UI | Locators and observations work on both engines. |
| UI → API | Real traffic is observed and redacted at ingestion. |
| pytest → Extent | Native phases reconcile with the published identities. |
| RAG → Git | Citations come from admitted blobs at a commit. |
