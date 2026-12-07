# PRD: Mortgage Revenue Recovery & Closing Intelligence Platform

## Product Name
DecisionAI

## Document Status
Draft for product strategy and MVP definition

## 1. Executive Summary

Mortgage lenders lose significant revenue not because of one isolated underwriting problem, but because of operational leakage across the closing pipeline. The analysis from the source PDF highlights that delays, repeated documentation requests, condition churn, inconsistent policy interpretation, manual tracking, and poor escalation create a large amount of unnecessary rework and preventable fallout.

The core opportunity is to build a platform that sits on top of the lender’s existing loan workflow and operational systems to answer five critical questions for every loan file:

1. Which loans are most likely to miss their closing dates?
2. Which loans are most likely to fall out of the pipeline?
3. What is preventing each loan from progressing?
4. Who needs to take action to resolve it?
5. What is the financial impact if the issue is not resolved in time?

This is not another loan origination system (LOS) and not a generic AI document review tool. This product is a mortgage revenue recovery and closing-intelligence platform that helps lenders protect funded-loan volume, reduce wasted hours, and improve operating efficiency by identifying at-risk files early and orchestrating action.

The product should focus on the highest-value problem first: preventing loan fallout and recovering loans at risk of not closing. The strategic logic is simple:

- A loan that does not close produces no funded-loan production revenue.
- The lender has already invested in loan officer compensation, processing, underwriting, verification, appraisal, credit, technology, and third-party expenses.
- When the loan falls out, much of that spend is unrecoverable.
- Faster processing and earlier intervention improve pull-through and lender profitability.

The product will use pipeline data, conditions, document status, underwriting milestones, lock expiration, title/appraisal status, and other operational signals to identify risk, explain blockers, assign ownership, and predict financial exposure. A lender can use this to prioritize the right loans, escalate the right issues, and recover more loans before they become missed-closing or lost-volume failures.

## 2. Problem Statement

### 2.1 Problem Description
Residential mortgage underwriting and closing workflows are vulnerable to a large amount of avoidable operational friction. Common examples include:

- Repetitive borrower requests for the same information
- Multiple underwriting reviews based on inconsistent interpretation of policy
- Duplicate or stale conditions that are not effectively matched to prior requests
- Incomplete documentation and inconsistent income, asset, and liability reconciliation
- Delayed employment and income verification
- Title, insurance, appraisal, and project issues identified too late
- Manual follow-up and weak prioritization of loans approaching close
- Inability to assign accountability and escalate risk in time

These problems create extended cycle times, a higher number of conditions per loan, more processor and borrower effort, and a greater likelihood of pull-through failure.

### 2.2 Why This Matters
For lenders, this is a revenue problem as much as an operation problem.

Every loan that fails to close before funding represents a lost opportunity for:

- Production revenue
- Net margin from funded loans
- Team productivity and utilization
- Borrower retention and relationship value

The PDF’s analysis suggests that operational improvements can materially improve pull-through rates and net production revenue, especially when lenders reduce cycle times and intervene earlier on at-risk loans.

### 2.3 Market Need
The mortgage industry has multiple point solutions (LOS workflows, doc collection tools, automated underwriting, verification providers, and analytics tools), but few systems connect the operational risk of a file to financial outcomes and action orchestration. Lenders need a system that can:

- detect failure risk in real time,
- explain the causes of risk,
- determine the owner of the issue,
- route work efficiently,
- and quantify the financial impact of unresolved blockers.

## 3. Product Vision

Help mortgage lenders operationalize applicable, current Fannie Mae and Freddie Mac (GSE) underwriting requirements within their existing loan workflows. DecisionAI will automate routine guideline checks and evidence gathering, identify missing support or potential deviations, and route exceptions and ambiguous cases to qualified staff. By reducing avoidable manual touchpoints and rework, the product will help lenders process loans more consistently and protect funded-loan volume while preserving accountable human review for underwriting judgments and lender-specific overlays.

The product should help lenders answer:

- Which loans are at risk of missing closing?
- Which loans are likely to fall out of the pipeline?
- What is blocking each loan from progressing?
- Who is responsible for resolution?
- What is the dollar impact of delay or failure?

## 4. Goals

### 4.1 Business Goals
- Reduce pull-through leakage and prevent lost funded-loan volume.
- Shorten time to close by accelerating issue resolution.
- Increase underwriting and operations productivity.
- Improve lender profitability by preventing preventable rework.
- Create a recurring SaaS product tied to loan performance and operational risk.

### 4.2 Customer Goals
- See which loans are at risk before they miss closing.
- Identify the specific blocker for each file.
- Eliminate duplicate requests and unnecessary rework.
- Route actions to the correct owner quickly.
- Quantify financial exposure for decision-making.

### 4.3 Product Goals
- Build a risk-scoring engine for mortgage pipeline files.
- Convert operational data into a trustable explainable risk signal.
- Integrate with existing mortgage systems without forcing replacement.
- Surface workflow actions that help teams resolve issues faster.
- Launch with a focused MVP proving business value.

## 5. Non-Goals

This product is not intended to be:

- A full replacement of the lender’s LOS
- A generic AI document reader without workflow and financial context
- A broad underwriting reasoning engine covering every mortgage rule in isolation
- A platform that requires complete system replacement for deployment
- A product focused only on document automation without closing-risk outcomes

## 6. Users and Personas

### 6.1 Primary Users

#### 1. Operations Manager
- Oversees pipeline health and team execution.
- Needs visibility into loans at risk and issue severity.
- Wants to prioritize escalations and recover close rates.

#### 2. Underwriting Manager
- Reviews high-risk files and policy exceptions.
- Needs to know which loans have unresolved findings and why.
- Wants clear prioritization and policy support.

#### 3. Processor
- Handles borrower follow-up, documentation collection, and condition clearance.
- Needs fast view of outstanding items, required actions, and missing documents.

#### 4. Loan Officer
- Owns borrower communication and progression.
- Needs to know when a file is at risk and what the customer needs to do next.

#### 5. Executive / Revenue Leader
- Measures operational efficiency and funding outcomes.
- Needs a view of pipeline health, risk exposure, and business impact.

### 6.2 Secondary Users
- Compliance teams
- Secondary sales / pricing teams
- Quality control teams
- Internal audit teams

## 7. User Needs

### 7.1 Core User Need
Users need confidence that a loan will close on time and the true reason behind any risk.

### 7.2 Specific Needs by Persona
- Operations managers need early warnings and prioritization.
- Underwriters need faster reconciliation of AUS findings and conditions.
- Processors need precise guidance and fewer repetitive patient requests.
- Loan officers need borrower-facing action lists and status clarity.
- Executives need measurable revenue protection and risk exposure insights.

## 8. Product Scope

### 8.1 In-Scope
- Pipeline ingestion from existing loan operational data sources
- Loan risk scoring and alerting
- Condition monitoring and status tracking
- Issue identification and explanation
- Ownership and assignment workflow
- Escalation logic and management dashboards
- Financial impact estimation for unresolved risks
- Pilot reporting and outcome measurement

### 8.2 Out-of-Scope for MVP
- Full autonomous underwriting decisioning
- End-to-end borrower portal functionality
- Comprehensive compliance workflow design beyond risk visibility
- Multi-lender deployment complexity beyond pilot settings
- Full AI-based policy engine in the first release

## 9. Solution Overview

The platform will ingest data from loan files and operational systems, evaluate loan-level risk using rule-based and model-assisted logic, and identify the most likely causes of delay or fallout. It will then surface actionable guidance to the right team and quantify the business exposure associated with unresolved issues.

### 9.1 Core Workflow
1. Ingest loan pipeline data from existing mortgage systems.
2. Monitor underwriting milestones and risk triggers.
3. Identify outstanding issues and unresolved conditions.
4. Score the likelihood of delay, fallout, or missed closing.
5. Explain the underlying cause and affected checklist items.
6. Route tasks to the responsible role or user.
7. Alert management when a file crosses risk thresholds.
8. Measure exposure and support action recovery decisions.

## 10. Functional Requirements

### 10.1 Pipeline Risk Dashboard
The system shall provide a dashboard that shows loan-level risk across the pipeline.

Requirements:
- Display all active loans and key status attributes
- Highlight high-risk loans by score or severity
- Show closing date, lock expiration, and days remaining
- Distinguish between risk type: underwriting delay, condition issue, title issue, verification issue, etc.
- Support filtering by team, branch, loan type, or status

### 10.2 Loan Risk Scoring
The system shall calculate a risk score for each loan based on current conditions and operational signals.

Inputs may include:
- Loan application date
- Initial underwriting submission date
- Initial underwriting decision date
- Conditions issued
- Dates conditions were submitted and cleared
- Time since last activity
- Rate-lock expiration status
- Appraisal status
- Title status
- Employment verification status
- Income and asset documentation completeness
- Outstanding condition count
- Days until closing

Outputs:
- Risk level (low, medium, high, critical)
- Confidence of risk assessment
- Root issue categories
- Recommended next actions

### 10.3 Issue Explanation Engine
The system shall identify the likely reason a loan is at risk and explain it in business terms.

Examples:
- Outstanding paystub or bank statement issue
- Employment change or verification gap
- Insurance problem
- Title issue
- Unresolved underwriting condition
- Updated credit liability
- Incomplete closing documentation

The system should explain the risk in a way that is understandable to operations and management teams, not just technical users.

### 10.4 Condition Management
The system shall track loan conditions and their statuses.

Requirements:
- Show outstanding conditions per loan
- Match conditions to supporting documents when possible
- Flag duplicates and stale items
- Highlight conditions that do not yet have supporting evidence
- Show validation status over time

### 10.5 Task Ownership and Workflow Routing
The system shall assign actions to responsible users or queues.

Requirements:
- Identify the likely owner of each issue
- Route actions based on issue type and workflow role
- Support escalation rules for aged or high-risk items
- Allow a user to acknowledge or complete work
- Maintain a clear audit trail of actions and timestamps

### 10.6 Escalation & Alerts
The system shall alert managers and team leads when thresholds are crossed.

Examples:
- Loan is high-risk and close is within 7 days
- Rate-lock expiration is approaching
- Condition remains outstanding for over 24 hours
- Loan has not had activity in a specified period
- Risk exceeds policy thresholds

### 10.7 Financial Impact Modeling
The system shall estimate the financial impact if a loan is not rescued in time.

Inputs may include:
- Loan size
- Expected margins
- Fix cost estimates
- Lock status and extension cost
- Probability of funding given resolution delay

Outputs:
- Estimated revenue at risk
- Estimated net cost of delay
- Priority score based on financial impact

### 10.8 Reporting
The system shall provide operational reporting.

Reports may include:
- At-risk pipeline summary
- Aging conditions by owner
- Close-date risk by branch or team
- Pull-through impact by loan type
- Recovery performance over time

## 11. Non-Functional Requirements

### 11.1 Reliability
- Risk calculations should be available in near real time for active pipeline loans.
- Data refresh cadence should be adequate for operational decision-making.

### 11.2 Performance
- Dashboard should render critical pipeline insights within a few seconds.
- High-priority risk alerts should trigger promptly.

### 11.3 Security & Privacy
- Mortgage and borrower data must be handled with lender-grade security controls.
- Access shall be role-based and auditable.
- Sensitive documents and loan data must be protected per privacy requirements.

### 11.4 Explainability
- Risk rankings and issue explanations must be interpretable by mortgage operations teams.
- Users should understand how the risk score was derived or what input signals contributed to it.

### 11.5 Integration Compatibility
- The system should integrate with existing LOS and operational systems rather than require a rip-and-replace.
- APIs and data connectors should support standard mortgage workflows.

## 12. Key Metrics

### 12.1 Product Metrics
- Percentage of loans identified early as high-risk
- Reduction in missed-closing loans
- Reduction in days to close
- Reduction in conditions issued per loan
- Reduction in manual rework hours
- Percentage of risk alerts acted upon within SLA

### 12.2 Business Metrics
- Incremental funded-loan volume recovered
- Increase in pull-through rate
- Reduction in lost production revenue
- Improvement in net production profitability
- Improvement in pipeline conversion efficiency

## 13. MVP Scope

The MVP should focus on the highest-value problem: preventing loan fallout and rescuing loans at risk of not closing.

### 13.1 MVP Features
1. Pipeline ingestion and loan status aggregation
2. Risk dashboard for active files
3. High-risk loan identification and prioritization
4. Outstanding condition and issue visibility
5. Explanation of likely blockers for each file
6. Assignment and escalation workflow
7. Alerting for close-date and lock-risk exposure
8. Basic financial impact estimation
9. Pilot reporting for operational validation

### 13.2 MVP Success Criteria
The MVP is successful if it can:
- identify at-risk loans before they miss key milestones,
- reduce time spent on manual status checks,
- improve issue accountability and escalation,
- and show measurable financial benefit in a pilot lender environment.

## 14. MVP Roadmap

### Phase 1: Data Foundation and Risk Visibility
- Pipeline ingestion
- Loan state consolidation
- Dashboard for active loans and current risk
- Data quality monitoring

### Phase 2: Intelligence Engine
- Closing-risk scoring
- Condition and issue recognition
- Root-cause explanation
- Initial financial exposure estimates

### Phase 3: Workflow and Action
- Alerts and escalation rules
- Role-based task assignment
- Completion tracking and workflow history

### Phase 4: Pilot and Optimization
- Pilot with lender operations teams
- Measure pull-through improvement and operational savings
- Tune rules and scoring based on real file outcomes

## 15. Risks and Mitigations

### 15.1 Risk: Data quality is inconsistent across lenders
Mitigation: start with a narrow set of high-value data sources and a data-quality layer with validation rules.

### 15.2 Risk: Lenders will not trust “black box” risk scores
Mitigation: provide explainable risk drivers and evidence-backed issue summaries.

### 15.3 Risk: Product scope expands before value is proven
Mitigation: keep MVP focused on the closing-risk and revenue-recovery use case.

### 15.4 Risk: Workflow adoption is weak if it adds burden
Mitigation: integrate with current systems and ensure actions are concise, role-specific, and directly tied to outcomes.

### 15.5 Risk: Difficult to attribute revenue impact precisely
Mitigation: start with operational metrics, stage-gated tests, and a conservative model for financial exposure based on conversion improvement and recovered loans.

## 16. Product Principles

- Solve the revenue-leak problem first, not generic automation.
- Use explainable, operationally useful risk scoring.
- Work with existing systems, not against them.
- Prioritize loans by probability and financial impact.
- Make action ownership explicit.
- Measure value in funded-loan recovery and operational time saved.

## 17. Recommendation

The highest-value initial product is a mortgage revenue recovery and closing intelligence platform focused on pipeline fallout prevention and risk recovery. The product should not begin as a full underwriting engine or generic AI document tool. It should begin as a lender-facing operational intelligence layer that protects close rates, reduces rework, and proves value through faster intervention and higher pull-through.

This product aligns directly with the pain points described in the PDF and addresses a large, economically meaningful problem in mortgage operations.

## 18. Open Questions for Product Validation

- Which lender type is the best pilot customer: mortgage bank, IMB, credit union, or broker network?
- What systems are most commonly available for pipeline data and file status integration?
- Which risk triggers and signals are most actionable for operations teams today?
- What is the minimum viable financial model to demonstrate ROI in a pilot?
- Which teams are most likely to adopt a closing-risk platform first: operations, underwriting, or executive risk management?

## 19. Appendix: Key Product Concepts

### Revenue Leakage
The point at which lender investment in a loan does not convert into a funded loan due to delay, fallout, or closure failure.

### Pull-Through Rate
The percentage of mortgage applications that successfully close and fund.

### Closing-Risk Score
A measure of how likely a loan is to miss closing, fail to complete underwriting, or fall out before funding.

### Conditional Workload Burden
The operational effort created by redundant requests, duplicate documentation, and repeated review loops.

### Action Ownership
The clear assignment of a required step to a person, team, or workflow queue responsible for resolution.

---

This PRD is grounded in the source PDF’s analysis of mortgage underwriting delays and in the executive summary created for the same opportunity. It serves as a foundation for product strategy, MVP design, and pilot validation.
