# Feedback și decizii

## Feedback Shop deschis

| ID | Prioritate | Responsabil | Observație și criteriu de închidere |
| --- | --- | --- | --- |
| <a id="shop-terminal-rendering"></a>PY-016 | P2 | [Shop](../testing/README.md) | Plata și confirmarea păstrează verdictul textual. Dovezile din port omit comparațiile de randare pentru cele două elemente pe care Java le verifică prin număr și arie. Verificarea de componentă păstrează ambele comparații în checkpointurile existente și respinge o observație cu arie zero. Fluxul UI consolidat le grupează în același checkpoint. [Implementare](../../src/atf_py/shop/checkout.py#L158) · [Reperul Java](https://github.com/crististefanita/atf_j8/blob/main_RO/atf-shop/src/main/java/com/atf/shop/flow/CheckoutStage.java#L119) |
| <a id="shop-order-id-type"></a>PY-017 | P2 | [Contracte Shop](../testing/README.md) | Tipul ID-ului comenzii. Ramura numerică a regulii admite și un boolean Python. Adoptă criteriul comun J8 în selecția pytest de contract. Aceeași comandă trece cu un ID textual valid și eșuează la comparația pentru ID când valoarea este booleană. [Regulă](../../src/atf_py/shop/contracts.py#L190) · [Regula Java](https://github.com/crististefanita/atf_j8/blob/main_RO/atf-shop-contracts/src/main/java/com/atf/shop/contracts/ShopApiRules.java#L89) · [Fixture comun](https://github.com/crististefanita/atf_j8/blob/main_RO/atf-governance/contracts/shop/shop-acceptance.json) |

## Livrat

| ID | Schimbare | Dovadă |
|---|---|---|
| PY-014 | Fixează verificatorul Java prin calea rezolvată și SHA-256. Respinge schimbarea lansatorului înaintea verificării native. | [Pilot RAG](../RAG.md) · [Probă de componentă](../../tests/governance/rag_pilot_proof.py) |
| PY-013 | Adaugă pilotul opțional LangGraph, cu checkpoint persistent și revizia dovezilor native. | [Pilot RAG](../RAG.md) · [Probă de componentă](../../tests/governance/rag_pilot_proof.py) |
| PY-012 | Aliniază documentația live cu contractele UI, Extent și RAG. Definește granița integrării opționale cu LangGraph. | [Catalog UI](../architecture/UI.md) · [Revizie RAG](../RAG.md) |
| PY-011 | Limitează cleanup-ul Extent și verifică paritatea Shop din rapoartele păstrate ale ambelor motoare. | [Raportare](../Reporting.md) · [Strategia de testare](../testing/README.md) |
| PY-010 | Integrează Governance Kit g19 și îl verifică pe dovezile RAG și Extent păstrate. | [Publicarea J0](https://github.com/crististefanita/atf_j0/commit/98b18ad0baa03785e233be0db5d03f09b71d9ddd) · [Amprentele bibliotecilor](../../lib/publications.json) |
| PY-009 | Leagă RAG de dovezi verificate pytest și Extent și mapează contractele la testele existente. | [RAG](../RAG.md) · [Strategia de testare](../testing/README.md) |
| PY-008 | Verificare automată pe Windows și Linux, plus proveniența rapoartelor din catalog. | [Strategie](../testing/README.md) · [Catalog](../../artifacts/reports/README.md) |
| PY-007 | Adoptă Governance Kit g18 prin puntea locală și verifică prin pytest codul de ieșire și fluxurile procesului. | [Modificări verificate](../governance/ATF_Test_Changes_Baseline.md) |
| PY-001 | Controlul comun acceptă XML-ul pytest original pentru modificarea Git protejată și respinge aceeași selecție în lipsa controlului. | [Modificări verificate](../governance/ATF_Test_Changes_Baseline.md) |
| PY-BASE | Un contract neutru pentru două motoare, șase identități Shop și punte Extent comună. | [Strategia de testare](../testing/README.md) |
| PY-RAG | Citări din Git și respingere la reluare cu dovadă schimbată. | [Contractul RAG](../RAG.md) |
| PY-003 | Citește starea și numărul de elemente Playwright printr-o singură interogare DOM și așteaptă filtrele din catalog. | [Regresie pentru observații](../../tests/test_contracts.py) |
| PY-004 | Acceptă căutarea `QUERY` a demo-ului și separă cererea `GET` pentru produs de preflight-ul CORS. | [Regresii pentru API în browser](../../tests/test_contracts.py) |
| PY-005 | Reconciliază PNG-urile identice la primul punct de control care le-a capturat, unde Extent le inserează. | [Reconcilierea artefactelor](../Reporting.md) |
| PY-006 | Păstrează observațiile URL în timpul redirecționării Playwright după înregistrare. | [Regresie pentru navigare](../../tests/test_contracts.py) |
| PY-002 | Califică cele două componente native și toate cele șase scenarii Shop pe fiecare motor, după corecțiile de pornire și raportare pe Windows. | [Rapoarte Extent originale și recipise pytest](../../artifacts/reports/README.md) |

<details>
<summary><strong>Aprobarea alinierii contractului Shop</strong></summary>

```yaml
testChanges:
  - id: PY-SHOP-PARITY-RO
    status: ACTIVE
    base: d51445cbc2cd93a3df49f903052d47422814802a
    expires: 2027-01-08
    reason: Aplică remedierea aprobată a contractului Shop și verifică prin poarta nativă căile protejate declarate.
    proof: 'uv run --locked python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/shop_acceptance.json
```

</details>
