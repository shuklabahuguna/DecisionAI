# Product Roadmap: DecisionAI

## Product Vision
DecisionAI helps regional banks and credit unions operationalize applicable, current Fannie Mae and Freddie Mac (GSE) underwriting requirements in their loan workflows. It automates routine guideline checks and evidence gathering, flags potential deviations and missing support, and routes exceptions or ambiguous cases to qualified staff. By embedding these controls in existing LOS and document management workflows, DecisionAI aims to reduce avoidable human touchpoints and rework while preserving accountable human review for underwriting judgments and lender-specific overlays.

## Product Strategy
The initial roadmap is designed around the highest-value problem: preventing mortgage loan fallout and recovery of loans at risk of missing closing. The roadmap is intentionally narrow and focused on proving business value in a pilot with an existing lender stack.

## Roadmap Principles
- Start with a focused use case: closing-risk prevention and recovery
- Work on top of existing LOS and document systems, not as a replacement
- Apply versioned, explainable GSE guideline checks and intervention workflows
- Automate routine checks while routing exceptions and ambiguous cases for human review
- Validate value with measurable pilot outcomes before expanding feature scope
- Keep the MVP operationally useful and easy to adopt

## Phase Overview

| Phase | Timeframe | Goal | Outcome |
|---|---:|---|---|
| Phase 0 | Weeks 1-4 | Discovery and validation | Product hypothesis validated with pilot lender |
| Phase 1 | Weeks 5-10 | Data foundation and integration | Core pipeline data ingested, mapped, and trusted |
| Phase 2 | Weeks 11-18 | Risk scoring and dashboard | High-risk loans visible and explainable |
| Phase 3 | Weeks 19-26 | Workflow actions and alerts | Action ownership and escalation in production pilot |
| Phase 4 | Weeks 27-34 | Financial impact and management reporting | Revenue-at-risk estimates and management visibility |
| Phase 5 | Weeks 35-52 | Pilot optimization and commercialization | Strong pilot proof, expansion plan, and GTM readiness |

## Phase Details

### Phase 0: Discovery and Validation
Timeframe: Weeks 1-4

Objectives:
- Confirm target customer and pilot lender profile
- Validate the problem statement with operations and underwriting leaders
- Define the exact outcome being optimized: missed close, falling out, or other close-risk event
- Define the minimum pipeline signals needed for early risk detection
- Confirm integration entry points with LOS and document management systems
- Select the limited Fannie Mae and Freddie Mac guideline scenarios for the pilot and verify authoritative sources, effective dates, and lender overlays

Deliverables:
- Finalized pilot customer profile
- Draft risk taxonomy and blocker categories
- Pilot GSE guideline scope, source/version approach, and human-review boundaries
- Initial data mapping for active pipeline files
- Pilot success metrics and baseline definition
- Stakeholder alignment for pilot participation

Milestone: M0 — Problem / customer validation complete

Exit criteria:
- pilot lender and use case confirmed
- required data fields identified
- success baseline agreed
- product scope narrowed to a clear MVP

---

### Phase 1: Data Foundation and Integration
Timeframe: Weeks 5-10

Objectives:
- Integrate with the lender’s LOS and document management systems
- Build secure ingestion for active pipeline data
- Map critical milestones, conditions, and statuses to a common model
- Create data quality monitoring and exception handling
- Establish event cadence for updates and alerts

Deliverables:
- Integration layer for LOS / document system connectors
- Data model for pipeline, condition, and exception tracking
- Data quality checks for completeness and freshness
- Active loan feed pipeline ready for scoring
- Internal QA across representative file types

Milestone: M1 — Pilot data foundation live

Exit criteria:
- active loan data sync is reliable and refreshes on schedule
- required fields are available with acceptable data quality
- pilot users can view a first-pass pipeline snapshot

---

### Phase 2: Risk Scoring and Dashboard
Timeframe: Weeks 11-18

Objectives:
- Build a risk scoring engine for loans in active pipeline
- Implement versioned checks for the agreed GSE underwriting scenarios
- Define high-risk thresholds for close-date exposure and fallout risk
- Show at-risk loans with clear explanation of risk drivers
- Identify missing evidence and potential guideline deviations for human review
- Prioritize by urgency, days-to-close, and file health
- Create role-based dashboard views for ops, underwriting, and leadership

Deliverables:
- Risk scoring engine v1
- Dashboard with summary and drill-down views
- Loan-level risk cards showing score, reasons, and blocker categories
- GSE check results with guideline source/version, evidence references, and review status
- Predicted close-risk and fallout risk indicators
- Filter views by team, branch, product, and seniority

Milestone: M2 — Risk dashboard in pilot

Exit criteria:
- ops and underwriting teams can review at-risk loans daily
- reason codes are explainable and understandable by users
- high-risk pool is visible before close-date critical threshold

---

### Phase 3: Workflow Actions and Alerts
Timeframe: Weeks 19-26

Objectives:
- Attach actions to loans and issues
- Assign ownership to processor, underwriter, or operations lead
- Create alerting for files crossing thresholds
- Enable escalation for aged or unresolved items
- Make the system useful in daily operations, not just for reporting

Deliverables:
- Action queue by issue type and role
- Alert engine for close-risk and lock-risk escalation
- Assignment and escalation rules
- Status tracking for action completion and aging
- Daily operational workflow for at-risk file management

Milestone: M3 — Workflow actions live in pilot

Exit criteria:
- teams use the system to triage at-risk files during daily operation
- alerts are reviewed and acted on within expected SLA
- issue ownership and escalation paths are working in practice

---

### Phase 4: Financial Exposure and Management Reporting
Timeframe: Weeks 27-34

Objectives:
- Add early estimates of loan-level financial exposure
- Quantify revenue at risk and expected cost of delay
- Build operational reporting for branch and leadership review
- Link risk severity to business impact and recovery urgency
- Create summary reporting for management decisions

Deliverables:
- Revenue-at-risk estimate component
- Management dashboard and operational KPIs
- Branch and team risk summaries
- Recovery prioritization score tied to financial impact
- Executive reporting package

Milestone: M4 — Revenue-impact reporting ready

Exit criteria:
- management can review risk exposure by team and loan cohort
- users can see financial framing behind risk prioritization
- pilot lender accepts the value narrative for continued adoption

---

### Phase 5: Pilot Optimization and Commercial Readiness
Timeframe: Weeks 35-52

Objectives:
- Optimize risk models and user workflows based on pilot results
- Improve data quality and scoring accuracy
- Evaluate ROI and product-market fit
- Prepare for broader rollout or pricing model validation
- Develop a repeatable deployment playbook for additional lenders

Deliverables:
- Updated risk model based on pilot learnings
- Expansion strategy for additional lender segments
- ROI and pilot impact summary
- Commercial packaging and pricing model options
- Deployment playbook and implementation checklist

Milestone: M5 — Pilot success validated and expansion decision made

Exit criteria:
- measurable improvement observed against pilot goals
- deployment model validated for additional regional lenders
- product can be sold or expanded with clear value story

## Key Milestones Summary

- M0: Problem and customer validation complete
- M1: Pilot data foundation live
- M2: Risk dashboard in pilot
- M3: Workflow actions live in pilot
- M4: Revenue-impact reporting ready
- M5: Pilot success validated and expansion decision made

## Pilot Success Metrics by Phase

### Phase 2 — Dashboard Validation
- at-risk loans visible before close date critical threshold
- users trust explanation quality
- manual monitoring time reduced

### Phase 3 — Workflow Validation
- alerts reviewed within SLA
- tasks assigned and resolved within expected timeframe
- issues routed to the correct team or person

### Phase 4 — Business Value Validation
- revenue-at-risk estimate aligns with operational reality
- leadership uses the dashboard for prioritization decisions
- measurable pipeline recovery opportunity is visible

### Phase 5 — Commercial Validation
- pilot demonstrates measurable improvement in pull-through or close certainty
- lender is willing to continue or expand deployment
- pricing, sales motion, and integration model are validated

## Phase Dependencies

- Phase 1 depends on pilot data access and system connectivity
- Phase 2 depends on clean and trustworthy loan-state data
- Phase 3 depends on clear issue taxonomy and workflow ownership model
- Phase 4 depends on reliable risk and exposure model assumptions
- Phase 5 depends on pilot learning and measured business impact

## Risks to Monitor Across Roadmap

- Data quality issues from inconsistent vendor or LOS data
- Risk model false positives leading to alert fatigue
- Adoption failure if users do not trust the tool or see it as extra work
- Integration complexity across document systems and LOS providers
- Difficulty quantifying delayed loan recovery in a macro sense

## Recommended Governance Cadence

- Weekly product and engineering sync for milestone execution
- Biweekly stakeholder review with pilot lender operations teams
- Monthly leadership review for KPIs, value realization, and scope control
- Stage-gate review at each milestone before proceeding to next phase

## Recommendation
This roadmap is intentionally focused on a measured pilot launch rather than broad transformation. The first objective is to prove that early risk detection, explainable issue visibility, and workflow assignment can reduce closing leakage and protect funded-loan volume in a real lender environment.

Once that value is demonstrated, the team can expand into broader underwriting support, richer analytics, and eventually wider deployment across lender segments.
