# DecisionAI: Epics and User Stories Backlog

## Purpose

This backlog translates the regional bank / credit union pilot PRD and product roadmap into implementation-ready epics and user stories. It prioritizes a focused pilot that integrates with the lender’s existing loan origination system (LOS) and document management system (DMS), checks a lender-approved subset of current Fannie Mae and Freddie Mac (GSE) requirements, and helps teams act on loan-file risks.

## Backlog Conventions

- **P0 — MVP critical:** Required to run a safe, useful pilot.
- **P1 — MVP follow-on:** Important for a complete pilot; may follow core risk visibility.
- **P2 — Post-MVP:** Defer until pilot evidence supports expansion.
- Story points are intentionally **TBD** until the team validates integration details, data availability, and the pilot guideline scope.
- Each GSE check is an operational screening result, not a credit decision, underwriting approval, or guarantee of compliance.

## MVP Release Goal

For an agreed pilot lender and a limited set of loan scenarios, authorized users can access up-to-date pipeline and document evidence, see explainable GSE check and closing-risk results, and assign or escalate follow-up work without replacing the lender’s LOS or DMS.

## Epic Overview

| Epic | Name | Priority | Roadmap phase |
|---|---|---|---|
| E1 | Pilot Configuration and Guideline Governance | P0 | Phase 0 |
| E2 | LOS / DMS Integration and Data Foundation | P0 | Phase 1 |
| E3 | GSE Guideline Checks and Evidence Traceability | P0 | Phase 2 |
| E4 | Loan Risk Dashboard and Explainability | P0 | Phase 2 |
| E5 | Conditions, Actions, and Escalation | P0 | Phase 3 |
| E6 | Financial Exposure and Pilot Analytics | P1 | Phases 4-5 |
| E7 | Security, Access, and Auditability | P0 | Phases 1-3 |
| E8 | Pilot Operations and Product Feedback | P1 | Phases 3-5 |

---

## E1 — Pilot Configuration and Guideline Governance

**Outcome:** The lender and product team agree on exactly which loan scenarios and GSE requirements the pilot supports, which source versions apply, and when a case must go to a human.

### US-1.1 — Define pilot scope
**Priority:** P0  
**As a** product owner, **I want** to configure the pilot lender, loan products, supported scenarios, and user roles **so that** the pilot is limited to validated use cases.

**Acceptance criteria**
- Given a new pilot, when configuration is completed, then the supported lender, products, scenarios, and roles are recorded.
- Unsupported products or scenarios are clearly identified and are not presented as supported.
- Changes to pilot scope are recorded with author and timestamp.

### US-1.2 — Register authoritative guideline sources and versions
**Priority:** P0  
**As an** underwriting governance lead, **I want** each supported check tied to an approved GSE source and effective version **so that** results can be interpreted against the correct requirements.

**Acceptance criteria**
- Every active check references the applicable GSE, guideline source, version or effective date, and internal approval status.
- A check cannot be enabled for production pilot use without an identified source and designated reviewer.
- If an applicable version cannot be determined, the result is marked for human review rather than silently using a default.

### US-1.3 — Configure lender overlays separately
**Priority:** P0  
**As an** underwriting policy administrator, **I want** lender-specific overlays distinguished from GSE requirements **so that** users can see which policy layer triggered a finding.

**Acceptance criteria**
- Results label whether a finding comes from a GSE requirement, lender overlay, or data-quality issue.
- Overlay configuration is separately versioned and attributed to an authorized administrator.
- A missing or unconfigured overlay does not get represented as a GSE requirement.

### US-1.4 — Define human-review boundaries
**Priority:** P0  
**As an** underwriting manager, **I want** ambiguous, unsupported, or exception cases routed to authorized staff **so that** automation does not make final underwriting decisions.

**Acceptance criteria**
- The product identifies configured human-review triggers and routes matching cases to a review queue.
- Automated outputs use screening language such as “potential issue” or “review needed,” not approval or denial.
- A user can record a disposition, rationale, and timestamp without changing the source guideline result.

---

## E2 — LOS / DMS Integration and Data Foundation

**Outcome:** DecisionAI connects securely to the pilot lender’s existing LOS and DMS and maintains a normalized, observable view of required loan and document metadata.

### US-2.1 — Connect the pilot LOS
**Priority:** P0  
**As an** integration administrator, **I want** to connect the selected LOS using an approved secure interface **so that** active loan data can be synchronized without replacing the LOS.

**Acceptance criteria**
- Integration credentials and configuration are stored and managed using approved secure practices.
- The connector retrieves only the fields and records authorized for the pilot.
- Connection status, last successful sync, and actionable error details are visible to authorized administrators.
- A failed sync is surfaced as an error; it is not shown as a successful refresh.

### US-2.2 — Connect the pilot document management system
**Priority:** P0  
**As an** integration administrator, **I want** to connect the selected DMS **so that** relevant document metadata and authorized evidence references can be associated with loan files.

**Acceptance criteria**
- The connector retrieves document metadata and references required by the agreed pilot scope.
- Access to document content or metadata follows lender authorization and least-privilege configuration.
- Missing, inaccessible, or unsupported documents are explicitly marked as unavailable or requiring review.

### US-2.3 — Normalize loan and workflow data
**Priority:** P0  
**As a** data administrator, **I want** LOS and DMS fields mapped to a common loan and milestone model **so that** checks and dashboards work consistently.

**Acceptance criteria**
- Each pilot loan has a stable internal identifier mapped to the source system identifier.
- Agreed fields for status, dates, conditions, ownership, closing, lock, appraisal, title, verification, and documentation are mapped.
- Unmapped or invalid values are reported in data quality status and are not silently coerced into misleading values.

### US-2.4 — Synchronize incremental changes
**Priority:** P0  
**As an** operations user, **I want** loan and document changes reflected on a defined refresh schedule **so that** the dashboard reflects current pipeline conditions.

**Acceptance criteria**
- The pilot supports an agreed sync cadence, with event-driven updates where supported by the source systems.
- Each record displays its source update time and DecisionAI ingestion time.
- Late or stale data is visibly flagged and excluded from claims of current status.

### US-2.5 — Handle duplicate records and source conflicts
**Priority:** P0  
**As a** data administrator, **I want** duplicate or conflicting source data surfaced **so that** users do not act on ambiguous loan information.

**Acceptance criteria**
- Potential duplicate loan records are flagged for reconciliation.
- Conflicting values from connected systems are shown with source attribution.
- The system does not silently select a conflicting value unless a documented source-of-truth rule is configured.

---

## E3 — GSE Guideline Checks and Evidence Traceability

**Outcome:** The system performs controlled, versioned checks for the agreed pilot scenarios and explains the finding with relevant evidence and sources.

### US-3.1 — Run checks only for supported scenarios
**Priority:** P0  
**As an** underwriter, **I want** checks to run only when the loan is within the approved pilot scope **so that** unsupported cases are not misrepresented as validated.

**Acceptance criteria**
- The system evaluates whether the loan matches a configured GSE, product, and scenario before running a check.
- Unsupported or insufficiently classified loans are marked “not evaluated—review required.”
- The user can see why a check was not run.

### US-3.2 — Evaluate a configured guideline check
**Priority:** P0  
**As an** underwriter, **I want** a loan fact and its available evidence compared with a configured guideline check **so that** routine review steps can be surfaced consistently.

**Acceptance criteria**
- Each result is one of: “no potential issue identified,” “potential issue,” “insufficient data,” or “human review required.”
- The result is tied to the configured source version and rule/check identifier.
- No result is presented as a final approval, denial, or guarantee of GSE eligibility.

### US-3.3 — Show evidence and source citations
**Priority:** P0  
**As an** underwriter, **I want** to inspect the data and document evidence behind a finding **so that** I can verify the result efficiently.

**Acceptance criteria**
- A result displays the relevant loan fields and available document references used in the check.
- A result links or points to its guideline source and version, subject to source licensing and access permissions.
- Missing, unreadable, or contradictory evidence is explicitly identified.

### US-3.4 — Detect missing or conflicting evidence
**Priority:** P0  
**As a** processor, **I want** missing or inconsistent evidence identified **so that** I can resolve documentation gaps before they create later rework.

**Acceptance criteria**
- The system distinguishes missing evidence from evidence that conflicts with another source.
- Each item includes the affected check, evidence state, and suggested next step or review owner.
- The system does not infer a fact from unavailable evidence without disclosing that inference and its source.

### US-3.5 — Preserve rule and decision history
**Priority:** P0  
**As a** compliance or quality reviewer, **I want** prior check results and human dispositions retained **so that** the file has an auditable history.

**Acceptance criteria**
- Each check execution records the loan, check ID, source/rule version, relevant evidence references, result, timestamp, and system version.
- Human review records reviewer, disposition, rationale, and timestamp.
- Re-running a check creates a new history entry and does not overwrite prior results.

### US-3.6 — Route exceptions and uncertain results
**Priority:** P0  
**As an** underwriter, **I want** uncertain or exception cases assigned to a qualified reviewer **so that** automation does not resolve judgment-dependent decisions.

**Acceptance criteria**
- Configured uncertainty, unsupported scenario, conflict, and exception conditions route to a review queue.
- The queue displays the reason, source, evidence references, and due-date context.
- The reviewer can record a disposition and return the issue to the appropriate operational workflow.

---

## E4 — Loan Risk Dashboard and Explainability

**Outcome:** Operations, underwriting, and management users can find and understand the files needing attention.

### US-4.1 — View pipeline risk summary
**Priority:** P0  
**As an** operations manager, **I want** a summary of active loans by risk and urgency **so that** I can prioritize daily work.

**Acceptance criteria**
- The dashboard shows active pipeline totals and counts by configured risk level.
- It highlights high-risk loans approaching close or lock expiration within configured periods.
- Summary values respect the user’s access permissions and display data freshness.

### US-4.2 — Filter and sort the loan queue
**Priority:** P0  
**As an** operations manager, **I want** to filter and sort loans by urgency, risk, team, branch, status, and blocker **so that** I can focus on the right segment.

**Acceptance criteria**
- Users can sort by risk, closing date, days since activity, and configured priority.
- Users can filter only by fields available and authorized for the pilot.
- Filtered counts and displayed loan records are consistent.

### US-4.3 — Inspect a loan risk summary
**Priority:** P0  
**As a** processor, **I want** a loan-level view of score, reason, and next action **so that** I can understand what is blocking progress.

**Acceptance criteria**
- The loan view shows risk level, contributing signals, blocker categories, outstanding conditions, key milestones, and ownership.
- Each displayed factor identifies the source data and freshness where relevant.
- If required inputs are missing or stale, the view indicates reduced confidence or “unable to assess.”

### US-4.4 — Explain risk score and confidence
**Priority:** P0  
**As an** operations user, **I want** a plain-language explanation of the risk score **so that** I can judge whether an intervention is warranted.

**Acceptance criteria**
- The explanation identifies the main contributing factors and does not imply causation unsupported by the data.
- The score’s confidence or data sufficiency is visible.
- Users can report a result as inaccurate for review, with the feedback recorded.

### US-4.5 — View condition and blocker aging
**Priority:** P0  
**As an** underwriting manager, **I want** to see how long conditions and blockers have remained unresolved **so that** aged issues can be escalated.

**Acceptance criteria**
- Each condition or blocker shows its current status, owner, age, and last update.
- Duplicate/stale matches are labeled as potential matches for user confirmation unless the matching rule is validated for automatic handling.
- Resolved items remain available in history.

---

## E5 — Conditions, Actions, and Escalation

**Outcome:** Users can assign and track operational follow-up in the lender’s existing workflow context.

### US-5.1 — Create and assign an action
**Priority:** P0  
**As an** operations manager, **I want** to assign an issue to a user or team **so that** responsibility is explicit.

**Acceptance criteria**
- An action is linked to a loan and issue, with assignee, creator, due date or SLA, and status.
- Users can assign only to authorized users or queues.
- Assignment and reassignment events are recorded in the audit history.

### US-5.2 — View my action queue
**Priority:** P0  
**As a** processor or underwriter, **I want** a queue of actions assigned to me **so that** I can work the highest-priority items first.

**Acceptance criteria**
- The queue shows loan, action, priority, due date, age, and relevant risk context.
- Users can sort by urgency and filter by status or action type.
- Closing or resolving an action updates its status and preserves the history.

### US-5.3 — Escalate aged or high-risk work
**Priority:** P0  
**As an** operations manager, **I want** unresolved high-risk work escalated by configured rules **so that** urgent files receive timely attention.

**Acceptance criteria**
- An authorized administrator can configure pilot escalation thresholds and recipients.
- When a threshold is crossed, the system creates an alert/escalation with the triggering reason and timestamp.
- Duplicate notifications are controlled according to configured rules, and delivery failures are visible.

### US-5.4 — Alert on close-date and lock risk
**Priority:** P0  
**As a** loan officer or processor, **I want** alerts when a high-risk loan approaches closing or lock expiration **so that** I can intervene before timing options narrow.

**Acceptance criteria**
- Alerts use lender-approved thresholds and current data timestamps.
- The alert contains the loan reference, risk reason, urgency, and a link to the relevant loan view.
- Users can acknowledge alerts; acknowledgment does not mark the underlying issue resolved.

### US-5.5 — Synchronize actions with existing systems
**Priority:** P1  
**As a** lender administrator, **I want** action status or permitted task updates synchronized with the LOS/workflow system where supported **so that** users avoid duplicate tracking.

**Acceptance criteria**
- The integration supports only explicitly approved write-back fields and actions.
- Write-back success or failure is recorded and visible.
- If write-back is unavailable, the product clearly indicates the system of record and avoids claiming that a task was updated there.

---

## E6 — Financial Exposure and Pilot Analytics

**Outcome:** Pilot users can assess operational and financial significance without treating estimates as guaranteed outcomes.

### US-6.1 — View loan-level exposure estimate
**Priority:** P1  
**As an** operations leader, **I want** an estimate of potential financial exposure for an at-risk loan **so that** I can prioritize intervention.

**Acceptance criteria**
- The estimate uses documented, lender-approved inputs and assumptions.
- The view shows which inputs are available, missing, or assumed.
- The estimate is labeled as an operational estimate and not guaranteed revenue or loss.

### US-6.2 — Review exposure by team and pipeline
**Priority:** P1  
**As an** executive, **I want** an aggregate view of risk and exposure **so that** I can monitor pipeline health and resource needs.

**Acceptance criteria**
- Totals can be grouped by configured team, branch, risk level, and time period.
- Aggregates exclude or separately identify loans with insufficient data.
- Drill-down access respects role-based permissions.

### US-6.3 — Measure operational pilot outcomes
**Priority:** P1  
**As a** pilot sponsor, **I want** baseline and pilot performance reporting **so that** we can evaluate whether the product improved operations.

**Acceptance criteria**
- The report defines the cohort, measurement window, and denominators used.
- It reports agreed measures such as condition age, action response time, missed closings, pull-through, and manual review time where data is available.
- The report distinguishes observed outcomes from estimates and states known attribution limitations.

---

## E7 — Security, Access, and Auditability

**Outcome:** The product handles borrower and loan information with lender-approved access controls and traceable actions.

### US-7.1 — Enforce role-based access
**Priority:** P0  
**As a** lender administrator, **I want** access limited by user role and approved loan scope **so that** users see only information they are authorized to access.

**Acceptance criteria**
- Users authenticate through the pilot-approved identity mechanism.
- Role and loan-scope permissions are enforced on dashboard, search, detail, and export paths.
- Unauthorized access attempts are denied and recorded.

### US-7.2 — Audit user and system activity
**Priority:** P0  
**As a** quality or compliance reviewer, **I want** material system and user activity logged **so that** changes and decisions can be traced.

**Acceptance criteria**
- Logs capture access to loan details, guideline check execution, action changes, reviewer dispositions, configuration changes, and integration status changes.
- Records include actor/system identity, timestamp, object, action, and relevant before/after state where applicable.
- Audit records are protected from ordinary user modification.

### US-7.3 — Apply approved data retention and export controls
**Priority:** P0  
**As a** lender privacy administrator, **I want** data retention and export behavior configured to lender requirements **so that** pilot data is appropriately governed.

**Acceptance criteria**
- Retention and deletion rules are agreed before production pilot data is loaded.
- Exports are permission-controlled and logged.
- The product does not retain document contents beyond the approved pilot purpose and period.

---

## E8 — Pilot Operations and Product Feedback

**Outcome:** The pilot is measurable, users can report issues, and the team can safely improve rules and workflows.

### US-8.1 — Configure pilot thresholds and SLAs
**Priority:** P1  
**As a** pilot administrator, **I want** to configure close-risk windows and action SLAs **so that** alert behavior matches lender operations.

**Acceptance criteria**
- Thresholds and SLAs are documented, versioned, and editable only by authorized users.
- Changes record author, timestamp, and prior values.
- Users can identify which configuration was active when an alert was generated.

### US-8.2 — Submit feedback on a risk or guideline result
**Priority:** P1  
**As an** underwriter or processor, **I want** to flag an inaccurate or incomplete result **so that** the product team can investigate and improve it.

**Acceptance criteria**
- Feedback is linked to the loan, result, user, and time.
- Feedback categories include at minimum: incorrect data, incorrect rule/check, insufficient explanation, and not actionable.
- Feedback does not change a guideline check or risk score until an authorized update is deployed.

### US-8.3 — Review model and check performance
**Priority:** P1  
**As a** product or underwriting lead, **I want** to review alert and check outcomes **so that** false alarms, missed issues, and adoption problems can be addressed.

**Acceptance criteria**
- Authorized reviewers can compare alerts/checks with recorded user dispositions and outcomes.
- The report identifies data limitations and does not imply that feedback alone proves accuracy.
- Changes to scoring or checks require review and versioning before release.

---

## Suggested Delivery Sequence

1. **Phase 0 / M0:** E1 pilot scope, supported scenarios, authoritative sources, and human-review boundaries.
2. **Phase 1 / M1:** E2 core LOS/DMS integration and E7 access controls/audit foundation.
3. **Phase 2 / M2:** E3 limited GSE checks and E4 explainable risk dashboard.
4. **Phase 3 / M3:** E5 ownership, action queue, and escalation.
5. **Phases 4-5 / M4-M5:** E6 financial exposure and pilot analytics; E8 optimization and feedback.

## Dependencies and Release Gates

- Do not enable a guideline check until its pilot scope, authoritative source/version, evidence inputs, and human-review path are approved.
- Do not present risk as current when source data is stale or a required input is unavailable.
- Do not enable write-back to LOS/DMS until the lender approves the exact fields, permissions, and behavior.
- Do not claim pilot business impact without an agreed baseline, cohort, measurement period, and attribution caveats.
- Security, privacy, access, and retention requirements must be approved before live borrower data is loaded.

## Product Decisions Still Needed

1. Which LOS and DMS vendors/interfaces will the first pilot support?
2. Which specific GSE guideline scenarios and loan products are in the first release?
3. What authoritative guideline content source and licensing/access model will be used?
4. Which data fields may be written back to lender systems, if any?
5. What risk-score evaluation thresholds and alert SLAs will the pilot use?
6. What pilot cohort, baseline period, and target improvement will define success?

---

This backlog is a starting point for refinement with the pilot lender, underwriting governance, engineering, security, and design teams. Final story sizing and acceptance-test values depend on those decisions.
