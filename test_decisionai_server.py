import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import decisionai_server


class DecisionAIApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp_dir = tempfile.TemporaryDirectory()
        decisionai_server.DB_PATH = Path(cls.temp_dir.name) / "test.sqlite3"
        decisionai_server.initialize_db()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), decisionai_server.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = "http://127.0.0.1:%s" % cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=3)
        cls.temp_dir.cleanup()

    def request(self, method, path, body=None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = Request(self.base + path, data=data, method=method)
        if data is not None:
            request.add_header("Content-Type", "application/json")
        try:
            with urlopen(request, timeout=3) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            return error.code, json.loads(error.read().decode("utf-8"))

    def test_serves_health_and_synthetic_loan_fixtures(self):
        status, health = self.request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(health["mode"], "local-demo")
        status, loans = self.request("GET", "/api/loans")
        self.assertEqual(status, 200)
        self.assertEqual(len(loans["items"]), 7)
        self.assertEqual(loans["items"][0]["id"], "LN-47830")

    def test_action_create_update_persists_and_audits(self):
        status, action = self.request("POST", "/api/actions", {
            "loan": "LN-48291", "title": "Test action", "detail": "Test detail",
            "owner": "Test User", "due": "Tomorrow", "priority": "High",
        })
        self.assertEqual(status, 201)
        action_id = action["id"]
        status, updated = self.request("PATCH", "/api/actions/" + action_id, {"status": "Resolved"})
        self.assertEqual(status, 200)
        self.assertEqual(updated["status"], "Resolved")
        status, items = self.request("GET", "/api/actions")
        self.assertEqual(status, 200)
        self.assertEqual(next(row for row in items["items"] if row["id"] == action_id)["status"], "Resolved")
        status, events = self.request("GET", "/api/audit")
        self.assertEqual(status, 200)
        self.assertTrue(any(event["event"] == "action.created" for event in events["items"]))
        self.assertTrue(any(event["event"] == "action.status_changed" for event in events["items"]))

    def test_review_disposition_is_persisted_without_changing_sample_check(self):
        status, disposition = self.request("POST", "/api/reviews/REV-204/disposition", {
            "disposition": "Need more evidence", "rationale": "Confirm the current document."
        })
        self.assertEqual(status, 201)
        self.assertEqual(disposition["disposition"], "Need more evidence")
        status, reviews = self.request("GET", "/api/reviews")
        self.assertEqual(status, 200)
        self.assertNotIn("REV-204", [row["id"] for row in reviews["items"]])
        status, checks = self.request("GET", "/api/guideline-checks")
        self.assertEqual(status, 200)
        self.assertFalse(checks["ruleExecutionEnabled"])
        self.assertTrue(any(row["loan"] == "LN-48291" for row in checks["items"]))

    def test_settings_are_versioned_and_input_is_validated(self):
        status, result = self.request("PATCH", "/api/settings", {"values": {"close_window_days": 5}})
        self.assertEqual(status, 200)
        self.assertEqual(result["items"]["close_window_days"]["value"], 5)
        self.assertEqual(result["items"]["close_window_days"]["version"], 2)
        status, error = self.request("PATCH", "/api/settings", {"values": {"unknown_setting": True}})
        self.assertEqual(status, 422)
        self.assertIn("not configurable", error["error"])
        status, error = self.request("PATCH", "/api/settings", {"values": {"gse_screening_enabled": True}})
        self.assertEqual(status, 409)
        self.assertIn("cannot be enabled", error["error"])
        status, error = self.request("PATCH", "/api/settings", {"values": {"human_review_required": False}})
        self.assertEqual(status, 409)
        self.assertIn("required safety guardrail", error["error"])

    def test_feedback_and_integration_drafts_are_durable_without_connecting(self):
        status, feedback = self.request("POST", "/api/feedback", {
            "loan": "LN-48291", "category": "insufficient explanation", "note": "Need more context."
        })
        self.assertEqual(status, 201)
        self.assertTrue(feedback["recorded"])
        status, draft = self.request("POST", "/api/integration-drafts", {
            "role": "LOS", "name": "Pilot interface", "dataScope": "Approved metadata only"
        })
        self.assertEqual(status, 201)
        self.assertEqual(draft["status"], "Draft — not connected")
        status, integrations = self.request("GET", "/api/integrations")
        self.assertEqual(status, 200)
        self.assertFalse(integrations["connectorsConfigured"])
        self.assertEqual(integrations["items"][0]["id"], draft["id"])

    def test_invalid_action_and_unknown_loan_are_rejected(self):
        status, response = self.request("POST", "/api/actions", {
            "loan": "LN-UNKNOWN", "title": "Bad", "owner": "Test", "due": "Tomorrow"
        })
        self.assertEqual(status, 422)
        self.assertIn("valid loan", response["error"])
        status, response = self.request("PATCH", "/api/actions/ACT-DOES-NOT-EXIST", {"status": "Resolved"})
        self.assertEqual(status, 404)

    def test_external_integrations_and_pilot_outcomes_are_explicitly_unconfigured(self):
        status, integration = self.request("GET", "/api/integrations")
        self.assertEqual(status, 200)
        self.assertFalse(integration["connectorsConfigured"])
        self.assertFalse(integration["writebackEnabled"])
        status, report = self.request("GET", "/api/reports")
        self.assertEqual(status, 200)
        self.assertFalse(report["ready"])
        self.assertIsNone(report["observedOutcomes"])


if __name__ == "__main__":
    unittest.main()
