from __future__ import annotations

import unittest

from jumpstart.factory_health import summarize_factory_records


def record(timestamp: str, task: str, status: str, *, reason: str | None = None) -> dict:
    event = {"task": task, "status": status}
    if reason:
        event["reason"] = reason
    return {"recorded_at": timestamp, "event": event}


class FactoryHealthTests(unittest.TestCase):
    def test_reports_cycle_review_volume_and_off_ramps(self) -> None:
        records = [
            record("2026-06-20T10:00:00+00:00", "T-001", "task_started"),
            record("2026-06-20T10:05:00+00:00", "T-001", "review_feedback"),
            record("2026-06-20T10:30:00+00:00", "T-001", "shipped"),
            record("2026-06-20T11:00:00+00:00", "T-002", "task_started"),
            record(
                "2026-06-20T11:10:00+00:00",
                "T-002",
                "off_ramp",
                reason="production_data_required",
            ),
        ]

        report = summarize_factory_records(records)

        self.assertEqual(report["tasks_observed"], 2)
        self.assertEqual(report["tasks_shipped"], 1)
        self.assertEqual(report["median_cycle_seconds"], 1800.0)
        self.assertEqual(report["review_feedback_events"], 1)
        self.assertEqual(report["off_ramped_tasks"], 1)
        self.assertEqual(report["factory_applicability_pct"], 50.0)
        self.assertEqual(
            report["off_ramp_reasons"], {"production_data_required": 1}
        )

    def test_empty_report_uses_unknown_rates(self) -> None:
        report = summarize_factory_records([])
        self.assertIsNone(report["median_cycle_seconds"])
        self.assertIsNone(report["factory_applicability_pct"])

    def test_shipped_without_start_counts_without_inventing_cycle_time(self) -> None:
        report = summarize_factory_records(
            [record("2026-06-20T12:00:00+00:00", "T-003", "shipped")]
        )
        self.assertEqual(report["tasks_shipped"], 1)
        self.assertIsNone(report["median_cycle_seconds"])


if __name__ == "__main__":
    unittest.main()
