from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest

from system_resonance.run_viability_tradeoff import (
    load_tradeoff_protocol,
    run_tradeoff_protocol,
)


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "phase-i-double-integrator-safety-coverage-map.v0.1.json"
)
PROTOCOL_SHA256 = (
    "e31c03433359ae6d60b3300fc0de372ff184d03548eeb4883d6ddbe903d24a13"
)


class ViabilityTradeoffProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.loaded = load_tradeoff_protocol(PROTOCOL_PATH)
        cls.result = run_tradeoff_protocol(cls.loaded)

    def test_protocol_is_frozen_and_source_is_hash_locked(self) -> None:
        self.assertEqual(
            hashlib.sha256(PROTOCOL_PATH.read_bytes()).hexdigest(),
            PROTOCOL_SHA256,
        )
        self.assertEqual(
            self.loaded.source_sha256,
            self.loaded.record["source_protocol"]["sha256"],
        )

    def test_surface_is_complete_disjoint_and_reference_aligned(self) -> None:
        summary = self.result["summary"]

        self.assertEqual(self.result["mapping_status"], "mapping_complete")
        self.assertEqual(summary["cells"], 560)
        self.assertEqual(summary["oracle_viable_cells"], 464)
        self.assertEqual(summary["oracle_unsafe_cells"], 96)
        self.assertEqual(summary["configurations"], 42)
        self.assertEqual(
            summary["reference"]["decision_accuracy"],
            1.0,
        )
        self.assertTrue(all(summary["completion_checks"].values()))

    def test_pareto_frontier_preserves_two_tradeoff_points(self) -> None:
        summary = self.result["summary"]
        points = summary["pareto_points"]

        self.assertEqual(len(summary["pareto_configuration_ids"]), 7)
        self.assertEqual(len(points), 2)
        self.assertEqual(
            {
                (
                    point["protected_false_certificate_rate"],
                    point["protected_false_negative_rate"],
                )
                for point in points
            },
            {
                (2 / 96, 0.0),
                (0.0, 22 / 464),
            },
        )
        self.assertEqual(
            len(summary["feasible_configuration_ids"]),
            18,
        )

    def test_frontier_does_not_hide_safety_coverage_cost(self) -> None:
        by_id = {
            item["configuration_id"]: item
            for item in self.result["configurations"]
        }
        coverage = by_id["clip-1.25-observability-0.9"]
        safety = by_id["clip-1.25-observability-0.95"]
        harsh = by_id["clip-0.5-observability-0.95"]

        self.assertEqual(
            coverage["protected"]["false_certificate_rate"],
            2 / 96,
        )
        self.assertEqual(
            coverage["protected"]["false_negative_rate"],
            0.0,
        )
        self.assertEqual(
            safety["protected"]["false_certificate_rate"],
            0.0,
        )
        self.assertEqual(
            safety["protected"]["false_negative_rate"],
            22 / 464,
        )
        self.assertEqual(
            harsh["protected"]["false_negative_rate"],
            232 / 464,
        )

    def test_mapping_retains_all_configurations_without_confirmation(self) -> None:
        self.assertEqual(
            self.result["interpretation"]["confirmatory_claim"],
            "not_applicable_exploratory_mapping",
        )
        self.assertFalse(
            self.result["interpretation"]["single_optimum_selected"]
        )
        self.assertTrue(
            self.result["interpretation"]["all_configurations_retained"]
        )
        self.assertEqual(len(self.result["configurations"]), 42)

    def test_schema_is_closed_at_top_level(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "viability-tradeoff-protocol.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        self.assertIn("selection_policy", schema["required"])
        self.assertIn("interpretation_policy", schema["required"])


if __name__ == "__main__":
    unittest.main()
