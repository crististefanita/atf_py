# Feedback și decizii

## Deschis

| ID | Observație | Criteriu de închidere |
|---|---|---|
| PY-001 | Controlul modificărilor cu recipise native pytest cere admitere în biblioteca comună. | Califică parserul la producător cu probe pozitive și negative. |

## Livrat

| ID | Schimbare | Dovadă |
|---|---|---|
| PY-BASE | Un contract neutru pentru două motoare, șase identități Shop și punte Extent comună. | [Strategia de testare](../testing/README.md) |
| PY-RAG | Citări din Git și respingere la reluare cu dovadă schimbată. | [Contractul RAG](../RAG.md) |
| PY-003 | Citește starea și numărul de elemente Playwright printr-o singură interogare DOM și așteaptă filtrele din catalog. | [Regresie pentru observații](../../tests/test_contracts.py) |
| PY-004 | Acceptă căutarea `QUERY` a demo-ului și separă cererea `GET` pentru produs de preflight-ul CORS. | [Regresii pentru API în browser](../../tests/test_contracts.py) |
| PY-005 | Reconciliază PNG-urile identice la primul punct de control care le-a capturat, unde Extent le inserează. | [Reconcilierea artefactelor](../Reporting.md) |
| PY-006 | Păstrează observațiile URL în timpul redirecționării Playwright după înregistrare. | [Regresie pentru navigare](../../tests/test_contracts.py) |
| PY-002 | Califică cele două componente native și toate cele șase scenarii Shop pe fiecare motor, după corecțiile de pornire și raportare pe Windows. | [Rapoarte Extent originale și recipise pytest](../../artifacts/reports/README.md) |
