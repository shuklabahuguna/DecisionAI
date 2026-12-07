#!/usr/bin/env python3
"""Read-only smoke checks for a running local DecisionAI MVP server."""

import argparse
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def request(base_url, path):
    req = Request(base_url.rstrip("/") + path, headers={"Accept": "application/json"})
    try:
        with urlopen(req, timeout=4) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()
    except HTTPError as error:
        return error.code, error.headers.get("Content-Type", ""), error.read()


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8765", help="Local MVP base URL")
    args = parser.parse_args()
    checks = []

    def check(name, fn):
        fn()
        checks.append(name)
        print("PASS:", name)

    try:
        def ui_served():
            status, content_type, body = request(args.base_url, "/")
            expect(status == 200 and "text/html" in content_type, "UI root did not return HTML 200")
            expect(b"DecisionAI" in body, "UI response does not contain the product title")
            expect(b"Local MVP with synthetic data" not in body, "Repeated synthetic-data banner should be absent")
            expect(b"Sample data" in body and b"No live borrower records" in body, "UI must retain its sample-data indicator")
        check("local UI omits repeated banner and retains sample-data indicator", ui_served)

        def health():
            status, _, body = request(args.base_url, "/api/health")
            payload = json.loads(body)
            expect(status == 200 and payload.get("ok") is True, "Health endpoint did not return ok")
            expect(payload.get("mode") == "local-demo", "Unexpected server mode")
        check("health endpoint identifies local-demo mode", health)

        def loans():
            status, _, body = request(args.base_url, "/api/loans")
            payload = json.loads(body)
            expect(status == 200 and isinstance(payload.get("items"), list), "Loan list response invalid")
            expect(len(payload["items"]) > 0, "Synthetic seed loans are missing")
            expect(all("id" in loan and "risk" in loan for loan in payload["items"]), "Loan schema is incomplete")
        check("synthetic pipeline records are available", loans)

        def action_queue():
            status, _, body = request(args.base_url, "/api/actions")
            payload = json.loads(body)
            expect(status == 200 and isinstance(payload.get("items"), list), "Action queue response invalid")
            expect(all(row.get("status") in {"Open", "In progress", "Resolved", "Reopened"} for row in payload["items"]), "Unexpected action state")
        check("persistent local action queue responds", action_queue)

        def review_queue():
            status, _, body = request(args.base_url, "/api/reviews")
            payload = json.loads(body)
            expect(status == 200 and isinstance(payload.get("items"), list), "Review queue response invalid")
        check("human-review queue responds", review_queue)

        def gse_checks_are_inert():
            status, _, body = request(args.base_url, "/api/guideline-checks")
            payload = json.loads(body)
            expect(status == 200, "Guideline check fixture endpoint unavailable")
            expect(payload.get("ruleExecutionEnabled") is False, "Real guideline execution must remain disabled")
            expect(payload.get("mode") == "sample-only", "Guideline results must identify as sample-only")
        check("GSE results are disclosed as inert sample fixtures", gse_checks_are_inert)

        def integration_boundary():
            status, _, body = request(args.base_url, "/api/integrations")
            payload = json.loads(body)
            expect(status == 200, "Integration status unavailable")
            expect(payload.get("connectorsConfigured") is False, "No live connector should be configured in local MVP")
            expect(payload.get("writebackEnabled") is False, "LOS/DMS write-back must remain disabled")
        check("no live LOS/DMS connector or write-back is claimed", integration_boundary)

        def safety_settings():
            status, _, body = request(args.base_url, "/api/settings")
            payload = json.loads(body).get("items", {})
            expect(status == 200, "Settings endpoint unavailable")
            expect(payload.get("gse_screening_enabled", {}).get("value") is False, "GSE execution must be disabled")
            expect(payload.get("human_review_required", {}).get("value") is True, "Human review guardrail must be enabled")
            expect(payload.get("freshness_required", {}).get("value") is True, "Freshness guardrail must be enabled")
        check("GSE execution disabled; human review and freshness guardrails enabled", safety_settings)

        def reports_not_claimed():
            status, _, body = request(args.base_url, "/api/reports")
            payload = json.loads(body)
            expect(status == 200 and payload.get("ready") is False, "Pilot outcome report must remain not ready")
            expect(payload.get("observedOutcomes") is None, "No unconfigured pilot outcomes may be claimed")
        check("pilot reports do not claim unmeasured outcomes", reports_not_claimed)

        status, _, body = request(args.base_url, "/api/loans/NO-SUCH-LOAN")
        check("unknown loan returns explicit 404", lambda: expect(status == 404, "Unknown loan was not rejected"))
    except (AssertionError, URLError, TimeoutError, json.JSONDecodeError) as error:
        print("FAIL:", error, file=sys.stderr)
        return 1

    print(f"\n{len(checks)} live smoke checks passed against {args.base_url}")
    print("These checks use synthetic demo data and do not validate production security, lender integrations, or GSE rule correctness.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
