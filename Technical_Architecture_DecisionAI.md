# DecisionAI — Logical Technical Architecture

**Audience:** Pilot lender, product, engineering, integration, operations, underwriting governance, and security stakeholders  
**Status:** Proposed logical architecture for lender validation; not a vendor, deployment, or regulatory decision

## 1. Architecture summary

DecisionAI is an operational intelligence and workflow layer over a lender’s existing loan origination system (LOS) and document management system (DMS). It ingests a minimum approved set of pipeline facts and evidence references, normalizes them, runs freshness-aware operational risk calculations and a limited set of governed guideline screens, and presents explainable issues and actions to authorized lender staff.

The lender’s LOS/DMS remain systems of record. DecisionAI does not replace them, make a final underwriting or credit decision, approve/deny a loan, or guarantee GSE eligibility or compliance. Where an approved write-back is not available, actions remain explicitly in DecisionAI and are not represented as changes to a lender system. Ambiguous, unsupported, stale, conflicting, or insufficiently evidenced cases are surfaced for qualified human review.

The MVP should favor a modular logical architecture with a small number of independently testable capabilities, clear audit lineage, and configurable connectors. Physical services, technologies, hosting, identity provider, integration cadence, and vendor-specific interfaces remain choices for discovery and lender approval.

## 2. Goals, constraints, principles, and assumptions

### Goals

- Give operations and underwriting staff a current-enough, explainable view of pipeline risk, blockers, condition aging, close/lock timing, and ownership.
- Support a lender-approved, limited set of versioned Fannie Mae and Freddie Mac (GSE) screening checks, with evidence and source/version traceability.
- Route actions, alerts, and uncertain cases to lender-designated people or teams, without displacing existing accountable decisions.
- Make source freshness, data quality, uncertainty, financial-estimate assumptions, and system-of-record boundaries visible.
- Enable audit and pilot measurement: what data and rule version were used, what the system showed, what a user did, and what outcome was later observed.
- Start with read-oriented integrations and allow lender-approved write-back only as a separately governed capability.

### Constraints and non-goals

- Do not assume or select an LOS/DMS vendor, licensed GSE content source, cloud/provider, deployment topology, identity service, or integration protocol.
- Do not assume access rights to guideline content or document content. Access, licensing, redistribution, effective dates, and citation behavior require approval.
- Do not implement comprehensive guideline coverage, a full policy engine, standalone generic AI document review, a borrower portal, autonomous recovery, or full LOS replacement in the pilot.
- No score or rule result is a final underwriting/credit decision, approval, denial, exception decision, or guarantee of GSE compliance.
- No quantitative availability, latency, recovery, or operating-service guarantees are specified here. The lender and product team must set measurable targets and support expectations.
- Retention, privacy, security, and audit controls must be agreed with the lender before production borrower data is loaded; this document makes no regulatory conclusion.

### Principles

1. **Assist, never decide:** separate operational prioritization from guideline screening and human underwriting judgment.
2. **Evidence before inference:** every material result points to its inputs, source, timestamp, and limitations; missing data is not silently treated as a fact.
3. **Fail visibly and safely:** stale feeds, conflicts, unsupported scope, and failed checks remain visible states, not green/clear defaults.
4. **Preserve provenance:** retain immutable run/result history; corrections and reruns append rather than overwrite.
5. **Least privilege and minimal data:** ingest only fields and evidence references necessary for the agreed pilot; restrict access by role and lender-approved loan scope.
6. **Keep the lender’s system of record authoritative:** avoid hidden divergent state and make write-back semantics explicit.
7. **Make operational configurations governed:** thresholds, mappings, overlays, scenario scope, and routing are versioned, attributable, and reviewable.
8. **Separate observed facts from estimates:** financial exposure and pilot outcomes disclose inputs, assumptions, missingness, and attribution limits.

### Assumptions to validate with the pilot lender

- The lender can authorize access to the minimum active-pipeline fields and relevant DMS metadata/evidence references.
- The lender identifies owners for source-of-truth decisions, integration/security approvals, guideline governance, actions, escalation, and pilot outcomes.
- The exact pilot cohort, products/scenarios, source/version method, overlays, risk taxonomy, thresholds, action SLAs, refresh cadence, and baseline measures are not yet fixed.
- Document contents need not be copied into DecisionAI by default. Whether users follow a secure source-system reference or provide specifically approved extracts is a lender decision.
- Identity, network boundaries, data residency, support access, retention/deletion, and incident handling are deployment-specific decisions.

## 3. Logical component architecture

### Components and responsibilities

| Component | Responsibility and boundary |
|---|---|
| **Lender source systems** | LOS owns loan workflow/status and lender-designated loan fields; DMS owns documents and metadata. Exact ownership and permitted reads/writes are lender-defined. |
| **Integration adapters** | Isolate source-specific authentication, extraction, pagination/change detection, field mapping, rate/volume handling, retries, and approved write-back. No vendor-specific contract is assumed. |
| **Ingestion and reconciliation** | Accepts snapshots/deltas/events, validates schema and identifiers, deduplicates idempotently, records source watermarks, and flags conflicts or gaps. |
| **Canonical loan store** | Holds the pilot’s normalized, access-controlled operational entities and provenance. Retains only approved data and evidence references. |
| **Data quality and freshness service** | Evaluates required-field completeness, validity, cross-source consistency, staleness, and supported-scenario eligibility; exposes quality states to all consumers. |
| **Guideline content and configuration registry** | Stores approved source/version metadata, licensed/authorized content references, check definitions, lender overlays, effective periods, approvals, and activation history. |
| **Guideline screening engine** | Executes deterministic, testable checks only for enabled supported scenarios; emits screening findings with evidence lineage, or explicit not-run/review outcomes. |
| **Operational risk and exposure engine** | Derives operational risk level/score, confidence/data sufficiency, blocker reasons, and transparent exposure estimates from approved facts and configured assumptions. It does not interpret the guideline screen as a lending decision. |
| **Workflow and routing service** | Creates/assigns actions, human-review items, escalation records, acknowledgements, and resolution history according to lender-approved routing and thresholds. |
| **Alert delivery adapter** | Delivers in-product or lender-approved notifications, tracks delivery/acknowledgement, deduplicates repeat alerts, and surfaces delivery failure. Channel choice is open. |
| **User experience and logical API** | Dashboard, loan detail, action queue, admin/configuration, review queue, and reports. All reads and mutations are permission-checked server-side. |
| **Audit and observability** | Captures material access, data lineage, check/risk runs, configuration changes, user decisions/actions, integration health, errors, and delivery status. Audit records are protected from ordinary user modification. |
| **Pilot analytics/reporting** | Aggregates appropriately authorized operational and outcome measures, explicitly distinguishing observed data from estimates and documenting cohort/denominators/limitations. |

### Component/data-flow diagram

```mermaid
flowchart LR
  subgraph L["Lender-controlled boundary"]
    LOS["LOS<br/>loan status, milestones, conditions"]
    DMS["DMS<br/>document metadata and evidence"]
    Staff["Lender staff<br/>ops, processor, LO, underwriting"]
    IdP["Lender-approved identity service"]
  end

  subgraph C["DecisionAI logical boundary"]
    UX["Dashboard, loan detail,<br/>action and review queues"]
    API["Application API<br/>authorization and validation"]
    AD["LOS/DMS adapters"]
    ING["Ingestion, reconciliation<br/>and data quality"]
    CAN["Canonical loan and evidence<br/>reference store"]
    REG["Guideline/source registry<br/>and lender configuration"]
    GSE["Versioned guideline<br/>screening engine"]
    RISK["Operational risk and<br/>exposure engine"]
    WF["Workflow, routing<br/>and alert service"]
    AUD["Audit, monitoring<br/>and pilot reporting"]
  end

  LOS -->|"authorized read / approved delta"| AD
  DMS -->|"authorized metadata/reference"| AD
  AD --> ING --> CAN
  CAN -->|"quality-qualified facts"| GSE
  REG --> GSE
  CAN --> RISK
  GSE -->|"screening results + lineage"| WF
  RISK -->|"risk reasons + confidence"| WF
  WF --> API
  CAN --> API
  Staff --> UX --> API
  IdP -. "identity / claims" .-> API
  API --> AUD
  ING --> AUD
  GSE --> AUD
  RISK --> AUD
  WF --> AUD
  WF -. "optional, approved notifications" .-> Staff
  WF -. "optional, explicitly approved write-back" .-> AD
```

### System context and trust boundaries

1. **Lender systems boundary:** LOS/DMS data is lender-controlled. Connector credentials, network path, permitted fields, document access, and any write-back must be approved and scoped. Source systems remain authoritative for their designated fields.
2. **Integration boundary:** Adapter payloads are untrusted until authenticated, schema-validated, mapped, and associated with a lender/source identity. Treat malformed, duplicate, replayed, partial, late, and conflicting updates as normal failure cases.
3. **DecisionAI borrower-data boundary:** Canonical records, evidence references, check results, actions, and logs contain sensitive loan/borrower context. Isolate lender/tenant data; enforce authorization on every API and export; minimize identifiers and avoid copying document contents unless specifically approved.
4. **Guideline-content boundary:** Source text, citations, and licensed material may have access and redistribution restrictions. Store only approved content or references; do not make a citation link or internal excerpt visible to a user lacking permission.
5. **User/identity boundary:** Authenticate users through a lender-approved mechanism. Treat roles and loan/team scope as authorization attributes, not UI-only filters. Recheck permissions for search, alerts, drill-down, exports, and mutations.
6. **Notification boundary:** Outbound notices should contain the minimum borrower/loan detail needed to direct an authorized user to the secure application; avoid sending sensitive evidence in an unapproved channel.
7. **Operations boundary:** Administrative/support access, logs, backups, and pilot analytics can expose sensitive information and must follow lender-approved controls and retention rules.

## 4. Data architecture

### Canonical entities

The model below is logical; fields, identifiers, cardinality, retention, and source ownership need lender validation. Use stable internal IDs plus source-system identifiers scoped to lender and source. Store timestamps with timezone/UTC normalization and preserve original source timestamps where available.

| Entity | Core attributes and relationships |
|---|---|
| **Lender / Tenant** | Tenant identity, pilot scope, status, approved configuration references. Enforces data isolation. |
| **SourceSystem / IntegrationConfig** | Logical source role (LOS/DMS), connector status, field mapping version, allowed scopes, last successful sync/watermark, error state. Secret material is held outside ordinary business records. |
| **Loan** | Internal loan ID, source identifiers, minimum approved loan attributes, product/program classification where available, current lifecycle status, branch/team/owner references, source and ingestion timestamps. Avoid unnecessary direct identifiers. |
| **Milestone** | Loan ID, milestone type (application, underwriting submission/decision, closing), planned/actual date, source, observed time, validity and provenance. |
| **Condition / Issue** | Loan ID, source condition ID, type/category, description or minimized label, status, issued/updated/resolved dates, owner, age, source, duplicate/stale/conflict flags. |
| **EvidenceReference** | Loan/condition/check link, DMS reference or permitted URI/token, document type/metadata, source, availability/readability state, observed timestamp, relevant page/section locator if authorized. It is not necessarily a document copy. |
| **Verification / CollateralStatus** | Loan ID, allowed status/date attributes for appraisal, title, employment/income/assets/credit or other approved categories, source and evidence references. Scope depends on pilot needs and lender permissions. |
| **Lock / ClosingExposureInput** | Closing date, lock expiration, loan amount/funded-volume input if approved, relevant status, source timestamp, and whether value is observed, assumed, or missing. |
| **DataQualityFinding** | Entity/field, finding category (missing, invalid, stale, conflicting, unmapped, duplicate), source(s), severity, first/last observed time, resolution state. |
| **GuidelineSourceVersion** | GSE/source identifier, title/reference, version/effective period, access/license status, source locator/content hash where permitted, approval owner/status/date. |
| **CheckDefinitionVersion** | Check ID, scenario/scope, rule package version, source version, required inputs, expected evidence, output vocabulary, test cases, reviewer/approval, activation period. |
| **LenderOverlayVersion** | Separately authored/approved lender policy configuration, scope/effective period, owner, version, and change history. Never label this as a GSE requirement. |
| **CheckRun / CheckFinding** | Loan, check and overlay versions, input snapshot references, evidence references, result state, reason codes, execution time, software/rule version, source lineage, confidence/limitations. Reruns append. |
| **HumanReview / Disposition** | Finding or loan link, queue/reviewer, trigger, assigned and reviewed times, disposition, rationale, reviewer identity, and any follow-up. Does not rewrite the automated result. |
| **RiskAssessment** | Loan, score and band, risk level, contributing reason codes/weights as configured, confidence/data sufficiency, model/config version, input snapshot/time, next-action suggestion, run time. Separate from check result. |
| **Action / Alert** | Loan and issue/finding link, action type, owner/team, creator, due/SLA, status, priority, trigger/version, notification/delivery/acknowledgement/resolution history. |
| **ExposureEstimate** | Loan/action, estimate type, amount/value, calculation/config version, inputs and assumptions, missingness, calculation time, display disclaimer. |
| **AuditEvent / Feedback / PilotOutcome** | Actor/system, timestamp, object/action, before/after or references, reason, correlation ID; user feedback; outcome observations tied to cohort/window and source. Protect from ordinary user edits. |

### Ingestion, synchronization, and reconciliation

- **Bootstrap:** Agree a pilot cohort and minimum-field map; establish authorized access and a baseline snapshot; reconcile source counts and representative records with lender data owners before enabling relied-upon dashboards or checks.
- **Incremental synchronization:** Prefer source-supported change events where available, supplemented by an agreed periodic reconciliation/snapshot approach. The actual cadence and mechanisms are lender/system-dependent. Persist per-source checkpoints/watermarks and ingestion outcomes.
- **Idempotency and ordering:** Identify source records by tenant + source + stable source ID. Repeated deliveries should not create duplicate state. Use source sequence/version or update time where reliable; retain receipt time and detect out-of-order changes rather than assuming last arrival wins.
- **Cross-system linkage:** Map DMS evidence to a loan through lender-approved stable identifiers. Do not infer identity based on weak or ambiguous matches; mark unmatched or multiple matches for reconciliation.
- **Source-of-truth:** Define ownership field-by-field (e.g., pipeline status and conditions may be LOS-owned; document metadata DMS-owned). If sources disagree, preserve both values and surface a conflict unless the lender has approved a resolution rule.
- **Deletes and closures:** Agree how source deletions, withdrawn/closed/funded loans, and cohort removal are represented, retained, or purged. Preserve permitted historical audit lineage without retaining unnecessary borrower data.
- **Write-back:** Read-only is the safe default. Any action/task write-back requires separate approval of exact fields, allowed transitions, permissions, idempotency key, conflict handling, source confirmation, retry policy, and audit. A local action is never described as synchronized unless confirmed by the source.

### Data quality, freshness, and stale-state behavior

For each source record retain **source_updated_at**, **received_at**, **processed_at**, and last successful sync watermark where available. Derive a visible freshness state (current per lender-agreed threshold, aging, stale, unavailable, or unknown); thresholds are configuration decisions, not assumed constants.

Validate requiredness, types/ranges, dates, status vocabularies, identifier uniqueness, supported scenario classification, cross-field consistency, and cross-source conflicts. Each result should identify its relevant input snapshot and quality findings. Data quality can block a guideline check or reduce risk confidence; do not silently substitute defaults.

If a critical field is missing, invalid, stale, or contradictory:

- Mark the affected check **insufficient data**, **human review required**, or **not evaluated** with a reason; do not emit a favorable pass-like result.
- Mark the risk assessment’s confidence/data sufficiency and the affected inputs; do not represent old data as current.
- Continue showing unaffected operational context, with clear freshness caveats.
- Suppress or qualify alerts that depend on unreliable fields; expose sync and data-quality issues to integration administrators.
- Reprocess on corrected data, append a new result, and retain prior run history.

## 5. GSE guideline check and human-review architecture

### Governed check lifecycle

1. **Source registration:** Lender/product governance identifies the authoritative GSE source, permissible access/use, applicable version/effective date, citation behavior, and owner. No source or license is presumed.
2. **Scenario/check definition:** Define the narrow supported product/scenario, required canonical facts and evidence, rule behavior, reason codes, unsupported states, test examples, and reviewer. Keep lender overlays in a separate versioned configuration layer.
3. **Review and activation:** Underwriting governance reviews content interpretation and test cases; product/engineering reviews implementation and regression results. A check cannot run operationally without approved source/version, configured inputs, review path, and activation record.
4. **Applicability resolution:** For each loan, resolve supported scope and applicable effective version using lender-approved rules and available facts. If applicability is uncertain or no approved version matches, do not select a convenient default—route for review.
5. **Evaluation:** Run deterministic, inspectable rules over a captured input snapshot and referenced evidence. The MVP should avoid opaque generative interpretation as the authority for rule outcomes. Any later assistive extraction must show source evidence, confidence/limitations, and human confirmation where material.
6. **Result and traceability:** Record rule/check version, GSE source/version, separate overlay version if applicable, system/software version, input snapshot, evidence references, outcome, reason codes, execution time, and quality limitations.
7. **Human disposition:** Route ambiguous, unsupported, exceptional, or potential-deviation cases to an authorized underwriting reviewer. Store reviewer, disposition, rationale, and timestamp as a separate event; a disposition does not rewrite the original automated finding.
8. **Change and retirement:** Publish changes as new versions with effective dates, approvals, test evidence, activation/retirement windows, and rollback path. Existing results remain tied to the version that produced them; reruns use the currently approved version and append a new record.

### Result vocabulary and boundaries

Use clearly non-decisional outcomes, for example:

- **No potential issue identified by this configured screen** (not a compliance guarantee).
- **Potential issue identified** (not a determination that a loan is ineligible).
- **Insufficient data/evidence**.
- **Human review required**.
- **Not evaluated — unsupported scenario or no applicable approved version**.
- **Execution unavailable** (technical failure; not equivalent to a substantive result).

Show source/version and evidence context beside the finding. Distinguish **GSE requirement**, **lender overlay**, **data-quality issue**, and **operational risk signal** in labels, filters, APIs, and reports. Never combine these into a single “approved/denied/compliant” outcome. Final underwriting decisions, exceptions, and credit decisions remain with qualified lender staff and their existing governed process.

### Guideline screening sequence

```mermaid
flowchart TD
  A["Loan snapshot + provenance"] --> B{"Fresh, valid inputs?"}
  B -- "No" --> Q["Insufficient data / human review<br/>record quality reasons"]
  B -- "Yes" --> C{"Scenario supported?"}
  C -- "No / uncertain" --> N["Not evaluated / review queue"]
  C -- "Yes" --> D{"Approved source version<br/>and check active?"}
  D -- "No" --> N
  D -- "Yes" --> E["Run versioned deterministic check"]
  E --> F["Screening finding + evidence refs<br/>+ source/version + run lineage"]
  F --> G{"Ambiguous, potential deviation,<br/>or configured exception?"}
  G -- "Yes" --> H["Human review queue"]
  G -- "No" --> I["Show screening result<br/>with non-decisional wording"]
  H --> J["Append reviewer disposition<br/>and rationale; retain check result"]
```

## 6. Risk scoring, action routing, alerts, exposure, and audit

### Operational risk scoring

The risk engine answers operational prioritization questions, not creditworthiness. The MVP should begin with a transparent, deterministic and lender-reviewable score or rules-based ranking using agreed operational factors such as condition age/status, days since activity, missing documentation/verification, appraisal/title status, close-date proximity, lock expiration, unresolved blockers, and data freshness. Exact weights, thresholds, confidence bands, and supported factors are lender/product validation items.

Each assessment stores:

- score, risk band (low/medium/high/critical), and confidence/data-sufficiency indicator;
- reason codes and plain-language explanation, with input values/timestamps and contribution where applicable;
- likely blocker categories and a suggested operational next step/owner;
- model/rules/config version and exact input snapshot/time.

Do not present a score as causal or as a probability unless a validated, approved model actually supports that interpretation. If data is insufficient, expose that limitation and avoid false precision. Feedback is an investigation signal, not an automatic model/rule change. Calibrated predictive models, if considered later, require separate validation, governance, monitoring, and lender approval.

### Action routing and alerts

Translate configured issue categories and risk/timing thresholds into **suggested** actions and routes (processor, loan officer, underwriting manager, closing team, branch operations, or another lender-defined queue). Route configuration is versioned. An authorized user can assign/reassign, set due/SLA, acknowledge, escalate, resolve, or reopen; record actor/time/reason and preserve each transition.

Alerts should reference the triggering loan/issue, reason, urgency, relevant source freshness, owner, and secure deep link. Deduplicate repeated triggers and support configurable reminders/escalations; acknowledgment is not resolution. Delivery failures and retries are visible. Notification destination/channel and allowable message content require lender approval.

### Financial exposure estimate

Estimate is a prioritization aid, not guaranteed revenue, loss, or causal impact. Use only lender-approved inputs and a documented, versioned formula. Display loan amount or expected funded volume where approved, days to close/lock expiration, assumed revenue-at-risk or delay-cost inputs, output, missing/assumed values, calculation version/time, and a clear “operational estimate” label. Do not imply a loan will be lost or recovered. Aggregate only permission-eligible loans and disclose exclusions/data sufficiency.

### Audit trail

Append tamper-resistant (from ordinary user modification) events for source sync and mapping/config changes; relevant loan data access; guideline and risk runs; source/rule/overlay versions; evidence references; action and alert transitions; reviewer dispositions; user feedback; exports; permission denials; and administrator actions. Events should include actor/system identity, tenant, timestamp, object and action, correlation ID, relevant before/after references, and outcome. Avoid duplicating sensitive payloads into logs; use controlled references and approved retention. Audit access itself is permission-controlled and logged.

## 7. Key logical interfaces and event contracts

These are conceptual contracts, not vendor-specific endpoints or protocols. A versioned API or message envelope should include `contract_version`, `tenant_id`, `source_system_id` (when applicable), stable object IDs, event/record ID, `occurred_at`, `received_at`, `correlation_id`, and idempotency semantics. Define schema evolution and reject/quarantine incompatible payloads rather than guessing.

| Interface/event | Logical request or payload | Expected behavior |
|---|---|---|
| **Source snapshot/delta ingestion** | Source role, source record IDs, mapped loan/milestone/condition/status fields, source timestamps/version, permitted evidence metadata/references, deletion/change marker. | Authenticate connector; validate schema and authorization; idempotently upsert; retain provenance; return accepted/rejected/duplicate counts and per-record errors. |
| **Source change notification** | Changed source entity ID(s), change version or time, event ID, event time. | Treat notification as a change hint; retrieve/confirm authorized data via adapter; tolerate duplicates and out-of-order delivery; reconcile with snapshots. |
| **Sync status** | Source/config ID, run ID, watermark, start/end, result, record counts, freshness, quality findings, retry/error category. | Expose last successful sync separately from attempted sync; never mark failed/partial sync as a successful refresh. |
| **Loan query / detail** | Authorized user context; filters for status, risk band, owner/team, close window, issue type, freshness; pagination/sort. | Enforce row/field scope server-side; return freshness, source attribution, score explanation, check states, actions, and permission-appropriate evidence links. |
| **Guideline check request/result** | Loan ID and captured input snapshot; requested supported check/scope. Result: run ID, outcome vocabulary, check/source/overlay versions, evidence refs, reasons, timestamps, quality state, human-review trigger. | Enforce active approved scope and version applicability; append result; unsupported/ambiguous inputs produce explicit not-run/review outcomes. |
| **Risk assessment** | Loan ID, input snapshot and configured model version. Result: score/band, confidence/data sufficiency, reason codes, explanations, next-action suggestion, version/time. | Idempotent or run-identified; retain versioned snapshots; do not return an underwriting decision. |
| **Action/alert mutation** | Loan/issue, action type, assignee/team, due/SLA, status transition, actor, reason, idempotency key. | Authorize transition and assignee; append audit event; return authoritative local status and optional separate source write-back status. |
| **Review disposition** | Check finding, reviewer identity, disposition, rationale, time, follow-up link. | Require reviewer authorization; append separately; never alter original automated output. |
| **Approved write-back** | Explicit source record, allowed field/transition, expected source version, idempotency key, actor/approval. | Disabled unless lender approves exact semantics; return confirmed/rejected/pending status and source reference; handle conflict and retry safely. |
| **Pilot report** | Approved cohort, period, metric definition, grouping, data sufficiency filters. | Permission-aware aggregation; return denominator, exclusions, source, observed/estimated label, and known limitations. |

Canonical event concepts include `SourceRecordChanged`, `SyncCompleted`/`SyncFailed`, `DataQualityChanged`, `GuidelineCheckCompleted`, `RiskAssessmentCompleted`, `HumanReviewRequested`/`DispositionRecorded`, `ActionCreated`/`ActionTransitioned`, `AlertDeliveryFailed`/`Acknowledged`, and `ConfigurationVersionActivated`. Persist or otherwise durably account for work before acknowledging it; consumers should be safe under retry and duplicate delivery.

## 8. Key user workflows

### 8.1 Integration setup

1. Lender integration/security owners choose systems, interface, permitted read fields, document reference/content access, data scope, identity model, refresh approach, and approved environment.
2. Integration administrator configures connector credentials through an approved secret-management process, establishes least privilege, maps source fields to canonical entities, and records source-of-truth rules.
3. Run a connection test and sample ingestion using approved test/representative data; review field mappings, identifiers, access boundaries, and source reconciliation.
4. Resolve unmapped, missing, duplicate, and conflicting records; agree freshness and failure behavior.
5. Enable the pilot cohort only after lender approval. Show connector status, last successful sync, freshness, quality exceptions, and support instructions.

### 8.2 Pipeline refresh

1. Scheduled/event-triggered adapter receives or fetches a source change; a reconciliation snapshot detects missed changes.
2. Ingestion validates contract, tenant/source, IDs, timestamps, and authorized scope; deduplicates and records watermark.
3. Mapping/upsert retains source provenance. Conflicting source values remain visible unless a documented resolution rule applies.
4. Data quality/freshness is recalculated. Changed facts trigger risk/check recalculation only for relevant affected loans/checks.
5. Successful refresh updates the loan view and derived results; partial/failed refresh is clearly displayed and operationally monitored.

### 8.3 GSE check

1. User opens loan detail and sees source freshness, scenario classification, and current supported scope.
2. Check orchestration verifies required inputs, scenario applicability, approved source/check version, evidence references, and lender overlay version.
3. Engine records a versioned screening result and traceable reasons/evidence. Unsupported, stale, conflicting, ambiguous, or failed execution receives a distinct state.
4. Potential deviations and uncertain cases enter the human review queue. The UI states that the check is assistive and not a final decision or compliance guarantee.
5. Reviewer validates evidence and records a separate disposition/rationale. The original automated result remains unchanged.

### 8.4 Daily operations and triage

1. Operations manager views active pipeline counts, risk bands, high-risk near-close/lock files, top blocker categories, team ownership, and data-freshness status.
2. Queue sorting uses lender-approved urgency and priority; filters respect assigned loan scope.
3. User opens a loan to inspect risk reasons, conditions, last activity, close/lock dates, check/review state, evidence references, and operational exposure assumptions.
4. Manager assigns or escalates the next action. Processor/loan officer works the queue and records status or follows through in the system of record.
5. Dashboard recomputes when source updates or user actions arrive; users can see what changed and when.

### 8.5 Human review

1. Review queue groups cases by trigger (unsupported scenario, missing/conflicting evidence, potential deviation, version ambiguity, or user escalation).
2. Reviewer sees the original finding, exact rule/source version, input snapshot, evidence references, freshness/quality issues, and history.
3. Authorized reviewer records disposition, rationale, and follow-up. A disposition is not itself a loan approval/denial and does not alter source data.
4. Follow-up may create an action or return a corrected-data request to the responsible operations user; any source update is confirmed via the next sync or approved write-back receipt.

### 8.6 Alert and action resolution

1. A versioned threshold/routing rule detects an eligible trigger (e.g., high operational risk near close, lock nearing expiration, aged condition, inactivity, or review need).
2. Workflow service creates or updates a deduplicated action/alert, assigns the configured role/team, records trigger context and rule version, and attempts approved delivery.
3. Recipient acknowledges; acknowledgment does not resolve the underlying blocker. Failed delivery is visible and retried per approved policy.
4. User completes, reassigns, escalates, or resolves the action with status and rationale. Resolution is local unless source synchronization is explicitly approved and confirmed.
5. Reassessment records whether risk changed; history preserves the initial trigger and subsequent outcome.

### 8.7 Guideline updates

1. Governance identifies a new/changed authoritative source and confirms access, effective date, and affected pilot scenarios.
2. Create new source/check/overlay versions; review impact, applicability dates, test cases, evidence requirements, wording, and rollback/retirement plan.
3. Underwriting governance approves content interpretation; engineering validates implementation and regression suite.
4. Activate under controlled configuration with actor, timestamp, effective interval, and version. Existing runs remain immutable.
5. Re-run affected files as appropriate and surface the new run alongside prior results; unresolved applicability moves to review.

### 8.8 Pilot reporting

1. Pilot/product and lender data owners approve cohort, time window, metric definitions, denominators, data sources, and exclusions.
2. Analytics service aggregates operational measures (e.g., condition age, action response/completion, alert review, manual monitoring time if collected) and agreed business outcomes where reliable.
3. Reports distinguish observed measures from operational estimates; show missingness, cohort coverage, and attribution limitations.
4. Authorized leaders review results with underwriting/operations context; feedback informs governed changes but does not automatically alter rules or scores.

## 9. Security, privacy, observability, reliability, deployment, and testing

### Access control and privacy

- Use the pilot-approved authentication mechanism; apply role-based and lender-approved loan/team scope at the service/API layer. Suggested roles include integration administrator, operations manager, processor/loan officer, underwriting reviewer/manager, executive read-only, and audit reviewer, subject to lender confirmation.
- Enforce tenant and object authorization across list, search, detail, bulk operations, report, notification, export, and write-back paths. Avoid relying on hidden UI fields.
- Minimize borrower identifiers and sensitive fields. Do not ingest full documents by default; use approved references and least-privilege retrieval. Avoid sensitive data in logs and notifications.
- Agree encryption, key/secret custody, network access, support access, retention/deletion, backups, export controls, incident response, and pilot exit procedures with the lender and deployment owners.
- Audit material reads/exports and mutations, restrict audit access, and prevent ordinary users from changing audit history. Define retention and audit integrity mechanisms for the chosen platform.

### Observability and operations

Provide dashboards/alerts for connector health and last successful sync, source watermark lag, ingestion volume/rejections, duplicate/conflict rates, freshness/completeness, rule execution and unsupported/review rates, scoring distribution, alert delivery/acknowledgement failures, workflow aging, application errors, access denials, and background processing backlog.

Use correlation IDs across sync → canonical update → check/score → action/alert so support can trace a user-visible issue without logging unnecessary borrower payloads. Metrics and logs must be access-controlled, privacy-reviewed, and retained per lender agreement. Operational runbooks should identify owner, severity/escalation path, safe degraded behavior, reprocessing/reconciliation steps, and user communication.

### Error handling and reliability

- Classify transient connection/timeouts, authentication/authorization failures, schema/mapping errors, rejected/duplicate data, conflicts, rule/configuration errors, and notification failures.
- Retry transient/idempotent operations with bounded policy and observable status. Do not blindly retry non-idempotent source writes.
- Quarantine invalid records/events for diagnosis and controlled replay. Preserve source payload only as necessary and approved.
- Maintain clear per-loan and per-source states: latest successful data, attempted refresh, current result availability, and last known source timestamp.
- On dependency outage, show last-known information with freshness warning; prevent stale data from appearing current and avoid generating false substantive “clear” results.
- Design durable processing/reconciliation and recovery around lender-approved recovery expectations. Define backup, restore, replay, and pilot rollback before production reliance; do not imply a recovery guarantee until it is agreed and tested.

### Deployment considerations

The architecture is deployment-neutral. Select hosting and network topology after lender security, privacy, integration, data-location, identity, support, and operational requirements are known. Decide whether adapters run within a lender-managed network, connect through an approved boundary, or use another sanctioned pattern; do not assume direct inbound access. Separate environments and test data from production borrower data. Gate releases/configuration activation, maintain rollback for code and rule/config changes, and document who operates each component.

### Testing and release gates

- **Unit/rule tests:** data mapping, quality states, freshness thresholds, applicability/version selection, overlay distinction, check outcomes, score reasons/confidence, exposure calculations, workflow transitions, and permissions.
- **Contract/integration tests:** representative authorized connector payloads, schema evolution, identifiers, incremental changes, out-of-order/duplicate updates, retries, source conflicts, approved write-back semantics, and notification outcomes.
- **Reconciliation/data tests:** compare representative records and counts against lender sources; document mismatches and exclusions before reliance.
- **Security/privacy tests:** role/loan-scope access for all paths; export restrictions; secret handling; audit protection; retention/deletion; tenant isolation; security review criteria agreed by lender.
- **End-to-end tests:** refresh → quality → check/risk → queue → assignment → alert → review/resolution → reporting, including degraded integrations and human-review fallbacks.
- **Guideline regression:** fixed, reviewed examples per enabled check and version; test boundary/effective-date cases and unsupported, ambiguous, missing, stale, conflicting, and contradictory evidence.
- **Operational acceptance:** operations and underwriting users validate explanation clarity, queue routing, freshness labels, and non-decisional wording; pilot release gate requires their relevant approvals.
- **Change regression:** any mapping, scoring, guideline, threshold, or routing change is versioned, tested, reviewed by its accountable owner, and observable after activation.

## 10. Architectural decision candidates (ADRs)

These are decisions to document with the lender/team, not decisions made by this architecture.

| Candidate | Proposed MVP default | Trade-off / lender validation |
|---|---|---|
| **ADR-1: System of record and write-back** | LOS/DMS remain authoritative; read-only ingestion initially. | Lowest risk of unintended source mutation, but users may maintain separate operational actions. Validate exact write-back fields and workflow integration separately. |
| **ADR-2: Document handling** | Store permitted metadata and evidence references; do not copy document contents by default. | Reduces data duplication and privacy/retention burden, but may add user steps and depend on source access. Validate reviewer usability and secure link behavior. |
| **ADR-3: Sync strategy** | Use source-supported events where available plus reconciliation snapshots; preserve watermarks and timestamps. | Events can reduce lag but vary by source; snapshots aid recovery but may be less current/efficient. Cadence and freshness thresholds must be agreed. |
| **ADR-4: Guideline execution** | Deterministic, versioned checks for a narrow approved scope; explicit unsupported/review states. | Easier to test and explain, but narrow coverage and ongoing content governance are required. Validate authoritative source and access/license model. |
| **ADR-5: Risk scoring** | Transparent rules/weighted operational factors with reasons and data sufficiency; no opaque prediction required for MVP. | Explainable and practical for initial pilot, but may be less predictive. Any calibrated model needs sufficient validation data and separate governance. |
| **ADR-6: Local workflow vs. LOS tasks** | Track workflow in DecisionAI unless an exact source-system task write-back is approved. | Enables pilot routing sooner; risks duplicate work. Validate daily operating behavior and system-of-record labels. |
| **ADR-7: Action/notification channel** | Secure in-application queue as the authoritative DecisionAI view; optional approved notifications are prompts only. | Avoids exposure in unapproved channels but may reduce timeliness/adoption. Lender decides channels, payload, and escalation behavior. |
| **ADR-8: Tenant/data isolation and deployment** | Require logical tenant isolation and least privilege; choose physical isolation and deployment model after lender review. | Shared logical components may simplify operations; dedicated boundaries may improve control but add complexity/cost. No hosting choice is assumed. |
| **ADR-9: Audit and retention** | Append-only business/audit history with minimized payloads and governed retention/deletion. | Supports traceability, but retention conflicts and data subject handling must be resolved with lender policy and deployment design. |
| **ADR-10: Pilot measures and exposure** | Report observed metrics separately from documented operational estimates. | Prevents false precision; requires lender-approved definitions, financial assumptions, cohort, and attribution caveats. |

## 11. MVP versus later phases

### MVP / pilot foundation

- One lender, agreed cohort, configured roles, limited fields, and source-specific LOS/DMS adapters selected only after discovery.
- Secure, observable, freshness-aware ingestion and canonical loan/condition/milestone/ownership/evidence-reference model.
- Data quality, duplicate/conflict handling, source attribution, and visible sync state.
- Limited approved GSE checks with source/version/evidence traceability, separately versioned lender overlays, test corpus, unsupported states, and human-review queue.
- Explainable operational risk ranking/score with confidence/data sufficiency and blocker reasons.
- Dashboard, loan-level detail, action ownership, audit history, and lender-configured high-risk/close-date/lock/aged-condition alerts.
- Basic operational exposure estimate only after lender-approved inputs/formula; label assumptions and limitations.
- Pilot reporting with defined cohort, denominator, measurement window, data limitations, and observed/estimated distinction.
- Read-only source integration by default; any write-back separately approved and verified.

### Later, contingent on pilot evidence and governance

- Additional LOS/DMS connectors and reusable connector onboarding.
- Broader product/scenario/check coverage only as authoritative source access and lender review permit.
- Expanded lender overlay management, effective-date simulation, and controlled rule change impact analysis.
- Approved write-back and deeper task/condition synchronization with conflict reconciliation.
- More advanced predictive risk models only with representative outcome data, validation, explanation, monitoring, and governance.
- Enhanced exposure/ROI modeling after lender finance validation.
- Additional reporting, portfolio comparisons, workflow automation, and carefully scoped document extraction assistance.
- Multi-lender commercialization and deployment hardening only after isolation, operations, security, support, and repeatability are validated.

## 12. Decisions required before build/release

The following are explicit lender validation points: selected LOS/DMS and authorized interfaces; minimum fields and source-of-truth mapping; cohort and identity/loan-scope model; supported products and guideline scenarios; authoritative guideline content/access and citation rights; overlay ownership and effective dating; review triggers and reviewer roles; refresh cadence and stale thresholds; risk factors, thresholds, confidence behavior, and alert SLAs; financial estimate inputs/formula; allowed document content/reference access; write-back permissions; retention, export, audit, incident, deployment, recovery, and support requirements; pilot baseline, metrics, outcome definitions, and reporting window.

Until approved, represent these as configuration/discovery dependencies—not defaults. The product’s operational and guideline outputs remain assistive, evidence-linked, and explicitly non-final.
