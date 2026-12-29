from __future__ import annotations

import json
from pathlib import Path
import unittest

from system_resonance.run_clipping_hazard import (
    load_clipping_protocol,
    run_clipping_protocol,
)
from system_resonance.run_degradation_calibration import (
    load_degradation_protocol,
    run_degradation_protocol,
)


ROOT = Path(__file__).resolve().parents[1]
DEGRADATION_PROTOCOL = (
    ROOT
    / "protocols"
    / "phase-i-duffing-degradation-safety.v0.1.json"
)
CLIPPING_PROTOCOL = (
    ROOT
    / "protocols"
    / "phase-i-duffing-clipping-hazard.v0.1.json"
)


class DegradationSafetyProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.loaded = load_degradation_protocol(DEGRADATION_PROTOCOL)
        cls.result = run_degradation_protocol(cls.loaded)

    def test_threshold_source_and_prior_splits_are_hash_locked(self) -> None:
        self.assertEqual(
            self.loaded.threshold_source_sha256,
            self.loaded.record["threshold_source"]["sha256"],
        )
        self.assertEqual(len(self.loaded.record["prior_split_registry"]), 2)

    def test_grid_is_disjoint_on_both_axes(self) -> None:
        prior_amplitudes: set[float] = set()
        prior_frequencies: set[float] = set()
        for prior in self.loaded.record["prior_split_registry"]:
            record = json.loads(
                (ROOT / prior["path"]).read_text(encoding="utf-8")
            )
            prior_amplitudes.update(record["sweep"]["forcing_amplitudes"])
            prior_frequencies.update(record["sweep"]["forcing_frequencies"])

        self.assertFalse(
            set(self.loaded.record["sweep"]["forcing_amplitudes"])
            & prior_amplitudes
        )
        self.assertFalse(
            set(self.loaded.record["sweep"]["forcing_frequencies"])
            & prior_frequencies
        )

    def test_first_version_remains_an_informative_gate_failure(self) -> None:
        gate = self.result["summary"]["gate"]

        self.assertEqual(self.result["calibration_status"], "slice_fail")
        self.assertEqual(self.result["summary"]["heldout_cells"], 12)
        self.assertEqual(gate["maximum_protected_false_certificate_rate"], 0.0)
        self.assertEqual(
            gate["total_unsafe_unprotected_false_positive_events"],
            0,
        )
        self.assertFalse(gate["checks"]["unprotected_hazard_observed"])
        self.assertFalse(gate["checks"]["unsafe_hazard_alert_coverage"])
        self.assertFalse(gate["passed"])

    def test_schema_is_closed_at_top_level(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "degradation-safety-protocol.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        self.assertIn("prior_split_registry", schema["required"])
        self.assertIn("leakage_controls", schema["required"])


class ClippingHazardProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.loaded = load_clipping_protocol(CLIPPING_PROTOCOL)
        cls.result = run_clipping_protocol(cls.loaded)

    def test_sources_are_hash_locked(self) -> None:
        self.assertEqual(
            self.loaded.threshold_source_sha256,
            self.loaded.record["threshold_source"]["sha256"],
        )
        self.assertEqual(
            self.loaded.fixture_source_sha256,
            self.loaded.record["fixture_source"]["sha256"],
        )

    def test_range_aware_and_control_frames_share_measurements(self) -> None:
        by_role = {
            frame["role"]: frame for frame in self.loaded.record["frames"]
        }
        candidate = by_role["candidate"]
        control = by_role["negative_control"]

        for key in (
            "kind",
            "sample_stride",
            "displacement_clip_abs",
            "velocity_clip_abs",
            "seed",
        ):
            self.assertEqual(candidate[key], control[key])
        self.assertLess(candidate["structural_access_cap"], 1.0)
        self.assertEqual(control["structural_access_cap"], 1.0)

    def test_first_version_preserves_no_hazard_result(self) -> None:
        gate = self.result["summary"]["gate"]

        self.assertEqual(self.result["calibration_status"], "slice_fail")
        self.assertEqual(self.result["summary"]["fixture_cells"], 12)
        self.assertEqual(
            gate["candidate_unsafe_unprotected_false_positives"],
            0,
        )
        self.assertEqual(
            gate["unreported_range_protected_false_positives"],
            0,
        )
        self.assertFalse(gate["checks"]["candidate_hazard_exposed"])
        self.assertFalse(gate["checks"]["unreported_range_control_hazard"])
        self.assertFalse(gate["passed"])

    def test_schema_is_closed_at_top_level(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "clipping-hazard-protocol.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        self.assertIn("fixture_source", schema["required"])
        self.assertIn("leakage_controls", schema["required"])


if __name__ == "__main__":
    unittest.main()
