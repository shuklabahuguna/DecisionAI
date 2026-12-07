# DecisionAI Local MVP — Executable Test Strategy

## 1. Purpose and test boundary

This strategy defines repeatable tests for the current DecisionAI **local MVP** and safe exit criteria for future lender-pilot testing. It is intentionally bounded by what exists today:

- The application uses synthetic fixture loans and a local SQLite database.
- LOS/DMS connector drafts are not live integrations.
- Guideline results are inert fixtures; no GSE rules execute and no guideline content source is configured.
- Risk scores are seeded examples, not calculated or validated predictions.
- Authentication, lender role/loan-scope authorization, production security, and lender data governance are not implemented.
- No production borrower data, lender credentials, or real loan records may be used.

Therefore, a passing test run means **only** that the local MVP behaves as tested with synthetic data. It does not mean that lender integrations, GSE guideline compliance, underwriting outcomes, production security, or pilot impact have been validated.

## 2. Preconditions and safe test environment

### Required

- Python 3.9+ with standard library only
- Local project folder: `/Users/shuklabahuguna/Desktop/AI _MyProduct`
- Synthetic seed records only
- Unit tests use a temporary SQLite database and do not mutate the user’s local application database
- Live smoke tests are read-only and target a loopback URL

### Prohibited in this test strategy

- Do not enter real borrower or lender data.
- Do not enter credentials in connection-draft forms.
- Do not expose the local server to the network.
- Do not interpret displayed sample scores or guideline fixtures as underwriting advice or a compliance result.
- Do not delete the SQLite database as test cleanup unless the operator has confirmed it contains only disposable demo data.

## 3. Test commands

Run all commands from the product folder:

```sh
cd "/Users/shuklabahuguna/Desktop/AI _MyProduct"
```

### A. Syntax / import check

```sh
python3 -m py_compile decisionai_server.py test_decisionai_server.py test_live_smoke.py mock_integration_harness.py test_mock_integration_harness.py
```

**Pass:** command exits 0.

### B. API, persistence, and isolated mock regression suite

```sh
python3 -m unittest -v test_decisionai_server.py test_mock_integration_harness.py
```

**Pass:** all tests pass. API tests start an ephemeral HTTP server on loopback and use a temporary SQLite database; mock connector tests use only in-memory synthetic data.

Covered behaviors:

- health and synthetic seed data,
- action creation/update/persistence and audit events,
- review disposition persistence without mutating the sample check,
- setting versioning and rejection of unsafe/unavailable configuration,
- feedback and integration-draft storage without connecting to lender systems,
- explicit unconfigured integration and reporting states,
- validation errors and unknown-loan rejection.

### C. Mock LOS/DMS connector and reconciliation suite

Run the deterministic scenario report:

```sh
python3 mock_integration_harness.py
```

Run detailed test cases:

```sh
python3 -m unittest -v test_mock_integration_harness.py
```

**Pass:** all scenarios/tests pass. The harness covers canonical field mapping, cross-source loan linking, duplicate/idempotent delivery, out-of-order source sequences, missing required fields, stale inputs, cross-source conflicts, ambiguous linkage, malformed/unmapped payload quarantine, connector failure, and retention of the last successful sync watermark. It always reports `rule_execution_enabled: false`.

This tests the **adapter contract and failure behavior in isolation**; it is not connected to the DecisionAI server’s SQLite database or a real LOS/DMS. It does not prove a specific vendor’s interface compatibility.

### D. Live local-server smoke suite

Start the application in one terminal:

```sh
python3 decisionai_server.py
```

In another terminal:

```sh
cd "/Users/shuklabahuguna/Desktop/AI _MyProduct"
python3 test_live_smoke.py
```

If using a different loopback port:

```sh
python3 test_live_smoke.py --base-url http://127.0.0.1:8765
```

**Pass:** all smoke checks print `PASS` and the script exits 0. The suite verifies the running UI/API, synthetic data availability, explicit local-demo mode, inert guideline fixture status, disabled integrations/write-back, required safety settings, not-ready outcome reporting, and unknown-record behavior. It performs no writes.

### E. Combined local release check

```sh
python3 -m py_compile decisionai_server.py test_decisionai_server.py test_live_smoke.py mock_integration_harness.py test_mock_integration_harness.py \
  && python3 -m unittest -v test_decisionai_server.py test_mock_integration_harness.py \
  && python3 mock_integration_harness.py \
  && python3 test_live_smoke.py
```

Run this only while the intended local MVP server is running on the configured loopback URL. A release candidate is locally testable only when A–C pass.

## 4. Manual UI walkthrough

Use the local URL [http://127.0.0.1:8765/](http://127.0.0.1:8765/) after starting the local server. Mark each step **Pass**, **Fail**, or **Blocked**, record the observed result, and do not use live data.

| ID | Procedure | Expected result |
|---|---|---|
| UI-01 | Load Overview and refresh the page. | Page loads with a clear synthetic-data/local-MVP banner; no browser console error. |
| UI-02 | Open Loan pipeline; search for `LN-48291`; filter to Critical. | Matching synthetic loan appears; risk filters/search update the visible list. |
| UI-03 | Open `LN-48291`, inspect Overview, Guideline screening, and Activity history tabs. | Loan details show blockers, dates, owner, confidence, freshness and sample source context; screening disclaimer is visible. |
| UI-04 | Select “Report result issue,” choose a category, enter synthetic test text, submit. | Feedback saves; UI confirms it is for investigation and does not change score or screening result. |
| UI-05 | Create an action for a synthetic loan, assign an owner and due date. | Action is saved, appears in Action queue, and is linked to the selected loan. |
| UI-06 | Resolve then reopen an action; reload page. | Status persists across reload; resolved work is visible using “All actions”; action is not written to an LOS/DMS. |
| UI-07 | Open a pending Human review case and record a disposition/rationale. | Review leaves the pending queue; audit records disposition; original fixture result is not changed; no approval/denial language appears. |
| UI-08 | Open Guideline checks and use result filters/source/history actions. | UI labels sample results/inert rule execution; no execution or real guideline validation is implied. |
| UI-09 | Add an LOS/DMS connection draft using fictitious text only. | Draft persists and reads “Draft — not connected”; configured connector count remains zero; no credentials are requested or stored. |
| UI-10 | Open Configuration and toggle a permitted local setting. Attempt to change safety-critical unavailable settings. | Permitted setting version changes and persists; GSE execution and write-back remain unavailable; human-review/freshness guardrails cannot be disabled. |
| UI-11 | Open Pilot reporting. | No fabricated pilot outcome or ROI is claimed; cohort/baseline/measurement prerequisites are visible. |
| UI-12 | Open Audit history after local actions/config changes. | Locally supported events are listed with time and entity; this is not represented as production tamper-proof audit. |
| UI-13 | Resize to a narrow viewport and navigate using the mobile menu. | Main routes remain reachable and usable at the tested viewport. Record any clipping/accessibility issues. |

### Manual test record template

| Run date / build | Tester | Browser / viewport | UI test IDs | Pass / fail / blocked | Defects / notes |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## 5. Current backlog acceptance coverage

The status below is intentionally conservative. “Partial” means only a local UI/API workflow is represented; it does not mean the story is fully accepted for a lender pilot.

| Epic / story group | Current status | What can be tested now | Remaining acceptance gap |
|---|---|---|---|
| E1 / US-1.1 | Partial | Local configuration options and local version history | No approved lender/product/role/scenario scope registry or production change approval. |
| E1 / US-1.2–1.3 | Blocked | Sample source/version wording is visible | No authoritative source access, executable check registry, lender overlay data model/workflow, or real approval gate. |
| E1 / US-1.4 | Partial | Human-review disposition workflow; unsafe rule enablement is blocked | Production authorization, configured exception triggers, reviewer identity/scope, and lender governance approval are absent. |
| E2 / US-2.1–2.5 | Partial, contract behavior only | Synthetic connector harness tests canonical mapping, idempotency, ordering, missing/stale data, conflicts, ambiguous linkage, quarantine, and failure/watermark behavior | Harness is not wired into the app/API or actual source adapter; no connector, credentials handling, lender field mapping, live sync, source reconciliation, or real freshness. |
| E3 / US-3.1–3.6 | Partial workflow only | Inert result presentation, review queue, disposition storage, audit event | No scenario applicability engine, GSE rule execution, authoritative evidence/citations, overlays, rule versions, uncertainty logic, or result regression corpus. |
| E4 / US-4.1–4.5 | Partial | Dashboard, synthetic loan detail, basic search/filter and seeded reason/freshness text | No permission-aware data, computed risk/confidence, validated explanations, real condition aging, or resolved-history model. |
| E5 / US-5.1–5.4 | Partial | Local action create/assign/status, review queues | No authenticated role assignment, configured routing/SLAs, notifications, acknowledgements, escalation/deduplication, or verified delivery. |
| E5 / US-5.5 | Blocked | Write-back explicitly disabled | No approved interface, write-back, conflict resolution, or source receipt. |
| E6 / US-6.1–6.3 | Blocked | UI states reporting and exposure are not configured | No approved formula/inputs, cohort, baseline, observed outcomes, permission-aware aggregates, or attribution. |
| E7 / US-7.1 | Blocked | Server binds to loopback only | No authentication, role/loan-scope authorization, tenant isolation, export controls, or production denial testing. |
| E7 / US-7.2 | Partial local demo | Supported local actions/config/read events are recorded | No tamper-resistant audit, comprehensive event coverage, role-protected audit access, or agreed retention. |
| E7 / US-7.3 | Blocked | No document contents are used in synthetic demo | No configured retention, deletion, lender-approved export controls, or privacy acceptance. |
| E8 / US-8.1 | Partial | Some local settings are versioned; required safety settings cannot be disabled | No full threshold/SLA/routing configuration, approval, activation history tied to alerts, or operational use. |
| E8 / US-8.2 | Partial | Feedback category/note is stored and does not alter results | No production identity/result-run linkage, feedback-review queue, or authorized release lifecycle. |
| E8 / US-8.3 | Blocked | No performance dashboard for real outcomes | No authorized performance comparison, evaluation corpus, or governance/versioned model validation. |

**Acceptance rule:** Do not report a blocked story as passed because a static screen contains similar text. Do not report a partial story as lender-pilot accepted without its missing conditions being implemented, tested, and approved.

## 6. Future lender-pilot test stages and release gates

These are planned test stages, not currently runnable against real lender systems.

### Gate 0 — Scope and test-data approval

- Named lender operations, underwriting governance, data/integration, security/privacy, and analytics owners.
- Approved pilot cohort, fields, source ownership, supported products/scenarios, checks, overlays, review triggers, and metric definitions.
- Synthetic or lender-approved de-identified test corpus with provenance and expected outcomes.
- Authoritative GSE source access/licensing and effective-version handling approved before check validation.

**Block release** if any prerequisite is unresolved for the feature being enabled.

### Gate 1 — Contract, integration, and reconciliation

- Contract tests for authorized LOS/DMS payloads, identifiers, schema evolution, duplicates, out-of-order changes, missing values, conflicts, failed sync, retry, and reconciliation.
- Compare sampled counts and field values with lender-designated source-of-truth records.
- Verify stale/partial/failed sync visibly degrades current-state and screening outputs.
- Verify no write-back occurs unless exact semantics, fields, user authorization, idempotency, and source confirmation are approved.

### Gate 2 — Guideline screening validation

- Underwriting governance approves each rule/check, source, effective dates, overlays, required evidence, output vocabulary, and reviewer path.
- Use an independently reviewed case matrix for normal, boundary/effective-date, unsupported, missing, stale, conflicting, contradictory, and ambiguous inputs.
- Check expected outcomes and citations against authoritative approved content; independently review false clear and false issue cases.
- Verify reruns append history, preserve input snapshot/source/check version, and never mutate the original result.
- Verify no screen presents a final loan decision or guarantee.

No GSE check may be enabled for lender use until this gate has recorded approval and regression evidence.

### Gate 3 — Security and privacy

- Test authenticated roles and loan/team scope for list, search, details, actions, review queue, reports, audit, exports, and notifications.
- Verify tenant isolation, least privilege, secret handling, data minimization, encryption controls, retention/deletion, support access, audit integrity, incident handling, and backup/recovery according to lender-approved requirements.
- Verify unauthorized access is denied and recorded without leaking sensitive information.

No real borrower data may be loaded before the lender’s security/privacy owners approve the environment and controls.

### Gate 4 — End-to-end user workflow and operational acceptance

- Exercise sync → freshness/quality → supported check/risk → action/review queue → assign/escalate → acknowledge/resolve → audit/report.
- Inject integration outage, stale/partial data, notification failure, duplicate event, and source conflict; verify safe visible behavior.
- Operations, processing, underwriting, compliance/quality, and pilot sponsor review the workflows and wording.
- Document defect triage, support owner, rollback, user training, and go/no-go approval.

### Gate 5 — Pilot measurement

- Agree cohort, baseline period, measurement window, numerators, denominators, exclusions, data sources, targets, and attribution caveats before the pilot starts.
- Reconcile cohort and outcomes with lender data owners.
- Report observed operational/business measures separately from estimates; disclose missingness and limitations.
- Continue, expand, adjust, or stop only through documented sponsor review.

## 7. Defect severity and stop-ship rules

- **Critical / stop immediately:** any exposure of borrower data, unauthorized access, false claim of a live connection/current data, a stale/unsupported case displayed as a valid clear screen, unintended write-back, or output presented as a final credit/underwriting decision.
- **High / block affected release:** incorrect or missing source/version/evidence lineage, incorrect action ownership/status persistence, misleading risk/freshness state, broken review disposition audit, or core route/API unavailable.
- **Medium:** a non-critical workflow or display defect with a clear workaround that does not affect safety, data truthfulness, or pilot decision-making.
- **Low:** cosmetic issue with no material usability or accessibility impact.

These are severity categories, not service-level or numeric quality guarantees. Lender release authority may impose stricter thresholds.

## 8. Current execution record

Last recorded implementation validation:

- `python3 -m py_compile decisionai_server.py test_decisionai_server.py test_live_smoke.py mock_integration_harness.py test_mock_integration_harness.py` — passed.
- `python3 -m unittest -v test_decisionai_server.py test_mock_integration_harness.py` — API and mock connector tests passed.
- `python3 mock_integration_harness.py` — synthetic LOS/DMS failure scenarios passed.
- `python3 test_live_smoke.py` against `http://127.0.0.1:8765` — 10 read-only smoke checks passed.
- Browser smoke checks exercised route navigation, action create/resolve, human-review disposition, feedback, local setting updates, and connection-draft creation; later browser checks confirmed the final synthetic-data, disconnected-integration, and inert-guideline disclosures.
- The complete manual walkthrough in Section 4 has not been signed off as a formal user-acceptance run.

These checks do not imply that all backlog acceptance criteria pass. Re-run the commands in Section 3 after code changes and record new results here or in the team’s test-run system.
