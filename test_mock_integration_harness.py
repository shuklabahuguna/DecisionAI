import unittest

from mock_integration_harness import IntegrationHarness, demo_scenarios, fixture_event


class MockIntegrationHarnessTests(unittest.TestCase):
    def setUp(self):
        self.harness = IntegrationHarness(freshness_limit_seconds=60)
        self.t0 = "2026-11-05T12:00:00+00:00"
        self.t1 = "2026-11-05T12:00:20+00:00"
        self.t2 = "2026-11-05T12:00:30+00:00"

    def los_event(self, sequence=1, timestamp=None, event_id=None, data=None):
        return fixture_event(
            "LOS", "los-001", "SYN-LOAN-001", sequence, timestamp or self.t0,
            data or {
                "loan_id": "SYN-LOAN-001",
                "loan_status": "Processing",
                "scheduled_close": "2026-11-20T00:00:00+00:00",
                "lock_expiration": "2026-11-25T00:00:00+00:00",
                "owner": "Synthetic Processor",
            },
            **({"event_id": event_id} if event_id else {}),
        )

    def test_normalizes_and_joins_synthetic_los_and_dms_by_explicit_loan_key(self):
        self.harness.ingest("LOS", [self.los_event()], received_at=self.t1)
        dms = fixture_event("DMS", "dms-001", "SYN-LOAN-001", 1, self.t1, {
            "document_status": "Current", "document_count": 4,
        })
        self.harness.ingest("DMS", [dms], received_at=self.t2)
        snapshot = self.harness.snapshot("SYN-LOAN-001", now=self.t2)
        self.assertEqual(snapshot["values"]["loan_id"], "SYN-LOAN-001")
        self.assertEqual(snapshot["values"]["status"], "Processing")
        self.assertEqual(snapshot["values"]["doc_count"], 4)
        self.assertEqual(snapshot["downstream_state"], "eligible for downstream evaluation")
        self.assertFalse(snapshot["rule_execution_enabled"])

    def test_duplicate_delivery_is_idempotent(self):
        event = self.los_event()
        first = self.harness.ingest("LOS", [event], received_at=self.t1)
        second = self.harness.ingest("LOS", [event], received_at=self.t2)
        self.assertEqual(first["counts"]["accepted"], 1)
        self.assertEqual(second["counts"]["duplicates"], 1)
        self.assertEqual(self.harness.records["SYN-LOAN-001"]["observations"]["status"]["LOS"]["sequence"], 1)

    def test_out_of_order_sequence_does_not_replace_newer_record(self):
        newer = self.los_event(sequence=2, timestamp=self.t1, data={
            "loan_id": "SYN-LOAN-001",
            "loan_status": "Underwriting",
            "scheduled_close": "2026-11-20T00:00:00+00:00",
        })
        older = self.los_event(sequence=1, timestamp=self.t0, event_id="los-old", data={
            "loan_id": "SYN-LOAN-001", "loan_status": "Application",
        })
        self.harness.ingest("LOS", [newer], received_at=self.t1)
        report = self.harness.ingest("LOS", [older], received_at=self.t2)
        self.assertEqual(report["counts"]["out_of_order"], 1)
        self.assertEqual(self.harness.snapshot("SYN-LOAN-001", now=self.t2)["values"]["status"], "Underwriting")

    def test_missing_required_field_is_flagged_and_not_clear(self):
        event = fixture_event("LOS", "los-missing", "SYN-LOAN-002", 1, self.t0, {
            "loan_id": "SYN-LOAN-002", "loan_status": "Processing",
        })
        self.harness.ingest("LOS", [event], received_at=self.t1)
        snapshot = self.harness.snapshot("SYN-LOAN-002", now=self.t2)
        self.assertIn({"category": "missing_required", "field": "scheduled_close"}, snapshot["quality"])
        self.assertEqual(snapshot["downstream_state"], "human review required")

    def test_stale_input_is_reported_as_insufficient_data(self):
        self.harness.ingest("LOS", [self.los_event()], received_at=self.t1)
        snapshot = self.harness.snapshot("SYN-LOAN-001", now="2026-11-05T12:05:00+00:00")
        self.assertTrue(any(item["category"] == "stale" for item in snapshot["quality"]))
        self.assertEqual(snapshot["downstream_state"], "insufficient data")

    def test_conflicting_sources_are_preserved_and_authoritative_value_is_explicit(self):
        harness = IntegrationHarness(
            mappings={
                "LOS": {"loan_id": "loan_id", "status": "loan_status", "scheduled_close": "scheduled_close"},
                "DMS": {"status": "document_status"},
            },
            source_of_truth={"loan_id": "LOS", "status": "LOS", "scheduled_close": "LOS"},
        )
        los = fixture_event("LOS", "los-1", "SYN-LOAN-001", 1, self.t0, {
            "loan_id": "SYN-LOAN-001", "loan_status": "Processing",
            "scheduled_close": "2026-11-20T00:00:00+00:00",
        })
        dms = fixture_event("DMS", "dms-1", "SYN-LOAN-001", 1, self.t1, {
            "document_status": "Review needed",
        })
        harness.ingest("LOS", [los], received_at=self.t1)
        harness.ingest("DMS", [dms], received_at=self.t2)
        snapshot = harness.snapshot("SYN-LOAN-001", now=self.t2)
        conflict = next(item for item in snapshot["quality"] if item["category"] == "conflict")
        self.assertEqual(conflict["values_by_source"], {"LOS": "Processing", "DMS": "Review needed"})
        self.assertEqual(snapshot["values"]["status"], "Processing")
        self.assertEqual(snapshot["downstream_state"], "human review required")

    def test_ambiguous_or_unmatched_document_reference_is_not_guessed(self):
        event = fixture_event("DMS", "dms-amb", "SYN-LOAN-X", 1, self.t0, {
            "document_status": "Current",
        }, candidate_loan_keys=["SYN-LOAN-001", "SYN-LOAN-002"])
        report = self.harness.ingest("DMS", [event], received_at=self.t1)
        self.assertEqual(report["counts"]["unmatched"], 1)
        self.assertNotIn("SYN-LOAN-001", self.harness.records)
        self.assertNotIn("SYN-LOAN-002", self.harness.records)

    def test_malformed_and_unmapped_events_are_quarantined_explicitly(self):
        missing_envelope = {"event_id": "x"}
        unmapped = fixture_event("LOS", "los-bad", "SYN-LOAN-001", 1, self.t0, {
            "loan_status": "Processing", "unexpected_sensitive_field": "synthetic-only",
        })
        report = self.harness.ingest("LOS", [missing_envelope, unmapped], received_at=self.t1)
        self.assertEqual(report["outcome"], "partial")
        self.assertEqual(report["counts"]["quarantined"], 2)
        self.assertTrue(any("unmapped source fields" in item["error"] for item in report["errors"]))

    def test_failed_sync_keeps_last_successful_watermark(self):
        self.harness.ingest("LOS", [self.los_event()], received_at=self.t1)
        previous = self.harness.last_success["LOS"]
        report = self.harness.sync_failure("LOS")
        self.assertEqual(report["outcome"], "failed")
        self.assertEqual(report["last_successful_sync"], previous)
        self.assertEqual(self.harness.last_success["LOS"], previous)
        self.assertIsInstance(self.harness.connectors["LOS"].read_batch([]), list)

    def test_invalid_timezone_and_negative_document_count_are_rejected(self):
        bad_time = self.harness.ingest(
            "LOS", [fixture_event("LOS", "bad-time", "SYN-X", 1, "2026-11-05T12:00:00", {})],
            received_at=self.t1,
        )
        self.assertEqual(bad_time["counts"]["quarantined"], 1)
        self.assertIn("timezone", bad_time["errors"][0]["error"])
        bad_count = fixture_event("DMS", "bad-count", "SYN-X", 1, self.t0, {"document_count": -1})
        report = self.harness.ingest("DMS", [bad_count], received_at=self.t1)
        self.assertEqual(report["counts"]["quarantined"], 1)

    def test_demo_scenario_runner_passes_all_expected_cases(self):
        results = demo_scenarios()
        self.assertEqual(results["duplicate"]["counts"]["duplicates"], 1)
        self.assertEqual(results["out_of_order"]["counts"]["out_of_order"], 1)
        self.assertEqual(results["ambiguous"]["counts"]["unmatched"], 1)
        self.assertEqual(results["failure"]["outcome"], "failed")
        self.assertFalse(results["base"]["rule_execution_enabled"])


if __name__ == "__main__":
    unittest.main()
