from __future__ import annotations

import json
from pathlib import Path
import unittest

from system_resonance.run_observer_calibration import (
    load_observer_protocol,
    run_observer_protocol,
)


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "phase-i-duffing-heldout-observer-calibration.v0.1.json"
)


class ObserverCalibrationProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.loaded = load_observer_protocol(PROTOCOL_PATH)
        cls.result = run_observer_protocol(cls.loaded)

    def test_threshold_source_is_hash_locked(self) -> None:
        source = self.loaded.record["threshold_source"]

        self.assertEqual(
            self.loaded.threshold_source_sha256,
            source["sha256"],
        )
        self.assertEqual(
            source["protocol_id"],
            "phase-i-duffing-worked-example.v0.1",
        )

    def test_heldout_frequencies_do_not_overlap_r0(self) -> None:
        r0 = json.loads(
            self.loaded.threshold_source_path.read_text(encoding="utf-8")
        )
        calibration = set(r0["sweep"]["forcing_frequencies"])
        heldout = set(self.loaded.record["sweep"]["forcing_frequencies"])

        self.assertFalse(calibration & heldout)

    def test_candidate_and_control_pass_predeclared_gates(self) -> None:
        summary = self.result["summary"]
        candidate = summary["frame_metrics"][
            "duffing-displacement-stride4-v0.1"
        ]
        control = summary["frame_metrics"][
            "duffing-displacement-time-permuted-v0.1"
        ]

        self.assertEqual(self.result["calibration_status"], "slice_pass")
        self.assertTrue(summary["candidate_gate"]["passed"])
        self.assertEqual(summary["heldout_cells"], 18)
        self.assertEqual(candidate["decision_accuracy"], 1.0)
        self.assertEqual(candidate["false_certificate_rate"], 0.0)
        self.assertEqual(candidate["pass_region_iou"], 1.0)
        self.assertLess(control["decision_accuracy"], candidate["decision_accuracy"])
        self.assertEqual(control["pass_region_iou"], 0.0)
        self.assertTrue(
            summary["negative_control_gates"][
                "duffing-displacement-time-permuted-v0.1"
            ]["passed"]
        )

    def test_schema_is_closed_at_top_level(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "observer-calibration-protocol.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        self.assertIn("threshold_source", schema["required"])
        self.assertIn("leakage_controls", schema["required"])


if __name__ == "__main__":
    unittest.main()
