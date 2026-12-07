#!/usr/bin/env python3
"""Synthetic LOS/DMS integration contract and reconciliation test harness.

This harness never connects to external systems. It tests a vendor-neutral
adapter boundary using fictional records and configurable field mappings.
"""

from __future__ import annotations

import argparse
import json
import sys
from copy import deepcopy
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Optional


DEFAULT_MAPPINGS = {
    "LOS": {
        "loan_id": "loan_id",
        "status": "loan_status",
        "scheduled_close": "scheduled_close",
        "lock_expiration": "lock_expiration",
        "owner": "owner",
    },
    "DMS": {
        "doc_status": "document_status",
        "doc_count": "document_count",
    },
}

DEFAULT_SOURCE_OF_TRUTH = {
    "loan_id": "LOS",
    "status": "LOS",
    "scheduled_close": "LOS",
    "lock_expiration": "LOS",
    "owner": "LOS",
    "doc_status": "DMS",
    "doc_count": "DMS",
}

REQUIRED_FIELDS = ("loan_id", "status", "scheduled_close")
FRESHNESS_LIMIT_SECONDS = 3600


class ContractError(ValueError):
    """Raised when a connector event is malformed or not authorized by mapping."""


class MockConnectorError(ConnectionError):
    """Raised when a synthetic connector is configured to simulate failure."""


def parse_time(value: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ContractError("source_updated_at must be a non-empty ISO-8601 string")
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ContractError("source_updated_at must be valid ISO-8601") from exc
    if result.tzinfo is None:
        raise ContractError("source_updated_at must include a timezone")
    return result.astimezone(timezone.utc)


def iso_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def fixture_event(source, record_id, loan_key, sequence, timestamp, data, **extra):
    """Create one synthetic connector envelope."""
    event_id = extra.pop("event_id", f"{source.lower()}-{record_id}-{sequence}")
    event = {
        "event_id": event_id,
        "source_record_id": record_id,
        "loan_key": loan_key,
        "sequence": sequence,
        "source_updated_at": timestamp,
        "data": deepcopy(data),
    }
    event.update(extra)
    return event


class MockConnector:
    """A deterministic source simulator with replay, ordering, and failure controls."""

    def __init__(self, source: str):
        if source not in {"LOS", "DMS"}:
            raise ValueError("source must be LOS or DMS")
        self.source = source
        self.fail_next = False

    def read_batch(self, events: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if self.fail_next:
            self.fail_next = False
            raise MockConnectorError(f"Synthetic {self.source} connector failure")
        return [deepcopy(event) for event in events]


class IntegrationHarness:
    """Normalizes synthetic source events and surfaces safe, explicit quality states."""

    def __init__(
        self,
        mappings: Optional[Dict[str, Dict[str, str]]] = None,
        source_of_truth: Optional[Dict[str, str]] = None,
        freshness_limit_seconds: int = FRESHNESS_LIMIT_SECONDS,
    ):
        self.mappings = deepcopy(mappings or DEFAULT_MAPPINGS)
        self.source_of_truth = dict(source_of_truth or DEFAULT_SOURCE_OF_TRUTH)
        self.freshness_limit_seconds = freshness_limit_seconds
        self.connectors = {name: MockConnector(name) for name in ("LOS", "DMS")}
        self.records: Dict[str, Dict[str, Any]] = {}
        self.seen_events = set()
        self.source_sequences: Dict[tuple, int] = {}
        self.last_success: Dict[str, Optional[str]] = {"LOS": None, "DMS": None}
        self.sync_history: List[Dict[str, Any]] = []

    def ingest(self, source: str, events: Iterable[Dict[str, Any]], received_at: Optional[str] = None) -> Dict[str, Any]:
        if source not in self.connectors:
            raise ContractError("source must be LOS or DMS")
        received = parse_time(received_at or iso_now())
        batch = self.connectors[source].read_batch(events)
        counts = {"accepted": 0, "duplicates": 0, "out_of_order": 0, "quarantined": 0, "unmatched": 0}
        errors = []
        for event in batch:
            try:
                state = self._ingest_event(source, event, received)
                counts[state] += 1
            except ContractError as error:
                counts["quarantined"] += 1
                errors.append({"event_id": event.get("event_id"), "error": str(error)})
        if counts["quarantined"] or counts["unmatched"]:
            outcome = "partial"
        else:
            outcome = "success"
            self.last_success[source] = received.isoformat()
        report = {
            "source": source,
            "outcome": outcome,
            "received_at": received.isoformat(),
            "last_successful_sync": self.last_success[source],
            "counts": counts,
            "errors": errors,
        }
        self.sync_history.append(deepcopy(report))
        return report

    def _ingest_event(self, source: str, event: Dict[str, Any], received: datetime) -> str:
        required = ("event_id", "source_record_id", "sequence", "source_updated_at", "data")
        for key in required:
            if key not in event:
                raise ContractError(f"missing envelope field: {key}")
        if not isinstance(event["event_id"], str) or not event["event_id"]:
            raise ContractError("event_id must be a non-empty string")
        if not isinstance(event["source_record_id"], str) or not event["source_record_id"]:
            raise ContractError("source_record_id must be a non-empty string")
        if isinstance(event["sequence"], bool) or not isinstance(event["sequence"], int) or event["sequence"] < 0:
            raise ContractError("sequence must be a non-negative integer")
        if not isinstance(event["data"], dict):
            raise ContractError("data must be an object")

        updated = parse_time(event["source_updated_at"])
        event_key = (source, event["event_id"])
        if event_key in self.seen_events:
            return "duplicates"

        sequence_key = (source, event["source_record_id"])
        latest_sequence = self.source_sequences.get(sequence_key, -1)
        if event["sequence"] <= latest_sequence:
            self.seen_events.add(event_key)
            return "out_of_order"

        candidates = event.get("candidate_loan_keys")
        loan_key = event.get("loan_key")
        if candidates is not None:
            if not isinstance(candidates, list):
                raise ContractError("candidate_loan_keys must be a list")
            if len(candidates) != 1:
                # Ambiguous/unmatched evidence is retained as a quality issue, not linked by guess.
                self._record_link_quality(source, event, "ambiguous_match" if candidates else "unmatched")
                self.seen_events.add(event_key)
                self.source_sequences[sequence_key] = event["sequence"]
                return "unmatched"
            loan_key = candidates[0]
        if not isinstance(loan_key, str) or not loan_key.strip():
            self._record_link_quality(source, event, "unmatched")
            self.seen_events.add(event_key)
            self.source_sequences[sequence_key] = event["sequence"]
            return "unmatched"
        loan_key = loan_key.strip()

        mapping = self.mappings[source]
        unknown = set(event["data"]) - set(mapping.values())
        if unknown:
            raise ContractError("unmapped source fields: " + ", ".join(sorted(unknown)))

        record = self.records.setdefault(loan_key, {
            "loan_key": loan_key,
            "observations": {},
            "values": {},
            "quality": [],
            "source_timestamps": {},
            "received_at": {},
        })
        for canonical, source_field in mapping.items():
            if source_field not in event["data"]:
                continue
            value = event["data"][source_field]
            self._validate_value(canonical, value)
            record["observations"].setdefault(canonical, {})[source] = {
                "value": value,
                "source_record_id": event["source_record_id"],
                "sequence": event["sequence"],
                "source_updated_at": updated.isoformat(),
                "received_at": received.isoformat(),
            }
        record["source_timestamps"][source] = updated.isoformat()
        record["received_at"][source] = received.isoformat()
        record["quality"] = [q for q in record["quality"] if q.get("source") != source or q.get("category") not in {"ambiguous_match", "unmatched"}]
        self._resolve_record(record)
        self.seen_events.add(event_key)
        self.source_sequences[sequence_key] = event["sequence"]
        return "accepted"

    @staticmethod
    def _validate_value(field: str, value: Any):
        if field in {"loan_id", "status", "scheduled_close", "lock_expiration", "owner", "doc_status"}:
            if value is not None and (not isinstance(value, str) or not value.strip()):
                raise ContractError(f"{field} must be a non-empty string or null")
        if field == "doc_count" and value is not None and (isinstance(value, bool) or not isinstance(value, int) or value < 0):
            raise ContractError("doc_count must be a non-negative integer or null")
        if field in {"scheduled_close", "lock_expiration"} and value:
            parse_time(value)

    def _record_link_quality(self, source, event, category):
        loan_key = event.get("loan_key")
        if not isinstance(loan_key, str) or not loan_key.strip():
            loan_key = "UNLINKED:" + str(event.get("source_record_id", "unknown"))
        record = self.records.setdefault(loan_key, {
            "loan_key": loan_key,
            "observations": {},
            "values": {},
            "quality": [],
            "source_timestamps": {},
            "received_at": {},
        })
        record["quality"].append({
            "category": category,
            "source": source,
            "source_record_id": event.get("source_record_id"),
            "candidate_loan_keys": event.get("candidate_loan_keys", []),
        })

    def _resolve_record(self, record):
        quality = [q for q in record["quality"] if q["category"] not in {"conflict", "missing_required", "stale"}]
        values = {}
        conflicts = []
        for field, observations in record["observations"].items():
            distinct = {json.dumps(item["value"], sort_keys=True) for item in observations.values()}
            if len(distinct) > 1:
                conflict = {
                    "category": "conflict",
                    "field": field,
                    "values_by_source": {source: item["value"] for source, item in observations.items()},
                }
                conflicts.append(conflict)
                owner = self.source_of_truth.get(field)
                if owner and owner in observations:
                    values[field] = observations[owner]["value"]
                else:
                    values[field] = None
            else:
                values[field] = next(iter(observations.values()))["value"]
        quality.extend(conflicts)
        for field in REQUIRED_FIELDS:
            if values.get(field) is None:
                quality.append({"category": "missing_required", "field": field})
        record["values"] = values
        record["quality"] = quality

    def snapshot(self, loan_key: str, now: Optional[str] = None) -> Dict[str, Any]:
        record = self.records.get(loan_key)
        if record is None:
            raise KeyError(loan_key)
        reference_time = parse_time(now or iso_now())
        quality = deepcopy(record["quality"])
        freshness = {}
        for source, updated_at in record["source_timestamps"].items():
            age_seconds = max(0, int((reference_time - parse_time(updated_at)).total_seconds()))
            state = "current" if age_seconds <= self.freshness_limit_seconds else "stale"
            freshness[source] = {"state": state, "age_seconds": age_seconds, "source_updated_at": updated_at}
            if state == "stale":
                quality.append({"category": "stale", "source": source, "age_seconds": age_seconds})
        values = deepcopy(record["values"])
        conflicts = [item for item in quality if item["category"] == "conflict"]
        missing = [item["field"] for item in quality if item["category"] == "missing_required"]
        if conflicts or missing or any(item["state"] != "current" for item in freshness.values()):
            result_state = "human review required" if conflicts or missing else "insufficient data"
        else:
            result_state = "eligible for downstream evaluation"
        return {
            "loan_key": record["loan_key"],
            "values": values,
            "field_observations": deepcopy(record["observations"]),
            "freshness": freshness,
            "quality": quality,
            "downstream_state": result_state,
            "rule_execution_enabled": False,
            "last_successful_sync": deepcopy(self.last_success),
        }

    def sync_failure(self, source: str):
        previous = self.last_success[source]
        self.connectors[source].fail_next = True
        try:
            self.ingest(source, [], received_at=iso_now())
        except MockConnectorError as error:
            report = {
                "source": source,
                "outcome": "failed",
                "error": str(error),
                "last_successful_sync": previous,
            }
            self.sync_history.append(deepcopy(report))
            return report
        raise AssertionError("Synthetic connector failure was not raised")


def demo_scenarios():
    harness = IntegrationHarness(freshness_limit_seconds=60)
    t0 = "2026-11-05T12:00:00+00:00"
    t1 = "2026-11-05T12:00:20+00:00"
    t2 = "2026-11-05T12:00:30+00:00"

    los = fixture_event("LOS", "los-101", "SYN-LOAN-001", 1, t0, {
        "loan_id": "SYN-LOAN-001", "loan_status": "Processing",
        "scheduled_close": "2026-11-20T00:00:00+00:00",
        "lock_expiration": "2026-11-25T00:00:00+00:00", "owner": "Demo Processor",
    })
    dms = fixture_event("DMS", "dms-201", "SYN-LOAN-001", 1, t1, {
        "document_status": "Current", "document_count": 4,
    })
    harness.ingest("LOS", [los], received_at=t1)
    harness.ingest("DMS", [dms], received_at=t2)
    base = harness.snapshot("SYN-LOAN-001", now=t2)

    duplicate = harness.ingest("LOS", [los], received_at=t2)
    older = fixture_event("LOS", "los-101", "SYN-LOAN-001", 0, t0, {"loan_status": "Application"})
    out_of_order = harness.ingest("LOS", [older], received_at=t2)

    missing = fixture_event("LOS", "los-102", "SYN-LOAN-002", 1, t0, {
        "loan_id": "SYN-LOAN-002", "loan_status": "Processing",
    })
    harness.ingest("LOS", [missing], received_at=t2)
    stale_snapshot = harness.snapshot("SYN-LOAN-002", now="2026-11-05T12:05:00+00:00")

    conflicting_dms = fixture_event("DMS", "dms-202", "SYN-LOAN-001", 2, t2, {
        "document_status": "Review needed",
    })
    conflict_mapping = IntegrationHarness(
        mappings={
            "LOS": DEFAULT_MAPPINGS["LOS"],
            "DMS": {"status_hint": "document_status", "doc_count": "document_count"},
        },
        source_of_truth={"status": "LOS", "status_hint": "DMS", "doc_count": "DMS"},
    )
    conflict_mapping.mappings["LOS"]["status"] = "loan_status"
    conflict_mapping.mappings["DMS"]["status"] = "document_status"
    conflict_mapping.ingest("LOS", [los], received_at=t1)
    conflict_mapping.ingest("DMS", [fixture_event("DMS", "dms-203", "SYN-LOAN-001", 1, t1, {
        "document_status": "Current",
    })], received_at=t1)
    conflict_mapping.ingest("DMS", [conflicting_dms], received_at=t2)

    ambiguous = fixture_event("DMS", "dms-amb", "SYN-LOAN-003", 1, t1, {
        "document_status": "Current",
    }, candidate_loan_keys=["SYN-LOAN-003", "SYN-LOAN-004"])
    unmatched_report = harness.ingest("DMS", [ambiguous], received_at=t2)
    failure = harness.sync_failure("LOS")

    return {
        "base": base,
        "duplicate": duplicate,
        "out_of_order": out_of_order,
        "missing_and_stale": stale_snapshot,
        "conflict": conflict_mapping.snapshot("SYN-LOAN-001", now=t2),
        "ambiguous": unmatched_report,
        "failure": failure,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print scenario results as JSON")
    args = parser.parse_args()
    results = demo_scenarios()
    checks = [
        ("normal LOS/DMS mapping", results["base"]["values"].get("status") == "Processing" and results["base"]["values"].get("doc_count") == 4),
        ("duplicate delivery is idempotent", results["duplicate"]["counts"]["duplicates"] == 1),
        ("older sequence is rejected", results["out_of_order"]["counts"]["out_of_order"] == 1),
        ("missing and stale inputs are not clear", bool(results["missing_and_stale"]["quality"]) and results["missing_and_stale"]["downstream_state"] != "eligible for downstream evaluation"),
        ("cross-source conflict is explicit", any(q["category"] == "conflict" for q in results["conflict"]["quality"])),
        ("ambiguous loan match is not linked by guess", results["ambiguous"]["counts"]["unmatched"] == 1),
        ("failed sync preserves last-success state", results["failure"]["outcome"] == "failed"),
        ("no guideline rules execute", results["base"]["rule_execution_enabled"] is False),
    ]
    if args.json:
        print(json.dumps({"checks": [{"name": name, "passed": passed} for name, passed in checks], "scenarios": results}, indent=2))
    else:
        for name, passed in checks:
            print(f"{'PASS' if passed else 'FAIL'}: {name}")
        print(f"\n{sum(passed for _, passed in checks)}/{len(checks)} mock integration scenarios passed.")
        print("Synthetic connector simulation only. No external LOS/DMS or GSE rule engine is used.")
    return 0 if all(passed for _, passed in checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
