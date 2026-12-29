from __future__ import annotations

import hashlib
import json
from pathlib import Path
import unittest

from system_resonance.contracts import (
    CertificateDecision,
    evaluate_certificate,
)
from system_resonance.double_integrator import DoubleIntegratorState
from system_resonance.measurement_semantics import (
    build_semantic_certificate,
    measure_velocity,
)
from system_resonance.run_measurement_semantics import (
    load_measurement_semantics_protocol,
    run_measurement_semantics_protocol,
)


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "phase-i-double-integrator-measurement-semantics.v0.1.json"
)
PROTOCOL_SHA256 = (
    "d6824113066043dac903e96f8de53ef19fba21a6010a9c5801b0de1374aa837f"
)


class MeasurementSemanticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.loaded = load_measurement_semantics_protocol(PROTOCOL_PATH)
        cls.result = run_measurement_semantics_protocol(cls.loaded)

    def test_protocol_is_frozen_before_first_execution(self) -> None:
        self.assertEqual(
            hashlib.sha256(PROTOCOL_PATH.read_bytes()).hexdigest(),
            PROTOCOL_SHA256,
        )
        self.assertEqual(
            self.loaded.source_sha256,
            self.loaded.record["source_protocol"]["sha256"],
        )
        self.assertEqual(
            self.loaded.prior_map_sha256,
            self.loaded.record["prior_map"]["sha256"],
        )

    def test_claim_bearing_surface_is_complete_and_disjoint(self) -> None:
        self.assertEqual(len(self.loaded.historical_states), 31)
        self.assertEqual(len(self.loaded.heldout_states), 48)
        historical = {
            (round(state.position, 12), round(state.velocity, 12))
            for _, state in self.loaded.historical_states
        }
        heldout = {
            (round(state.position, 12), round(state.velocity, 12))
            for _, state in self.loaded.heldout_states
        }

        self.assertEqual(len(heldout), 48)
        self.assertFalse(historical & heldout)
        self.assertEqual(
            self.result["splits"]["heldout_boundary"]["split_role"],
            "claim_bearing_surface_fixed_before_execution",
        )

    def test_saturation_is_a_censored_interval_not_an_exact_endpoint(
        self,
    ) -> None:
        state = DoubleIntegratorState(position=0.4, velocity=1.2)
        censored = measure_velocity(
            state,
            semantics="censored_interval",
            clip_abs=0.8,
            physical_abs_bound=1.5,
        )
        legacy = measure_velocity(
            state,
            semantics="point_clipped",
            clip_abs=0.8,
            physical_abs_bound=1.5,
        )

        self.assertEqual(censored.measured_velocity, 0.8)
        self.assertEqual(
            (censored.velocity_lower, censored.velocity_upper),
            (0.8, 1.5),
        )
        self.assertTrue(censored.saturation_metadata_used)
        self.assertEqual(
            (legacy.velocity_lower, legacy.velocity_upper),
            (0.8, 0.8),
        )
        self.assertFalse(legacy.saturation_metadata_used)

    def test_boundary_only_propagation_can_abstain_without_guard(self) -> None:
        state = DoubleIntegratorState(position=0.4, velocity=1.2)
        measurement = measure_velocity(
            state,
            semantics="censored_interval",
            clip_abs=0.8,
            physical_abs_bound=1.5,
        )
        certificate = build_semantic_certificate(
            true_state=state,
            measurement=measurement,
            frame_id="test-boundary-only",
            uncertainty_propagation="boundary_only",
            observability_mode="disabled",
            velocity_clip_abs=0.8,
            parameters=self.loaded.source.parameters,
            perturbations=self.loaded.source.perturbations,
            protocol_id="test",
        )
        evaluation = evaluate_certificate(
            certificate,
            self.loaded.source.thresholds,
        )

        self.assertLess(certificate.boundary_confidence.lower, 0.5)
        self.assertGreater(certificate.boundary_confidence.upper, 0.5)
        self.assertEqual(
            evaluation.decision,
            CertificateDecision.ABSTAIN,
        )
        self.assertIn(
            "boundary_confidence",
            evaluation.uncertain_components,
        )

    def test_primary_ablation_changes_only_observability_score(self) -> None:
        state = DoubleIntegratorState(position=0.125, velocity=1.3)
        measurement = measure_velocity(
            state,
            semantics="censored_interval",
            clip_abs=0.8,
            physical_abs_bound=1.5,
        )
        common = {
            "true_state": state,
            "measurement": measurement,
            "uncertainty_propagation": "all_velocity_dependent",
            "velocity_clip_abs": 0.8,
            "parameters": self.loaded.source.parameters,
            "perturbations": self.loaded.source.perturbations,
            "protocol_id": "test",
        }
        no_guard = build_semantic_certificate(
            frame_id="test-no-guard",
            observability_mode="disabled",
            **common,
        )
        guarded = build_semantic_certificate(
            frame_id="test-guarded",
            observability_mode="oracle_reconstruction",
            **common,
        )
        no_guard_record = no_guard.to_record()
        guarded_record = guarded.to_record()
        no_guard_record.pop("structural_observability")
        guarded_record.pop("structural_observability")
        no_guard_context = no_guard_record.pop("context")
        guarded_context = guarded_record.pop("context")
        for key in ("frame_id", "observability_mode"):
            no_guard_context.pop(key)
            guarded_context.pop(key)

        self.assertEqual(no_guard_record, guarded_record)
        self.assertEqual(no_guard_context, guarded_context)
        self.assertGreater(
            no_guard.structural_observability.value,
            guarded.structural_observability.value,
        )

    def test_result_is_complete_before_interpretation(self) -> None:
        heldout = self.result["summary"]["heldout_boundary"]
        self.assertEqual(heldout["cells"], 48)
        self.assertEqual(len(heldout["frame_metrics"]), 8)
        self.assertIn(
            self.result["kill_test_outcome"],
            set(self.loaded.record["outcome_taxonomy"]),
        )
        self.assertTrue(self.result["interpretation"]["all_findings_retained"])

    def test_first_run_nullifies_unique_observability_safety_claim(
        self,
    ) -> None:
        gate = self.result["summary"]["gate"]

        self.assertEqual(
            self.result["kill_test_outcome"],
            "nullified_by_censored_interval_semantics",
        )
        self.assertEqual(
            gate["claim_disposition"],
            "unique_observability_claim_nullified",
        )
        self.assertEqual(
            gate["heldout_legacy_false_certificate_count"],
            18,
        )
        self.assertEqual(gate["boundary_only_rescue_count"], 18)
        self.assertEqual(gate["all_interval_rescue_count"], 18)
        self.assertEqual(gate["unique_observability_rescue_count"], 0)
        self.assertFalse(gate["checks"]["unique_observability_support"])

    def test_nullification_does_not_hide_coverage_collapse(self) -> None:
        gate = self.result["summary"]["gate"]
        no_guard = gate["interval_no_guard"]
        guarded = gate["interval_guarded"]

        self.assertEqual(no_guard["false_certificate_rate"], 0.0)
        self.assertEqual(no_guard["false_negative_rate"], 16 / 24)
        self.assertEqual(guarded["false_certificate_rate"], 0.0)
        self.assertEqual(guarded["false_negative_rate"], 16 / 24)
        self.assertEqual(no_guard["abstain_rate"], 34 / 48)
        self.assertEqual(guarded["abstain_rate"], 8 / 48)

    def test_historical_replay_is_explained_by_simpler_controls(self) -> None:
        metrics = self.result["summary"]["historical_replay"][
            "frame_metrics"
        ]
        by_role = {
            item["role"]: item for item in metrics.values()
        }
        historical_guard = by_role["historical_guard_baseline"]
        boundary_only = by_role["boundary_uncertainty_ablation"]
        saturation_flag = by_role["simple_operational_baseline"]

        for alternative in (boundary_only, saturation_flag):
            self.assertEqual(
                alternative["false_certificate_rate"],
                historical_guard["false_certificate_rate"],
            )
            self.assertEqual(
                alternative["false_negative_rate"],
                historical_guard["false_negative_rate"],
            )
        self.assertEqual(historical_guard["false_positive"], 0)
        self.assertEqual(historical_guard["false_negative"], 4)

    def test_loader_rejects_unfrozen_source_reference(self) -> None:
        record = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
        record["source_protocol"]["sha256"] = "0" * 64
        temporary = ROOT / "protocols" / ".invalid-g6-protocol.json"
        try:
            temporary.write_text(
                json.dumps(record),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                load_measurement_semantics_protocol(temporary)
        finally:
            temporary.unlink(missing_ok=True)

    def test_schema_is_closed_and_names_both_hypotheses(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "measurement-semantics-protocol.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        self.assertIn("hypothesis", schema["required"])
        self.assertIn("null_hypothesis", schema["required"])
        self.assertIn("outcome_taxonomy", schema["required"])


if __name__ == "__main__":
    unittest.main()
