# DecisionAI local MVP

## Run locally

Requires Python 3.9 or later; the MVP uses only the Python standard library.

```sh
cd "/Users/shuklabahuguna/Desktop/AI _MyProduct"
python3 decisionai_server.py
```

Open [http://127.0.0.1:8765/](http://127.0.0.1:8765/). The app binds to loopback only. Data and workflow changes are stored in `decisionai_local.sqlite3` in this folder. To use a different local database path or port, set `DECISIONAI_DB` or `DECISIONAI_PORT` before starting the server.

The static click-through is also configured for Vercel via `vercel.json`. On a hosted static deployment, sample workflow changes use this browser's local storage; they are not sent to the local SQLite service or any lender system.

Stop the server with Ctrl+C. The database is persistent across restarts. To start over, stop the server, remove only `decisionai_local.sqlite3`, and restart it; it will recreate the synthetic demo records. **Do not use destructive cleanup on a database containing data you need.**

## Current MVP capabilities

- Local, SQLite-backed pipeline fixture data
- Loan pipeline and detail views with sample operational risk and evidence states
- Action creation, assignment, resolution/reopening, and persistent status history
- Human review dispositions persisted separately from the original sample finding
- Versioned local configuration toggles
- Feedback capture without changing scores or screening results
- Connection planning drafts that do not connect to systems or store credentials
- Audit-event view for supported local application actions
- Standalone synthetic LOS/DMS connector contract harness for mapping, ordering, duplicates, stale/missing data, conflicts, ambiguous links, and connector failures
- Explicit status that pilot reporting, real integrations, and guideline execution are not configured

Run the mock integration scenario report with:

```sh
python3 mock_integration_harness.py
```

Run its detailed unit cases with:

```sh
python3 -m unittest -v test_mock_integration_harness.py
```

The harness is isolated and does not connect to the server database or external LOS/DMS systems. It validates expected ingestion/reconciliation behavior on synthetic data only.

## Backlog coverage status

This MVP does **not** make every backlog story or acceptance criterion pass. Current implementation coverage is:

- **Partially implemented:** E1 pilot settings and guardrail presentation; E2 canonical sample records and data-quality display; E3 human-review workflow; E4 dashboard, search, risk filtering, loan details and explanations; E5 local action queue and assignment/resolution; E7 local event history; E8 versioned local configuration and feedback capture.
- **Not implemented / blocked pending lender decisions:** production pilot scope and authorized users; real LOS/DMS connectors, source mapping, synchronization and conflict reconciliation; authoritative, executable, versioned GSE checks and overlay governance; validated risk scoring and thresholds; alert delivery, acknowledgment, SLA escalation and approved write-back; financial exposure formula and measured pilot reporting; authentication, role/loan-scope authorization, production-grade audit protection, privacy/retention controls and production security.

The visible risk and guideline results are seeded fixtures, not computed outcomes. UI workflow smoke tests cover navigation, sample review/action flows and local persistence; these do not constitute acceptance of the unimplemented backlog items.

## Important limitations

This is a local product MVP using **synthetic data only**, not a production or lender pilot deployment.

- There are no LOS or DMS connectors. Integration forms save drafts only.
- The displayed guideline checks are inert sample fixtures. There is no authoritative GSE rule engine, licensed guideline content, or compliance determination.
- Risk scores and operational data are sample values, not calibrated predictions.
- Authentication, lender role/loan-scope authorization, production-grade audit tamper resistance, encryption/key management, retention/deletion controls, deployment hardening, monitoring, and backup/recovery are not implemented.
- No live borrower data, credentials, lender records, or production secrets should be entered.
- Do not expose this server to a network or use it for lending decisions. The server refuses non-loopback binding.

Before any real-lender pilot, the lender and product team must approve identity/access controls, data scope, LOS/DMS interfaces, guideline source access and versions, applicable scenarios, overlays, human-review boundaries, privacy/security/retention, risk/alert thresholds, write-back behavior, and pilot measures.

## Tests

Run the API and mock integration regression tests:

```sh
python3 -m unittest -v test_decisionai_server.py test_mock_integration_harness.py
```

With the local server running, run the read-only live smoke checks:

```sh
python3 test_live_smoke.py
```

See [Test_Strategy_DecisionAI.md](./Test_Strategy_DecisionAI.md) for executable commands, manual UI walkthrough, backlog coverage status, and future lender-pilot release gates. A passing local test run does not validate real lender integrations, GSE guideline correctness, production security, or pilot outcomes.
