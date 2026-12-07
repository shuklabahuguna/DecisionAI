# DecisionAI Regional Pilot — Implementation Plan

## 1. Purpose and delivery objective

This plan turns the DecisionAI PRD, roadmap, and backlog into a gated implementation sequence for one regional bank or credit union pilot. The pilot will add an operational intelligence and workflow layer over the lender’s existing systems—not replace its LOS or document management system (DMS).

The delivery objective is to help authorized operations and underwriting staff find active loans at risk of missing close, understand the available evidence and blockers, and coordinate timely follow-up. The product may screen agreed scenarios against approved, versioned GSE requirements and surface potential issues, but it **does not make final underwriting, credit, approval, denial, or exception decisions**. Qualified lender staff remain accountable for judgment and underwriting decisions.

The roadmap’s week ranges below are planning envelopes, not commitments or estimates. Sprint boundaries, scope, and dates must be revalidated after discovery and estimation.

## 2. Objectives and assumptions

### Pilot objectives

- Validate the lender problem, pilot cohort, required data, operational workflow, and success measures.
- Deliver a secure, auditable pipeline data foundation from the lender-selected LOS and DMS.
- Provide explainable, freshness-aware loan risk and blocker visibility for a lender-approved pilot scope.
- Enable authorized assignment, action tracking, and escalation without falsely implying that lender systems were updated.
- Establish baseline and pilot measurement sufficient to make an evidence-based continue, adjust, expand, or stop decision.

### Planning assumptions to validate

- One pilot lender will sponsor the work and provide operational, underwriting, technology, security/privacy, and data contacts.
- The lender can authorize access to the minimum pipeline fields and document metadata/evidence references needed for the agreed scenarios.
- The lender and product team will agree the pilot cohort, source-of-truth rules, workflow owners, risk definitions, thresholds, SLAs, baseline, and measurement window before relying on them.
- GSE checks will be limited to scenarios with approved authoritative sources, known effective versions, validated inputs, and a named human-review path. Source access/licensing is unresolved and must be approved; no source or license is presumed here.
- Integration vendors, interfaces, identity provider, deployment model, event/sync capability, and any write-back behavior are not yet selected.
- Revenue-at-risk and delay estimates are operational estimates using lender-approved assumptions, not guaranteed financial outcomes.
- Risk scores and guideline screens are decision support. Unsupported, ambiguous, stale, conflicting, or insufficiently evidenced cases must say so and route to people rather than silently defaulting.

## 3. Workstreams and accountable roles

Named individuals are assigned by the pilot sponsor at kickoff. One person may fill multiple roles, but each decision and approval still needs a named accountable owner.

| Workstream | Accountable role | Core delivery responsibilities |
|---|---|---|
| Pilot outcomes, scope, and prioritization | Product owner / pilot product lead | Own scope, backlog ordering, stage-gate evidence, cohort and measure definitions with lender sponsor. |
| Lender operations and adoption | Lender operations lead / pilot sponsor | Confirm daily workflow, issue taxonomy, owners, escalation paths, training, and operational acceptance. |
| Underwriting and guideline governance | Lender underwriting governance lead | Approve pilot scenarios, source/version interpretation, overlay separation, human-review boundaries, and check acceptance. |
| Integration and data foundation | Engineering/integration lead | Define interfaces, field mapping, sync behavior, source-of-truth rules, data quality, observability, and failure handling. |
| Product engineering and quality | Engineering lead / QA lead | Deliver application, scoring and workflow capabilities; maintain test coverage, release readiness, and defect triage. |
| Security, privacy, and audit | Lender security/privacy lead with product security owner | Approve access, data handling, retention, export, audit, threat/risk review, and production-data entry gates. |
| Analytics and pilot evaluation | Analytics lead with lender data owner | Establish baseline/cohort/denominators, validate data, report observed outcomes and limitations. |
| Change and release authorization | Joint pilot release authority (product lead + lender operations + security; underwriting for guideline scope) | Approve each stage gate and any production/pilot enablement in the relevant control area. |

### Operating cadence

- Weekly product/engineering delivery and dependency review.
- Biweekly pilot-lender operations and underwriting review during discovery and active validation.
- Monthly sponsor review of scope, risks, measures, adoption, and continuation decisions.
- Formal documented gate review at M0–M5; no later phase is considered released solely because its calendar window has elapsed.

## 4. Ordered stages and sprint plan

Use two-week sprints as a planning unit where practical. The phase ranges match the roadmap; phase exits, not dates, authorize progression. Refine story-level acceptance criteria and estimates with the lender before sprint commitment. Backlog IDs refer to the current backlog.

### Phase 0 — Discovery and validation (Weeks 1–4; M0)

**Goal:** Confirm a narrow, measurable pilot and resolve prerequisites that could invalidate integration, guideline checks, or adoption.

| Sprint | Focus and story/epic mapping | Deliverables |
|---|---|---|
| 0.1 | Customer/workflow discovery; E1 / US-1.1, US-1.4; discovery inputs for E2, E6, E8 | Confirmed pilot sponsor and user roles; current-state workflow and blocker taxonomy; candidate cohort and outcome definition; data inventory and initial field map; assumptions, dependencies, and decision log. |
| 0.2 | Pilot scope and governance; E1 / US-1.1–1.4; E8 / US-8.1 planning | Signed pilot scope (lender/products/scenarios/roles); supported vs. unsupported case rules; approved source/version and overlay approach or explicit blocker; human-review triggers and ownership; proposed baseline, measures, and pilot gate checklist. |

**Dependencies:** Lender sponsor and access to operations, underwriting, data, technology, and security stakeholders.

**M0 exit gate:** Pilot use case, cohort approach, required data, workflow owners, limited guideline scope and authoritative-source path, human-review boundary, baseline plan, and security/privacy review plan are documented and approved. Any unresolved source licensing or access issue blocks enabling checks, not discovery or non-GSE data-foundation work.

### Phase 1 — Data foundation and integration (Weeks 5–10; M1)

**Goal:** Establish authorized, observable, trustworthy pipeline data and foundational security before any live operational reliance.

| Sprint | Focus and story/epic mapping | Deliverables |
|---|---|---|
| 1.1 | Integration design and security foundation; E2 / US-2.1, US-2.2; E7 / US-7.1, US-7.3 | Approved interface and minimum-field design for selected systems; credentials/configuration handling; access and retention design; test environment and representative data plan. |
| 1.2 | Common model and initial ingestion; E2 / US-2.3; E7 / US-7.2 | Normalized loan, condition, milestone, ownership, and evidence-reference model; source-to-target mapping; stable internal/source identifiers; initial ingestion with quality checks and audit events. |
| 1.3 | Incremental sync and reconciliation; E2 / US-2.4, US-2.5; E7 / US-7.1–7.3 | Agreed refresh behavior; source and ingestion timestamps; stale-data, duplicate, conflict, and sync-failure states; administrator status and actionable error visibility. |

**Dependencies:** M0 scope; lender interface/data access; approved security/privacy and retention controls; test data and source-of-truth decisions.

**M1 exit gate:** Representative files reconcile to lender sources; required fields and data quality are reviewed by lender data/operations owners; sync failure, stale data, duplicate/conflict, and access-control cases are demonstrated; audit and retention behavior are accepted. Do not describe stale or failed feeds as current or successful.

### Phase 2 — Risk visibility and guideline checks (Weeks 11–18; M2)

**Goal:** Give users a permission-appropriate, explainable view of risk and pilot check results, with explicit confidence and human-review states.

| Sprint | Focus and story/epic mapping | Deliverables |
|---|---|---|
| 2.1 | Approved check configuration and evidence traceability; E1 / US-1.2, US-1.3; E3 / US-3.1, US-3.3 | Versioned check registry; source/effective-version and approval metadata; separate GSE, overlay, and data-quality labels; evidence references and unsupported-scenario behavior. |
| 2.2 | Check execution and review routing; E3 / US-3.2, US-3.4, US-3.5, US-3.6 | Limited checks for enabled scenarios; explicit result states; missing/conflicting evidence handling; immutable execution history and reviewer disposition path. |
| 2.3 | Pipeline dashboard and loan detail; E4 / US-4.1–4.3 | Access-filtered summary and sortable/filterable queue; loan detail with blockers, conditions, milestones, source attribution, and freshness. |
| 2.4 | Explainability and usability validation; E4 / US-4.4, US-4.5; E3 acceptance follow-up | Plain-language contributing factors, confidence/data sufficiency, issue/condition age, user feedback capture for inaccurate explanations; usability and operational validation with pilot users. |

**Dependencies:** M1 trusted mapped data; M0-approved scope, guideline sources, versions, evidence access, and human-review boundaries; role/access model.

**M2 exit gate:** Pilot users can find and interpret at-risk files; lender underwriting governance approves enabled check scenarios and their sources; risk explanations are traceable and do not overstate causation; insufficient/stale/unsupported cases are visibly qualified or routed; access and audit tests pass. No check is enabled without approved source/version and designated reviewer.

### Phase 3 — Actions, alerts, and operational pilot (Weeks 19–26; M3)

**Goal:** Make risk visibility actionable in the lender-approved workflow, with controlled ownership, alerts, and escalation.

| Sprint | Focus and story/epic mapping | Deliverables |
|---|---|---|
| 3.1 | Action model and queue; E5 / US-5.1, US-5.2; E7 / US-7.2 | Loan/issue-linked assignments, authorized assignees, due date/SLA, statuses, queue sorting/filtering, and auditable history. |
| 3.2 | Escalation and close/lock alerts; E5 / US-5.3, US-5.4; E8 / US-8.1 | Lender-configured thresholds, recipients, acknowledgment, duplicate-notification controls, delivery-failure visibility, and versioned configuration. |
| 3.3 | Existing-system workflow alignment; E5 / US-5.5 (only if approved and supported) | Approved write-back design and limited implementation, or an explicit no-write-back workflow with system-of-record guidance. No write-back is assumed. |
| 3.4 | Operational readiness and controlled pilot start; E8 / US-8.2; E7 / US-7.1–7.3 | User training/runbook, support and incident path, feedback capture, role/access verification, alert testing, pilot go-live checklist, and rollback/disable procedure. |

**Dependencies:** M2 accepted risk/check outputs; operations-approved ownership and routing; lender-approved thresholds and SLA; explicit authorization for each write-back action, if any.

**M3 exit gate:** Staff can assign, acknowledge, resolve, and escalate work; notification failures and action history are visible; pilot users and support owners are trained; production-data and release controls are approved. Alerts are operational prompts, not underwriting decisions. Start with a controlled cohort, then expand only after the agreed check-in confirms data and workflow behavior are safe and usable.

### Phase 4 — Financial exposure and management reporting (Weeks 27–34; M4)

**Goal:** Add transparent operational financial estimates and reporting only after stable risk and workflow signals exist.

| Sprint | Focus and story/epic mapping | Deliverables |
|---|---|---|
| 4.1 | Exposure inputs and assumptions; E6 / US-6.1 | Lender-approved input definitions and documented calculation assumptions; missing/assumed inputs visibly distinguished. |
| 4.2 | Loan and aggregate exposure views; E6 / US-6.1, US-6.2 | Loan-level operational estimate and permission-aware team/pipeline aggregation; insufficient-data cases excluded or separately identified. |
| 4.3 | Pilot measurement; E6 / US-6.3 | Cohort, window, denominators, data sources, and attribution caveats; agreed operational/adoption/business measures. |
| 4.4 | Management review and validation; E6 / US-6.2, US-6.3 | Reconciled report package and review with lender operations/leadership; corrections and limitations logged. |

**Dependencies:** M3 workflow operation; reliable input data; lender approval of financial assumptions and measurement definitions.

**M4 exit gate:** Lender reviewers accept the estimate’s inputs, assumptions, labels, and limitations; aggregates reconcile and respect permissions; outcome reporting distinguishes observed facts, estimates, and attribution limits. No financial or performance target is assumed by this plan.

### Phase 5 — Optimization and commercialization decision (Weeks 35–52; M5)

**Goal:** Learn from the pilot, make controlled improvements, and decide whether to continue, expand, or stop.

**Indicative sprint sequence:** Sprints 5.1–5.3 review outcomes, user feedback, data quality, false alarms/missed issues, and operational burden (E8 / US-8.2–8.3; E6 / US-6.3). Sprints 5.4–5.6 implement only approved, versioned improvements to rules, explanations, integrations, or workflows and regression-test them. Sprints 5.7–5.9 validate the repeatable deployment and support model, summarize pilot evidence and ROI limitations, and prepare an expansion recommendation (E8 / US-8.3; E6 / US-6.3).

**Deliverables:** Reviewed feedback and performance findings; versioned changes and regression evidence; pilot impact summary with limitations; deployment/support checklist; documented continue/adjust/expand/stop decision. Pricing and broader commercialization are discovery items, not assumed outcomes.

**Dependencies:** Sufficient pilot operation and data to evaluate agreed measures; stakeholder review; controlled release process.

**M5 exit gate:** Sponsor and lender stakeholders review evidence against pre-agreed measures and limitations; operational readiness and repeatability are assessed; expansion scope, risks, and approvals are documented. Do not claim causal impact from observational pilot results without an appropriate evaluation design.

## 5. Definition of Ready and Definition of Done

### Definition of Ready (story/sprint entry)

A story is ready when:

- It has an epic/story ID, user/problem context, scope, priority, and testable acceptance criteria.
- Dependencies and impacted roles, systems, data fields, permissions, and source-of-truth behavior are identified.
- Required lender decisions and approvals are made or represented as explicit blockers; no assumed vendor, data permission, source license, threshold, or write-back permission is hidden in the story.
- For guideline behavior, the supported scenario, authoritative source/version, evidence inputs, reviewer, result language, and exception path are specified.
- For data and risk behavior, freshness, missing/conflicting-data behavior, confidence, and safe fallback are specified.
- Security/privacy, audit, retention, and accessibility/usability implications are considered.
- A verification approach and appropriate test data are available; size/effort has been estimated by the delivery team.

### Definition of Done (story/release)

A story is done when:

- Acceptance criteria are met and automated/manual test evidence is recorded.
- Code/configuration is reviewed, observable, and deployable through the agreed release process.
- Authorization, audit, data minimization, failure handling, and relevant retention controls are verified.
- UI/API behavior clearly labels freshness, uncertainty, source, and system-of-record status where relevant.
- Documentation, operational runbook, support/rollback instructions, and configuration history are updated as applicable.
- Product and relevant lender role owners accept the behavior; guideline scope requires underwriting governance approval.
- Release notes identify enabled scope, known limitations, and any migration/configuration actions.

## 6. Validation and test strategy

Test progressively from isolated behavior to lender-validated pilot operation. The lender and team must agree environment and acceptance parameters; this plan does not set numeric performance thresholds or success targets.

1. **Story and acceptance tests:** Derive cases from each acceptance criterion, including unsupported, ambiguous, missing, stale, conflicting, and permission-denied conditions.
2. **Unit and rule tests:** Verify risk factors, result-state logic, threshold configuration, version selection, overlay separation, confidence/data-sufficiency behavior, and financial calculation inputs. Maintain fixed, reviewable examples for each enabled guideline check.
3. **Integration and contract tests:** Validate source authentication, field mapping, identifiers, incremental updates, duplicate/conflict handling, retries/failures, timestamps, and approved write-back behavior where applicable.
4. **Data validation and reconciliation:** Compare representative records and counts/field values to lender source records; document exclusions, quality defects, and agreed source-of-truth resolution.
5. **Security and privacy tests:** Verify identity and role/loan-scope authorization on all access paths, export restrictions/logging, secrets handling, audit integrity, retention/deletion behavior, and lender-required security review.
6. **End-to-end workflow tests:** Exercise dashboard-to-issue-to-assignment-to-alert-to-acknowledgment/resolution flow, including duplicate notifications, failed delivery, reassignment, and no-write-back fallback.
7. **Usability and operational validation:** Walk through daily triage with operations, processor, and underwriting users; evaluate explanation clarity, actionability, and human-review handoff; record feedback.
8. **Release regression and monitoring:** Re-run regression tests for any rule, model, mapping, or workflow change; monitor sync health, data freshness, result distribution, alert delivery, user feedback, and incidents under approved operating procedures.
9. **Pilot outcome evaluation:** Use pre-agreed cohort, baseline period, measurement window, denominators, and data sources. Report missingness and attribution limitations and distinguish observed measures from operational estimates.

## 7. Integration, security, and GSE-guideline release governance

### Integration gate

- Select LOS/DMS interfaces only after the lender identifies the actual systems and authorizes the connection.
- Agree minimum necessary fields, stable identifiers, source ownership, sync schedule/event options, failure handling, and data-quality rules.
- Prove read-only ingestion and reconciliation before operational reliance.
- Treat stale data, failed syncs, unmapped values, duplicates, and conflicts as visible states; do not silently coerce or suppress them.
- Approve exact write-back fields, permissions, and semantics separately. If unsupported or unapproved, use the product workflow without claiming the source system was updated.

### Security/privacy gate

- Before live borrower data: lender approval of identity and authorization design, least privilege, data handling, retention/deletion, export controls, audit, and operating environment.
- Verify access restrictions across dashboard, search, details, alerts, and exports; deny and record unauthorized attempts.
- Confirm protected audit records include relevant user/system and configuration activity.
- Define incident handling, support access, monitoring, and pilot exit/deletion process with the lender.
- A security or privacy blocker prevents production-data loading or release until resolved and approved.

### GSE guideline governance gate

- Lender underwriting governance approves the limited scenario/check scope and distinguishes GSE requirements from lender overlays and data-quality findings.
- For each enabled check, record authoritative source, effective version/date, source-access/licensing approval, check ID, validated evidence inputs, designated reviewer, and human-review triggers.
- Validate result language and representative cases with underwriting reviewers; uncertain, unsupported, conflicting, or insufficient-data cases go to review.
- Record each execution, source/rule version, evidence references, system version, and human disposition without overwriting prior history.
- Any content, rule, or scope change requires review, versioning, regression validation, and controlled enablement.
- Automated screening must never be shown as final approval/denial, a final underwriting decision, or a guarantee of GSE eligibility/compliance.

## 8. Pilot rollout and measurement

### Rollout sequence

1. **Pre-pilot readiness:** Complete M0–M2 gates; validate access and representative data; agree cohort, roles, support, training, baseline, thresholds, SLAs, and incident/rollback procedure.
2. **Controlled start:** Enable only the approved user group, cohort, integrations, checks, and thresholds. Confirm initial data reconciliation and daily feed health with lender owners before relying on alerts.
3. **Operational adoption:** Train users on risk interpretation, data freshness, review boundaries, assignments, acknowledgments, and escalation. Maintain an issue/feedback log and scheduled review with operations and underwriting.
4. **Expansion within approved scope:** Expand cohort or users only after the release authority reviews data quality, permissions, alert behavior, user feedback, and incidents. Re-approve if scenario, integration, or policy scope changes.
5. **Pilot closeout:** Reconcile the measurement cohort and window, document exclusions, compare results with the agreed baseline, record limitations, and present a continue/adjust/expand/stop recommendation.

### Measures to agree with the lender (no targets set here)

- **Operational:** condition age; time to clear or route; stale/duplicate conditions; high-risk files unresolved before close; manual pipeline review time; close-date certainty where measurable.
- **Workflow/adoption:** alerts reviewed within lender-defined SLA; actions assigned/completed; escalation correctness; user adoption and trust/feedback.
- **Business:** missed closings, pull-through, lost funded volume, operating cost per funded loan, and recovery opportunity, subject to reliable definitions and data.
- **Quality and safety:** data freshness/completeness; sync and notification failures; risk/check review outcomes; unsupported or insufficient-data rates; user-reported inaccuracies; access/security incidents.

The lender and product team must define each metric’s numerator, denominator, cohort, time period, source, exclusions, owner, and reporting cadence before baseline collection. Report estimates separately from observed outcomes. Set outcome targets and any score/alert operating thresholds as lender-approved decisions rather than defaults in this plan.

## 9. Risks and mitigations

| Risk | Mitigation / trigger for escalation |
|---|---|
| LOS/DMS access, interface, or data quality proves more complex than expected | Validate real interfaces and representative data in Phase 0; prioritize minimum fields; surface sync and mapping defects; re-scope or hold M1 if reconciliation is not accepted. |
| Guideline source access, licensing, or effective-version interpretation is unresolved | Treat as a M0/M2 blocker for affected checks; do not infer a source or silently use a default; use human review and limit enabled scenarios. |
| Risk signals generate false positives, missed issues, or alert fatigue | Pilot with explainable drivers and human review; monitor feedback and review outcomes; tune only through versioned approval and regression tests. |
| Users distrust results or see a second workflow as extra work | Co-design queues and ownership; preserve LOS/DMS as system of record; train users; measure adoption and workflow burden; do not claim write-back without verification. |
| Privacy, security, retention, or access controls are not accepted | Keep live borrower data gated; validate least privilege, audit, export and retention controls before production loading; stop on unresolved security/privacy blocker. |
| Scope expands into broad underwriting automation or unsupported products | Enforce E1 supported-scope configuration and gate approvals; reject or defer out-of-scope requests; preserve the human decision boundary. |
| Financial assumptions or observed pilot outcomes are misinterpreted | Require lender-approved transparent assumptions; label estimates; define cohort and baseline in advance; report attribution limits and data gaps. |
| Integration/write-back failure causes users to believe work is complete in the LOS/DMS | Make write-back opt-in and explicitly approved; expose success/failure; maintain clear system-of-record labels and a tested fallback. |
| Pilot users lack time or ownership to act on findings | Name operational owner and escalation path at M0; test daily workflow; review SLA/adoption with sponsor; adjust cohort or stop if operations cannot support it. |

## 10. Decisions needed before estimates

Resolve these with the pilot lender and delivery team, or mark the dependent work blocked. They directly affect sizing, sequence, and release risk.

1. **Pilot and success definition:** Pilot lender, sponsor, users, loan products/scenarios, cohort, baseline period, measurement window, definitions, and targets (if any).
2. **LOS/DMS integration:** Actual vendors and interface availability, authentication/connectivity, sandbox/test data, allowed fields, sync/event capabilities, source of truth, and any write-back permissions.
3. **Data availability and quality:** Required fields, document metadata/content access, identifiers, historical records, known gaps, ownership mapping, and reconciliation expectations.
4. **GSE content governance:** Selected Fannie Mae/Freddie Mac scenarios, authoritative source and licensing/access terms, version/effective-date handling, underwriting reviewer, overlay configuration owner, and update process.
5. **Human workflow:** Supported result states, escalation owners/queues, disposition and rationale requirements, user roles, existing system of record, alert channels, thresholds, and SLA.
6. **Security/privacy/operations:** Identity mechanism, deployment/environment requirements, lender privacy/security standards, data retention/deletion, export policy, audit access, support model, incident process, and pilot exit.
7. **Risk and financial model:** Risk taxonomy and acceptable pilot use, data sufficiency/confidence approach, threshold approval, exposure inputs/assumptions, and labeling/review expectations.
8. **Measurement and resourcing:** Data owner, metric sources, analytical method and attribution limitations, named accountable roles, stakeholder availability, team capacity, and release authority.
9. **Operational non-functional acceptance:** Lender-approved performance, freshness, availability, and alert-delivery expectations for the pilot; no numeric thresholds are presumed by this plan.

## 11. Source cross-reference

- Product boundary, personas, functional/non-functional requirements, pilot measures, assumptions, and risks: [PRD_DecisionAI_RegionalPilot.md](PRD_DecisionAI_RegionalPilot.md)
- Phase windows, milestones M0–M5, dependencies, and governance cadence: [Product_Roadmap_DecisionAI.md](Product_Roadmap_DecisionAI.md)
- Epic and story definitions, acceptance criteria, release dependencies, and decisions: [Backlog_DecisionAI_Epics_User_Stories.md](Backlog_DecisionAI_Epics_User_Stories.md)

