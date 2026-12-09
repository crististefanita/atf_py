# Governance

| Control | Rule | Repair |
|---|---|---|
| Documentation | Local links, compact tables and legends | Collapse commands and support diagrams with references. |
| Editions | Matching documents, structure and links | Translate explanations and retain executable content. |
| Python quality | Ruff and native tests | Address the cause, then rerun the relevant selection. |
| Publication | Fingerprinted binaries and artifacts | Reconcile against original publication bytes. |
| Protected test changes | Git scope and original pytest receipts | Update the feedback control, then record passing and rejected receipts. |

Write code, comments, test messages and technical names in English. Translate maintained documents into Romanian, including legends, explanations and repair guidance.

A test case has one intent and independent expectations. A negative verdict keeps the values that explain the problem.

The documentation command applies the J0 limit of eight Python files per directory. Each Markdown group has an index and at most eight immediate entries.

## Documentation rules and repairs

| Finding | Guide for the author |
|---|---|
| A paragraph mixes decisions | Keep one decision per paragraph and stay within 224 visible characters. Use a list for a sequence or a table for a comparison. |
| A table is hard to scan | Use two to four columns. Give each column a single purpose and move long instructions into their own section. |
| A diagram is difficult to follow | Use the compact Mermaid profile with `flowchart LR`. Show at least three nodes and two transitions. Keep the first README flow to six nodes and five stages at most. |
| A diagram lacks context | Put a collapsed legend of two to five bullets directly below it. Follow it with separate collapsed source references. |
| Setup commands interrupt the guide | Put execution commands in closed details. Keep a short explanation of when to run them visible. |

[Documentation profile](../../bridges/governance/src/main/java/com/atf/governance/bridge/DocumentationProfile.java) · [Architecture example](../architecture/Architecture.md)

## Protected test changes

The [protected paths](../../config/test-change-paths.txt) cover the pytest configuration and test tree. The shared gate checks them against an immutable Git base.

The [ATF-PY bridge](../../bridges/governance/src/main/java/com/atf/governance/bridge/TestChangeAudit.java) verifies the pinned library and owns the process exit status. The native proof checks that acceptance goes to stdout and rejection goes to stderr with exit status 1.

- Keep original XML for the same selected case and prepared stamp.
- Run with the control to prove acceptance. Remove it to verify the rejection names a protected path.
- Record the returned SHA-256 in the [verified baseline](ATF_Test_Changes_Baseline.md).

Set `$base` to the reviewed commit and `$control` to the feedback ID. Use absolute paths outside the checkout for the archive, scope and both XML files.

<details>
<summary><strong>Verification commands</strong></summary>

```powershell
uv run --locked ruff check --config config/ruff.toml
uv run --locked ruff format --check --config config/ruff.toml
uv run --locked python -m atf_py.governance docs
uv run --locked python -m atf_py.governance docs --english path/to/english
```

</details>

<details>
<summary><strong>Protected change review commands</strong></summary>

```powershell
$env:ATF_CHANGE_BASE = $base
$env:ATF_CHANGE_ARCHIVE = $archive
uv run --locked python -m atf_py.governance changes preflight $base $archive
$env:ATF_CHANGE_PROOF = uv run --locked python -m atf_py.governance changes prepare $base $archive $control $scope
$case = 'tests/governance/change_proof.py::test_accepts_reviewed_test_changes'
uv run --locked python -m pytest -o junit_family=xunit1 $case "--junitxml=$passing"
```

In the review checkout, remove the active control from feedback for the rejected run. Restore it before recording the pair.

```powershell
uv run --locked python -m pytest -o junit_family=xunit1 $case "--junitxml=$rejected"
# Restore the active control before recording.
uv run --locked python -m atf_py.governance changes record $base $archive $control $scope $passing $rejected
```

Move the control to the verified baseline with the returned digest and verify playback.

```powershell
uv run --locked python -m atf_py.governance changes check $base $archive
```

</details>

[Shared libraries](../../lib/README.md) · [Feedback](../feedback/README.md)
