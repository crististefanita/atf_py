# Architecture

ATF-PY ships as one Python package. Its modules separate the case, browser provider, native verdict and report publisher.

## Who owns the session

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Case and browser ownership
    accDescr: pytest starts the adapter, which opens the provider, executes the case and publishes to Extent.
    Native["pytest"] -->|starts| Adapter["Adapter"]
    Adapter -->|opens| Engine["UI provider"]
    Adapter -->|executes| Shop["Shop case"]
    Shop -->|uses| Engine
    Adapter -->|publishes| Artifact["Extent"]
```

<details>
<summary><strong>Legend — lifecycle</strong></summary>

- The adapter opens a browser for each audited case and releases it during case cleanup.
- The pytest run shares one Extent session across its audited cases. The Java bridge closes and checks the HTML at the end of the run.
- pytest records the native phases and exit code in the receipt.

</details>


<details>
<summary><strong>References — owners</strong></summary>

[Case and report lifecycles](../../src/atf_py/pytest_adapter.py) · [UI contract](../../src/atf_py/ui.py) · [Evidence verification](../Reporting.md)

</details>

## Boundaries

| Boundary | Design rule |
|---|---|
| Case → UI | The case owns expectations. The provider returns DOM observations and redacted browser traffic. |
| pytest → Extent | The publisher records checkpoints. The verifier matches case identities, outcomes and hashes to the receipt. |
| RAG → Git and evidence | The review cites admitted Git blobs and binds the original report set to the native verdict. |
