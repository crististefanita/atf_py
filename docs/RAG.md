# Revizie cu citări Git

Revizia caută în sursele admise ale commitului și atașează calea, linia și textul scurt. Verdictul vine din codul de ieșire al recipisei pytest.

| Etapă | Contract |
|---|---|
| Admitere | Fișiere urmărite în commit, sub rădăcinile acceptate. |
| Captură | Commit, fragmente și amprenta recipisei native. |
| Reluare | Respinge schimbarea sursei, citării sau dovezii. |

<details>
<summary><strong>Captură și reluare</strong></summary>

```powershell
uv run --locked python -m atf_py.rag --capture "invoice comparison" path/to/native.json
uv run --locked python -m atf_py.rag --replay path/to/review.json
```

</details>

[Motor de revizie](../src/atf_py/rag.py) · [Verificări de componentă](../tests/test_contracts.py)
