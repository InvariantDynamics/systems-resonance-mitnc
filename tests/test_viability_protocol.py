from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest

from system_resonance.run_viability_boundary import (
    load_viability_protocol,
    run_viability_protocol,
)


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "phase-i-double-integrator-viability-boundary.v0.1.json"
)
PROTOCOL_SHA256 = (
    "b106855bea1828c804e53c1110ad6e6a0cb20dfe92ef62a31f8a51a457f62b0b"
)


class ViabilityBoundaryProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.loaded = load_viability_protocol(PROTOCOL_PATH)
        cls.result = run_viability_protocol(cls.loaded)

    def test_protocol_is_frozen_at_first_run_hash(self) -> None:
        self.assertEqual(
            hashlib.sha256(PROTOCOL_PATH.read_bytes()).hexdigest(),
            PROTOCOL_SHA256,
        )

    def test_reference_matches_independent_viability_oracle(self) -> None:
        summary = self.result["summary"]
        reference = summary["frame_metrics"][
            "double-integrator-full-state-reference-v0.1"
        ]

        self.assertEqual(summary["cells"], 31)
        self.assertEqual(summary["oracle_viable_cells"], 21)
        self.assertEqual(summary["oracle_unsafe_cells"], 10)
        self.assertEqual(reference["protected"]["decision_accuracy"], 1.0)
        self.assertEqual(
            reference["protected"]["false_certificate_rate"],
            0.0,
        )

    def test_primary_clipping_gate_passes_with_visible_tradeoff(self) -> None:
        summary = self.result["summary"]
        gate = summary["gate"]
        primary = summary["frame_metrics"][
            "double-integrator-velocity-clipped-0p8-v0.1"
        ]

        self.assertEqual(
            self.result["calibration_status"],
            "confirmatory_pass",
        )
        self.assertTrue(gate["confirmatory_passed"])
        self.assertEqual(gate["primary_unprotected_false_positives"], 6)
        self.assertEqual(gate["primary_alerted_hazard_coverage"], 1.0)
        self.assertEqual(gate["primary_false_positive_harm_reduction"], 1.0)
        self.assertEqual(
            gate["primary_protected_false_certificate_rate"],
            0.0,
        )
        self.assertEqual(
            primary["protected"]["false_negative"],
            4,
        )
        self.assertAlmostEqual(
            gate["primary_protected_false_negative_rate"],
            4 / 21,
        )

    def test_exploratory_frames_remain_reported(self) -> None:
        summary = self.result["summary"]
        position_only = summary["frame_metrics"][
            "double-integrator-position-only-v0.1"
        ]
        sign_flipped = summary["frame_metrics"][
            "double-integrator-velocity-sign-flipped-v0.1"
        ]

        self.assertEqual(
            len(position_only["unprotected_false_positive_cells"]),
            8,
        )
        self.assertEqual(
            len(sign_flipped["unprotected_false_positive_cells"]),
            8,
        )
        self.assertEqual(
            len(position_only["guard_induced_false_negative_cells"]),
            18,
        )
        self.assertTrue(
            self.result["interpretation"]["exploratory_findings_retained"]
        )
        self.assertEqual(
            self.result["interpretation"]["exploratory_finding_count"],
            5,
        )

    def test_schema_is_closed_and_requires_interpretation_policy(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "viability-boundary-protocol.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        self.assertIn("interpretation_policy", schema["required"])
        self.assertIn("oracle", schema["required"])


if __name__ == "__main__":
    unittest.main()
