# Reporting and audit

| File | Owner | What it retains |
|---|---|---|
| `extent-report.html` | Selected Extent publisher | Steps, comparisons, screenshots and result. |
| `audit.json` | Java bridge | Case inventory and HTML digest. |
| `native.json` | pytest | Identities, phases and native exit code. |
| `lifecycle.json` | pytest adapter | Monotonic browser acquisition, preparation and release per invocation, plus report open and close durations. |

A new run reserves a `<engine>-<UUID>` directory. The catalog can retain a validated copy under the stable engine name.

Java inspects the original HTML after closure. Python reconciles the verdict with pytest phases, identities and file digests. The native receipt includes the SHA-256 of the lifecycle file on new runs.

When two captures contain identical bytes, Extent embeds the first at its authored checkpoint. The audit still records each capture and the inspector checks the authored order of the embedded images.

## Transport shutdown

| Situation | What the transport does |
|---|---|
| Deadline or invalid protocol reply | Stops the JSON-lines bridge and preserves the original error. |
| Shutdown | Closes both protocol pipes and stderr even if a worker exceeds its join budget. Cleanup failures are attached as notes. |
| Subprocess diagnostics | Drains stderr and reports a byte count. |

## Offline Shop parity

With two Shop report directories, `reports --shop` admits each run and compares the case inventory, ordered checkpoints and API evidence. Generated identities are checked in the run that produced them.

```powershell
uv run --locked python -m atf_py.governance reports --shop --current-source path/to/playwright path/to/selenium
```

For a version 3 run record, catalog admission requires the XML property `atf.report.runId`. It rejects XML from a different run even when the selection and verdicts match.

[Transport component tests](../tests/test_extent_transport.py) · [Shop parity test](../tests/governance/test_shop_report_parity.py)

## Verification scope

| Mode | Question | Criteria |
|---|---|---|
| Retained evidence | Is the published evidence intact? | Reconcile native pytest phases, case identities, the audit and the original HTML. |
| Shop selection | Does the run contain the complete Shop selection? | Add `--shop` to require passing outcomes and completed browser release for all six identities in each supplied run. |
| Current source | Does the evidence qualify this checkout? | Add `--current-source` to require the exact input paths and SHA-256 digests in the receipt. |

The producer commit identifies the original execution. The verifier is the checkout running the audit. The catalog records the producer separately from the retained files.

Pytest captures committed owners before collection and rechecks them after the report closes. The run record binds Python sources, the lockfile, selected tests, pinned publications and the built reporting bridge.

`--current-source` requires this receipt and reruns the same Git and SHA-256 checks used by J8. Existing archives remain eligible for retained-evidence verification. [Owner profile](../config/execution-owners.json)

Use `ATF_APP_BASE_URL`, `ATF_SHOP_API_URL` and `ATF_SHOP_ACCOUNT_FILE` for isolated Toolshop. Give each run its own `config/*.local.properties` account file.

To verify an archived run against its source, use the producing commit from the manifest and materialize the runtime inputs declared by its receipt. Keep the archived report under the recorded run ID.

`uv run --locked python -m atf_py.governance catalog <cohort>` checks the file inventory, SHA-256 digests, producing source and browser release. It matches pytest XML to the original native receipt and Extent.

The governance suite compares the two providers' business evidence. A successful audited session requires a runner invocation for every selected pytest item.

The lifecycle measures Selenium WebDriver shutdown and profile cleanup separately. Playwright releases the context, browser and runtime in that order. The first failure remains the verdict and later failures carry their phase as notes. The configured UI timeout applies to browser launch and page actions.

Each phase records its duration and outcome. Archived runs retain their aggregate release measurement.

For a long `browser-close`, repeat the [local browser component](testing/README.md) with `DEBUG=pw:browser`. Compare the close request, the driver's process-exit event and the end of temporary-directory cleanup. The lifecycle identifies the slow call and the trace shows where that call spent its time.

Selenium closes the session with W3C quit, confirms the local driver has exited and then removes the temporary profile. Pytest retains a failed quit and records any additional cleanup error.

On Windows, Selenium retries temporary sharing and lock errors within the profile cleanup budget. Other permission errors fail immediately.

The Shop checkout waits for the browser to finish postcode lookups before entering the configured street, city and state. Both browsers use the same field comparisons and evidence policies.

<details>
<summary><strong>Verify a publication</strong></summary>

```powershell
uv run --locked python -m atf_py.governance reports path/to/run
uv run --locked python -m atf_py.governance reports --current-source path/to/run
```

</details>

[Report catalog](../artifacts/reports/README.md) · [Publication pins](../lib/publications.json) · [RAG review](RAG.md)
