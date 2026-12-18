# Registrul schimbărilor de teste

<a id="modificări-verificate-ale-testelor"></a>

## Pe scurt

Testele și controalele locale aparțin proiectului Python. J0 întreține regulile și bibliotecile comune.

<a id="test-change-review"></a>

## Revizuirea unei schimbări

Recipisa leagă domeniul pregătit de XML-urile pytest originale pentru acceptare și refuz.

```mermaid
%%{init: {"theme":"neutral","themeVariables":{"fontSize":"15px"},"flowchart":{"curve":"linear","nodeSpacing":24,"rankSpacing":20,"padding":8}}}%%
flowchart LR
    accTitle: Revizuirea unei schimbări de test
    accDescr: Baza și calea aleg controlul. Proba nativă susține intrarea din registru.
    Scope["Diferență revizuită"] -->|alege| Control["Control local"]
    Control -->|indică| Proof["Probă pytest"]
    Proof -->|susține| Record["Registru"]
```

<details>
<summary><strong>Legendă — domeniu, probă și registru</strong></summary>

- Baza revizuită și calea exactă identifică domeniul. Intrarea `ACTIVE` aparține feedbackului.
- Rulează proba cu și fără control pe același domeniu pregătit. Păstrează rezultatele originale.
- Înregistrează recipisa produsă de instrument și mută controlul verificat în registru.

</details>

<details>
<summary><strong>Referințe — domeniu și verificare</strong></summary>

- [Domeniul căilor protejate](../../config/test-change-paths.txt)
- [Proba nativă](../../tests/governance/change_proof.py)
- [Feedbackul responsabilului](../feedback/README.md)
- [Registrul bibliotecii J0](https://github.com/crististefanita/atf_j0/blob/main/docs/governance/ATF_Test_Changes_Baseline.md)

</details>

[Comenzile pentru verificarea schimbărilor](README.md#protected-test-changes)

## Controale verificate

<details>
<summary><strong>Recipise originale de acceptare și respingere pentru ambele ediții</strong></summary>

```yaml
testChanges:
  - id: PY-001-PYTEST-EN
    status: VERIFIED
    base: 789ee5b512291934fb6ffc6aad8c1807d4ab87a5
    expires: 2027-01-03
    reason: Integrate the shared protected-change gate with original scoped pytest receipts.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 72875c0f484b96100f5044780a92ba5442de8acf8cdd109c24a63251ab18542d
    paths:
      - config/test-change-paths.txt
      - tests/governance/change_proof.py
  - id: PY-001-PYTEST-RO
    status: VERIFIED
    base: f4b920c21e52b48aae36a96c85125c73c4ab1620
    expires: 2027-01-03
    reason: Integrate the shared protected-change gate with original scoped pytest receipts.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 0772616cb106549639e51e4b0898ec1959b40831f4a379c3b039d40b166bc4a7
    paths:
      - config/test-change-paths.txt
      - tests/governance/change_proof.py
```

</details>

<details>
<summary><strong>Recipise originale pentru puntea g18 a proiectului</strong></summary>

```yaml
testChanges:
  - id: PY-007-G18-EN
    status: VERIFIED
    base: 9feff54e6f0db441c0312979747de130c14c6e8d
    expires: 2027-01-03
    reason: Qualify the project bridge streams and exit status with the published Governance Kit.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 73e462e0c2804472a4cb9144ca74b051aee320f70559581ce6e610cd4e0d4d47
    paths:
      - tests/governance/change_proof.py
  - id: PY-007-G18-RO
    status: VERIFIED
    base: 578d10445be62b5e553d0941c23fcbcdf113df18
    expires: 2027-01-03
    reason: Qualify the project bridge streams and exit status with the published Governance Kit.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: ccc3d806bd747921a30ecaa7be7bec1e7a03a448028e1d264e955e056c46c388
    paths:
      - tests/governance/change_proof.py
```

</details>

<details>
<summary><strong>Recipise istorice pentru revizia dovezilor RAG</strong></summary>

- [Înregistrarea originală EN](https://github.com/crististefanita/atf_py/blob/8862bd06c016b8a14de1a3d88d4a894c083aafdd/docs/governance/ATF_Test_Changes_Baseline.md) · `c9fe2ac08989aca02a3fac3374a0d91127dca782a0d346b03e67e8a85bc28b92`
- [Înregistrarea originală RO](https://github.com/crististefanita/atf_py/blob/f269845bc1f08590ca11a2f6bd46fab73f8b7915/docs/governance/ATF_Test_Changes_Baseline.md) · `14921046c36b3dc39e0bee83bf46ee372de9eeab48f655ec4f8d4f8ee4637ed1`

```yaml
testChanges:
  - id: PY-009-RAG-EN
    status: CLOSED
    base: 98b65137f9717806541783855a325bcf1ccf8694
    expires: 2027-01-03
    reason: Bind RAG to original pytest and Extent files, and verify admission and replay with retained evidence.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/test_contracts.py
      - tests/governance/rag_extent_proof.py
  - id: PY-009-RAG-RO
    status: CLOSED
    base: c98532056dd30a5ba3a4ef1f40b8967afabb10b8
    expires: 2027-01-03
    reason: Bind RAG to original pytest and Extent files, and verify admission and replay with retained evidence.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/test_contracts.py
      - tests/governance/rag_extent_proof.py
```

</details>

<details>
<summary><strong>Recipise originale pentru perimetrul RAG integrat cu g19</strong></summary>

```yaml
testChanges:
  - id: PY-010-G19-RAG-EN
    status: VERIFIED
    base: 98b65137f9717806541783855a325bcf1ccf8694
    expires: 2027-01-03
    reason: Requalify the existing protected RAG tests against the merged g19 tree.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 09b882b1a9a0782794f990281386bbee669bea1843d660088d729db410929027
    paths:
      - tests/test_contracts.py
      - tests/governance/rag_extent_proof.py
  - id: PY-010-G19-RAG-RO
    status: VERIFIED
    base: c98532056dd30a5ba3a4ef1f40b8967afabb10b8
    expires: 2027-01-03
    reason: Requalify the existing protected RAG tests against the merged g19 tree.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 1921207af4469c8683d9aaa4a4ab8ccd344fd7eaf2ebc70b49bed48628623092
    paths:
      - tests/test_contracts.py
      - tests/governance/rag_extent_proof.py
```

</details>

<details>
<summary><strong>Recipise originale pentru închiderea Extent și paritatea Shop offline</strong></summary>

```yaml
testChanges:
  - id: PY-011-EXTENT-PARITY-EN
    status: VERIFIED
    base: 651a11d2f8269b26c71902d1262e56e7ed7f43ea
    expires: 2027-01-03
    reason: Protect the local Extent shutdown probes and offline parity for the original Shop evidence.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: a5240599ec0d422f8b6deb82bfc1c091356bcc87b1c00c2365094e90068a75f5
    paths:
      - tests/test_extent_transport.py
      - tests/governance/test_shop_report_parity.py
  - id: PY-011-EXTENT-PARITY-RO
    status: VERIFIED
    base: ce43efecf1160292197d156fc8bd13887740b97d
    expires: 2027-01-03
    reason: Protect the local Extent shutdown probes and offline parity for the original Shop evidence.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: a6f97b21ab6fd235432129157cc3d7a1256d4115c0e7d7aa1e22d70697636df2
    paths:
      - tests/test_extent_transport.py
      - tests/governance/test_shop_report_parity.py
```

</details>

<details>
<summary><strong>Recipise pytest originale pentru pilotul LangGraph</strong></summary>

```yaml
testChanges:
  - id: PY-013-PILOT-EN
    status: VERIFIED
    base: 12b0ae50a723119d9e8cf6cc9b8449c861df64ff
    expires: 2027-01-03
    reason: Qualify the optional LangGraph checkpoint and native pytest and Extent replay.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: aa50a71e91081fcbe8e2a3db7bf98ca85e0dd2b84afbdb2e8d827256089a5812
    paths:
      - pyproject.toml
      - tests/governance/rag_pilot_proof.py
  - id: PY-013-PILOT-RO
    status: VERIFIED
    base: 01e67d642f4691cb901b6340e01da4eaf1a86413
    expires: 2027-01-03
    reason: Qualify the optional LangGraph checkpoint and native pytest and Extent replay.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 18328873428f7e60c8fef4c5bccb0d44bf04b8c54f4f98379d152ee5c478b1b4
    paths:
      - pyproject.toml
      - tests/governance/rag_pilot_proof.py
```

</details>

<details>
<summary><strong>Recipise native pentru fixarea executabilului verificatorului</strong></summary>

```yaml
testChanges:
  - id: PY-014-PILOT-EN
    status: VERIFIED
    base: b9ed4b79272a1c93c421cfd4a21d5e6c1033aae8
    expires: 2027-01-03
    reason: Qualify the refusal of verifier executable path and byte changes during LangGraph resume.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 92428d56fe93fb246c1b1f8bda70394ecc24752ca020a357f1a2e87ec9e9831f
    paths:
      - tests/governance/rag_pilot_proof.py
  - id: PY-014-PILOT-RO
    status: VERIFIED
    base: 5cf6230a541348877b1ce68c28f9b888793d8644
    expires: 2027-01-03
    reason: Qualify the refusal of verifier executable path and byte changes during LangGraph resume.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: b649baf9abc49d98d61335db1a6997170e35caeb5b6059d5a9b2d6c296c043ad
    paths:
      - tests/governance/rag_pilot_proof.py
```

</details>

<details>
<summary><strong>Recepțiile strategiei de testare</strong></summary>

```yaml
testChanges:
  - id: PY-015-EN
    status: VERIFIED
    base: 2428a41ba34f2544e475e9379ee355f9ba94fdb8
    expires: 2027-01-03
    reason: Require the canonical testing strategy and its visible route in the native pytest documentation review.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 106691bb42c56fba496651299665533067210a63119ed3614d406bafc478f979
    paths:
      - tests/test_contracts.py
  - id: PY-015-RO
    status: VERIFIED
    base: f09abf6eb47efdfeb7358a26784db8ea5454aae3
    expires: 2027-01-03
    reason: Require the canonical testing strategy and its visible route in the native pytest documentation review.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 5d200896dedd8456e583070cd03e6d41761626f07a374b38350b33a82cb44e41
    paths:
      - tests/test_contracts.py
```

</details>

<details>
<summary><strong>Calitatea verificărilor CI în Python</strong></summary>

```yaml
testChanges:
  - id: PYTHON-CI-QUALITY-EN
    status: VERIFIED
    evidenceSha256: 42b531bdc45b7f26a7e81d76dd94358ca45285e96976d825439f39a9651681c6
    allowDelete: false
    base: 94c7895ecdceba44c7e81722cecc82adedd458d7
    expires: 2027-01-03
    reason: Keep the existing test expectations while correcting lint and formatting in the qualified selection.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/governance/test_shop_report_parity.py
      - tests/test_contracts.py
      - tests/test_pytest_adapter.py
  - id: PYTHON-CI-QUALITY-RO
    status: VERIFIED
    evidenceSha256: 44ded785d6e0d37e8a42e15d32eb2d441809fcbbaeb1a7bcdd0978d4bb6b71df
    allowDelete: false
    base: e876a189f2dc1537ec2c73a82dc643351a98673f
    expires: 2027-01-03
    reason: Keep the existing test expectations while correcting lint and formatting in the qualified selection.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/governance/test_shop_report_parity.py
      - tests/test_contracts.py
      - tests/test_pytest_adapter.py
```

</details>

## SELENIUM-RELEASE-OUTCOME-RO

```yaml
testChanges:
  - id: SELENIUM-RELEASE-OUTCOME-EN
    status: VERIFIED
    evidenceSha256: c8c893c02413e0e694b88a0b10b75d3897f7bf484f942d028bb9a05d807caa0b
    base: 27955bc41aa29fe4d76780f252015c630ad5922b
    expires: 2027-01-03
    reason: Preserve the W3C quit failure while releasing the owned driver and retrying profile sharing errors.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/test_contracts.py
      - tests/test_pytest_adapter.py
  - id: SELENIUM-RELEASE-OUTCOME-RO
    status: VERIFIED
    evidenceSha256: 43035cb7d5f75f3c593b9f80c59ea157446fa89a510c60bb1a57eaf305bf525b
    base: a4e80b382c5083a0c5793ecb6a803e21c763d7d7
    expires: 2027-01-03
    reason: Pastreaza eroarea comenzii W3C si verifica eliberarea driverului si blocarea temporara a profilului.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/test_contracts.py
      - tests/test_pytest_adapter.py
```

## REPORT-ARTIFACT-PATH-RO

```yaml
testChanges:
  - id: REPORT-ARTIFACT-PATH-EN
    status: VERIFIED
    evidenceSha256: 5f76ca7403422e25bcd21086ee55e19bd843c11a133072eb7581f275bc7e96d7
    base: 8eee5363608adec74acde469ca395ad310a1802e
    expires: 2027-01-03
    reason: Move the actual report output below the project artifacts root and verify the configured path.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/test_contracts.py
  - id: REPORT-ARTIFACT-PATH-RO
    status: VERIFIED
    evidenceSha256: 812275e47bc6d2e6d0a2e13dbe75fac4b87718ea2b7f493457138cd21fc581e6
    base: 0752ffbbc8e2809c60f4d126862d3424caeeefd4
    expires: 2027-01-03
    reason: Fixeaza iesirea rapoartelor sub directorul artifacts si verifica destinatia configurata.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/test_contracts.py
```

## PY-SHOP-PARITY-RO

```yaml
testChanges:
  - id: PY-SHOP-PARITY-EN
    status: VERIFIED
    evidenceSha256: 17cddba91f177b241396873bc654fc35f7721925dabf8b4cf084ab1d7c1acd40
    base: 705b6d0c9322634f382ee1c7cca346a6ec6d5622
    expires: 2027-01-08
    reason: Apply the approved Shop contract repair and run the existing native gate for its exact protected paths.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/shop_acceptance.json
  - id: PY-SHOP-PARITY-RO
    status: VERIFIED
    evidenceSha256: 8188afb572ad6edc429253416697344a6e040261fbbd29183578934f5b4f0cd1
    base: d51445cbc2cd93a3df49f903052d47422814802a
    expires: 2027-01-08
    reason: Aplică remedierea aprobată a contractului Shop și verifică prin poarta nativă căile protejate declarate.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/shop_acceptance.json
```

## PY-SHOP-COMPONENTS-RO

```yaml
testChanges:
  - id: PY-SHOP-COMPONENTS-EN
    status: VERIFIED
    evidenceSha256: 2415b4689e254b2bfd788c29a85a502ed48a55affb9a9b49104067589bc65b3f
    base: 169ae1f64afe6b2e0d5218306d4cb727ac0fbcf1
    expires: 2027-01-08
    reason: Apply the requested Shop change and verify its exact protected paths with the native selection.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/governance/test_shop_report_parity.py
      - tests/test_product_name.py
      - tests/test_pytest_adapter.py
  - id: PY-SHOP-COMPONENTS-RO
    status: VERIFIED
    evidenceSha256: d094ab91940cbb8246ea6a3125a6a6a2e0f1188d3a1f1890369411d076caa98d
    base: 2ab998b2e0f9fbf931e2450d79bc03f1c836e14e
    expires: 2027-01-08
    reason: Aplică schimbarea Shop cerută și verifică exact căile protejate în selecția nativă.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/governance/test_shop_report_parity.py
      - tests/test_product_name.py
      - tests/test_pytest_adapter.py
```

## PY-PLAYWRIGHT-RELEASE-FINAL-RO

```yaml
testChanges:
  - id: PY-PLAYWRIGHT-RELEASE-FINAL-EN
    status: VERIFIED
    evidenceSha256: 439f1ab63b11e79d334c4ec28a801b6e786f94d1c6dc063ce53738c19190c4bf
    base: 85b2c69c5367270c3e4d62cc36e9e3b1fbbbd78d
    expires: 2027-01-08
    reason: Verify Playwright release order and first-failure preservation at component level.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/test_pytest_adapter.py
  - id: PY-PLAYWRIGHT-RELEASE-FINAL-RO
    status: VERIFIED
    evidenceSha256: c1a2f6d8051f1d951b4890809fcdb80b4e0821452a58f430e27d698f25828dd4
    base: d44e4b1d25588db24555e37550f8a41c8cfea9b0
    expires: 2027-01-08
    reason: Verifică la nivel de componentă ordinea eliberării și păstrarea primei erori Playwright.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    paths:
      - tests/test_pytest_adapter.py
```
