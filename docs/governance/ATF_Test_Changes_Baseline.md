# Modificări verificate ale testelor

Fiecare revizie declară baza Git imuabilă și căile protejate. Amprenta recipisei identifică fișierele XML pytest originale și domeniul pregătit pentru ele.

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
<summary><strong>Recipise originale pentru revizia dovezilor RAG</strong></summary>

```yaml
testChanges:
  - id: PY-009-RAG-EN
    status: VERIFIED
    base: 98b65137f9717806541783855a325bcf1ccf8694
    expires: 2027-01-03
    reason: Bind RAG to original pytest and Extent files, and verify admission and replay with retained evidence.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: c9fe2ac08989aca02a3fac3374a0d91127dca782a0d346b03e67e8a85bc28b92
    paths:
      - tests/test_contracts.py
      - tests/governance/rag_extent_proof.py
  - id: PY-009-RAG-RO
    status: VERIFIED
    base: c98532056dd30a5ba3a4ef1f40b8967afabb10b8
    expires: 2027-01-03
    reason: Bind RAG to original pytest and Extent files, and verify admission and replay with retained evidence.
    proof: 'python -m pytest -o junit_family=xunit1 tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
    evidenceSha256: 14921046c36b3dc39e0bee83bf46ee372de9eeab48f655ec4f8d4f8ee4637ed1
    paths:
      - tests/test_contracts.py
      - tests/governance/rag_extent_proof.py
```

</details>
