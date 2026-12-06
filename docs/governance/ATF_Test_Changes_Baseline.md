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
