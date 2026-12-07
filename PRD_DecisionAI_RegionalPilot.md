# PRD: DecisionAI
# Build-Ready Version for Regional Bank / Credit Union Pilot

## 1. Product Summary

DecisionAI helps regional banks and credit unions operationalize applicable, current Fannie Mae and Freddie Mac (GSE) underwriting requirements within their existing loan workflows. It automates routine guideline checks and evidence gathering, identifies missing support or potential deviations, and routes exceptions or ambiguous cases to qualified staff. By reducing avoidable human touchpoints and rework, it aims to improve consistency and protect funded-loan volume while preserving accountable human review for underwriting judgments and lender-specific overlays.

The product does not replace the lender’s LOS or automate underwriting decisions. It sits on top of existing operational systems to provide early, explainable, action-oriented risk visibility and workflow support.

The initial product focus is narrow and commercially relevant: prevent missed-closing loans and recovered-risk files before they become lost funded-loan revenue.

## 2. Target Customer

### Primary Target Customer
Regional banks and credit unions with a meaningful mortgage operation, but not a massive enterprise LOS ecosystem, where:

- pipeline risk is managed manually across multiple systems,
- condition tracking and follow-up are fragmented,
- lending operations teams are overloaded with file exceptions,
- and close-date risk is not visible early enough to prevent fallout.

### Ideal Pilot Customer Profile
- 500–5,000 funded loans per month (approximate range)
- Multiple LOS / workflow tools in use
- Active processing and underwriting teams
- Interest in reducing closing leakage and improving pull-through
- Willing to share operational and historical pipeline data for pilot validation

## 3. Problem Statement

Regional mortgage lenders lose revenue because their pipeline operations do not surface risk early enough or clearly enough. Loans are delayed by repetitive borrower requests, stale or duplicate conditions, missing documents, incomplete reconciliation, verification gaps, title/appraisal/insurance issues, and late escalation.

The result is:

- longer cycle times,
- higher condition volume per loan,
- more manual rework,
- higher payroll cost per funded loan,
- and a higher probability that loans miss closing or fall out before funding.

This is not simply an underwriting problem; it is a pipeline management and recovery problem.

## 4. Product Objective

Help operations and underwriting teams answer, for every active loan file:

1. Which loans are most likely to miss close?
2. Which loans are likely to fall out before funding?
3. What is blocking the file?
4. Who needs to act?
5. What is the economic exposure if action is delayed?

## 5. User Personas

### 5.1 Operations Manager
- Reviews pipeline health daily
- Prioritizes escalations and at-risk loans
- Needs a clear list of files likely to miss close and why

### 5.2 Underwriting Manager
- Monitors unresolved AUS findings and conditions
- Needs a prioritized queue of risk files and challenge types
- Needs clear ownership and exception handling

### 5.3 Processor
- Handles condition collection and borrower follow-up
- Needs a precise list of missing items and next actions
- Wants fewer duplicate requests and less manual chasing

### 5.4 Loan Officer
- Owns borrower communication and file progression
- Wants early warning of risk and needed actions
- Needs a clear set of borrower-facing tasks

### 5.5 Executive / Funding Leader
- Tracks pipeline health and loss exposure
- Needs summary business impact in revenue and pull-through terms

## 6. Core User Needs

- See which loans are at risk before the close date approaches
- Understand the reason a file is at risk in plain language
- Reduce duplicate borrower requests and repeated rework
- Know who is responsible for the next action
- Prioritize intervention based on business impact
- Measure how much operational risk or revenue is exposed

## 7. Product Scope

### In Scope for MVP
- Aggregation of active pipeline data from the lender’s existing systems
- Versioned checks against applicable Fannie Mae and Freddie Mac requirements for a lender-approved, limited set of pilot scenarios
- Identification of missing evidence, potential guideline deviations, and cases requiring human review
- Risk score for each active loan file
- File-level issue summary and blocking reason
- Outstanding conditions and status tracking
- Action ownership routing by role or team
- Daily alerting for high-risk files nearing close
- Basic financial exposure estimate (revenue at risk / cost of delay)
- Operational dashboard for pipeline risk and exception management

### Out of Scope for MVP
- Full underwriting decision automation
- Comprehensive automated coverage of every GSE guideline, loan product, and lender overlay
- Full borrower portal features
- Generic AI document review as a standalone product
- Full replacement of LOS or core systems
- Policy engine with comprehensive mortgage rule coverage
- High-complexity financial modeling beyond rough risk estimate

## 8. Success Criteria

The MVP will be considered successful if it can:

- identify at-risk loans before critical milestones are missed,
- reduce time spent manually checking pipeline risk,
- help teams prioritize the right file actions earlier,
- improve accountability for condition and exception work,
- and show measurable operational or financial benefit in pilot testing.

## 9. Business Objective

The product should reduce pipeline leakage and improve pull-through by helping lenders intervene earlier and more effectively.

### Primary Business Metric
- Improve pull-through rate by reducing the number of loans that miss close or fall out before funding.

### Supporting Operational Metrics
- Reduction in high-risk loans not acted on before close date
- Reduction in stale or duplicate conditions
- Reduction in time to clear or route conditions
- Reduction in manual pipeline review time
- Reduction in “last-minute” exceptions and close-date misses

## 10. Product Experience

### User Journey: Operations Manager
1. Logs into dashboard each morning.
2. Sees summary of active pipeline risk.
3. Reviews top at-risk loans sorted by urgency and financial impact.
4. Opens a file and sees:
   - risk score,
   - reason summary,
   - outstanding conditions,
   - expected blocker(s),
   - owner of the issue,
   - days until close / lock expiration,
   - revenue at risk estimate.
5. Assigns follow-up or escalates issue.
6. Tracks resolution status over time.

### User Journey: Processor
1. Opens the queue of missing/at-risk files.
2. Sees a compact list of missing documentation or unresolved conditions.
3. Requests specific missing items or confirms completed items.
4. Marks status as resolved or escalates if outside the expected workflow.
5. Sees whether the file moved from risk to stable enough to proceed.

## 11. Functional Requirements

### 11.1 Integration with Existing LOS and Document Management Systems
The system shall be designed for easy integration with a lender’s existing LOS and document management systems without requiring a rip-and-replace of the lender’s core mortgage stack.

Requirements:
- Support standard APIs and secure data exchange patterns for LOS and document management platforms
- Integrate with core file status, conditions, milestones, and borrower document metadata
- Read and write only the necessary operational and workflow data required for risk scoring and action routing
- Support incremental syncs and event-driven updates for active pipeline files
- Preserve the lender’s existing operational workflows by surfacing insights without forcing users to abandon their current systems
- Provide a lightweight integration layer that can be configured for different LOS and document management vendors

This requirement is essential to product adoption because lenders will only deploy the platform if it can operate as an intelligence layer on top of their current technology stack.

### 11.2 Pipeline Data Ingestion
The system shall ingest active loan pipeline data from the lender’s existing systems, including:

- application date
- initial underwriting submission date
- initial decision date
- current loan status
- conditions issued
- condition status and dates
- days since last activity
- close date
- lock expiration date
- appraisal status
- title status
- verification status
- documentation status
- branch/team ownership

### 11.3 GSE Underwriting Guideline Validation
For the agreed pilot scenarios, the system shall check relevant loan facts and supporting evidence against the applicable Fannie Mae or Freddie Mac requirements selected by the lender.

Requirements:
- Identify the applicable GSE, loan program, and guideline version/effective date for each check
- Show the guideline source and the loan data or document evidence used to reach a result
- Flag missing evidence, potential conflicts, and potential deviations for review
- Distinguish GSE requirements from lender-specific overlays and configurable internal policy
- Route ambiguous cases, unsupported scenarios, and potential exceptions to an authorized human underwriter
- Record the check result, rule version, evidence references, and any human disposition in an audit history
- Never represent an automated check as a final credit decision or a guarantee of compliance

The pilot shall limit automated checks to scenarios agreed with the lender and supported by validated data and authoritative guideline sources. Human underwriters remain accountable for underwriting decisions and exception handling.

### 11.4 Risk Dashboard
The system shall display a summary dashboard with:

- total active pipeline volume,
- count of loans by risk level,
- count of high-risk files closing in next 7/14/30 days,
- rate-lock exposure,
- top blocker categories,
- team/branch performance summary,
- list of loans ordered by priority and urgency.

### 11.5 Loan-Level Risk Scoring
The system shall produce a risk score for each active loan using operational and milestone data.

Required outputs:
- risk level: low, medium, high, critical
- risk score: numeric value with confidence band
- likely blocker categories
- confidence indicator
- recommended next action

### 11.6 Explainability Layer
The system shall show a plain-language summary of why a file is at risk, such as:

- Condition unresolved for 5+ days
- Title issue not cleared
- Employment verification outstanding
- Lock expiration in 3 days
- Missing borrower documentation
- Recent credit change or updated liability

The explanation must be understandable to operations and underwriting staff.

### 11.7 Condition & Exception Tracking
The system shall monitor outstanding conditions and unresolved issues, including:

- duplicate or stale conditions,
- missing documentation,
- unresolved AU findings,
- unassigned tasks,
- aged exceptions,
- pending borrower requests.

### 11.8 Action Ownership and Routing
The system shall identify the likely action owner for each issue and route it to the relevant function, such as:

- processor,
- underwriting manager,
- loan officer,
- closing team,
- branch operations

Each action must be visible, assignable, and trackable.

### 11.9 Alerts and Escalations
The system shall alert users when:

- a high-risk loan is within 7 days of close,
- rate lock is near expiration,
- a condition has been outstanding beyond SLA,
- a file has no activity over a defined interval,
- a file crosses an escalation threshold.

### 11.10 Financial Exposure Estimate
The system shall estimate the economic impact of an unresolved issue using a practical, explainable model.

At minimum, the estimate should include:
- loan amount or expected funded volume,
- days until close / lock expiration,
- expected revenue at risk,
- likely net cost of delay,
- priority score for intervention.

The estimate should be labeled as an operational estimate, not a guaranteed financial model.

## 12. Non-Functional Requirements

### Data Quality
- The system must handle missing and stale data gracefully.
- Data freshness and validation should be visible to users.

### Security
- Role-based access to loan data and alerts.
- Audit trail for user actions and status changes.
- Protect borrower and loan data according to lender privacy standards.

### Performance
- Dashboard should load in under a few seconds for typical pipeline volumes.
- Alerts should be generated near real time.

### Explainability
- At-risk scores must be explainable and interpretable by operational users.
- Users must be able to see the factors contributing to a risk score.

## 13. MVP Definition

### MVP Features
1. Active pipeline ingestion
2. At-risk loan dashboard
3. Loan-level risk score and explanation
4. Condition / issue tracking
5. Alerting for close-date and lock-risk thresholds
6. Workflow assignment and escalation
7. Revenue-at-risk estimate
8. Pilot analytics and reporting

### MVP Out of Scope
- Automatic approvals or denials
- Fully autonomous file recovery orchestration
- Advanced policy recommendation engine
- Full compliance workflow engine
- Deep financial forecasting beyond risk estimate

## 14. Pilot Success Metrics

### Core Pilot Metrics
- Reduction in missed-closing loans
- Reduction in high-risk loans that remain unresolved before close
- Reduction in average condition age
- Reduction in manual pipeline monitoring time
- Improvement in close-date certainty for active pipeline

### Adoption Metrics
- Percentage of alerts reviewed within SLA
- Percentage of assigned actions completed
- User satisfaction and trust in the risk signal

### Business Metrics
- Increase in pipeline pull-through rate
- Reduction in lost funded-loan volume
- Improvement in operating cost per funded loan

## 15. Risks and Mitigations

### Risk: Data quality is inconsistent across systems
Mitigation: Start with a compact set of required fields and include a data quality layer with validation.

### Risk: Users distrust the risk score
Mitigation: Provide explanations and strong transparency for the top reasons behind each risk.

### Risk: Product scope expands too early
Mitigation: Keep MVP focused on risk visibility + routing + cost impact rather than full underwriting automation.

### Risk: Adoption fails if the workflow is not integrated
Mitigation: Ensure actions take place in the same systems users already rely on, or in a lightweight workflow layer that clearly supports their operations.

## 16. Assumptions

- A regional bank or credit union can provide access to pipeline and file state data.
- The main economic buyer is the operations or funding leadership team, not only underwriting.
- Teams will act on a file-level risk signal if it is explainable and prioritized by urgency.
- The product can create initial value without replacing the LOS.

## 17. Open Questions for Pilot Validation

1. Which core loan status data is available in the pilot lender’s systems?
2. Which bank/credit union team will own pilot adoption and workflow testing?
3. What is the current close-rate and missed-close baseline for the pilot cohort?
4. What are the key manual workarounds currently used to monitor close risk?
5. Which actions are currently taken manually, and where will alerts be routed?
6. What is the acceptable false positive / false negative balance for a risk scorer in a pilot?

## 18. Decision Recommendation

The best initial product direction is a closing-risk intelligence platform for regional banks and credit unions focused on preventing pipeline fallout and improving close certainty. The MVP should be narrow, actionable, and measurable: identify at-risk files early, explain the blocker, route the next action, and estimate financial impact.

The first release should not try to automate underwriting decisions or replace the lender’s systems. It should show early proof that better pipeline intelligence changes daily operational decisions and protects funded-loan volume.

---

This is the build-ready PRD tailored for a regional bank / credit union pilot, based on the original mortgage underwriting analysis and the PM review feedback.
