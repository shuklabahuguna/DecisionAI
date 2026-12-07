# DecisionAI

DecisionAI is a local mortgage-underwriting workflow prototype with a synthetic LOS/DMS integration test harness. It uses only Python's standard library and SQLite.

> **Demo only:** Synthetic data only. No live lender systems, LOS/DMS connectors, or executable GSE guideline rules are configured. Do not enter real borrower data or use this prototype for lending decisions.

## Click-through prototype

The static click-through can be deployed on Vercel from this repository. In the hosted prototype, sample workflow changes are stored in the browser's local storage and do not reach lender systems.

## Run locally

Requires Python 3.9 or later.

```sh
python3 decisionai_server.py
```

Open <http://127.0.0.1:8765/>. The server binds to loopback only.

## Tests

```sh
python3 -m unittest -v test_decisionai_server.py test_mock_integration_harness.py
python3 mock_integration_harness.py
```

For live smoke checks, start the server in one terminal and run `python3 test_live_smoke.py` in another.

## Product documents

- [MVP run guide](README_DecisionAI_MVP.md)
- [Product requirements](PRD_DecisionAI.md) and [regional pilot PRD](PRD_DecisionAI_RegionalPilot.md)
- [Roadmap](Product_Roadmap_DecisionAI.md), [implementation plan](Implementation_Plan_DecisionAI.md), and [backlog](Backlog_DecisionAI_Epics_User_Stories.md)
- [Technical architecture](Technical_Architecture_DecisionAI.md)
- [Test strategy](Test_Strategy_DecisionAI.md)

The local SQLite database and source-analysis PDF are intentionally not included.
