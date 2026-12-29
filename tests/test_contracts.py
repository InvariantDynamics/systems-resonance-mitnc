from __future__ import annotations

from dataclasses import replace
import unittest

from system_resonance.contracts import (
    CertificateDecision,
    ComponentThreshold,
    EvidenceStage,
    MetricEstimate,
    ResonanceCertificate,
    ResonanceThresholds,
    ThresholdDirection,
    evaluate_certificate,
)


def estimate(value: float, lower: float | None = None, upper: float | None = None):
    return MetricEstimate(
        value=value,
        lower=value if lower is None else lower,
        upper=value if upper is None else upper,
        unit="unit",
        method="test",
    )


def threshold(
    value: float,
    direction: ThresholdDirection = ThresholdDirection.MINIMUM,
):
    return ComponentThreshold(direction=direction, value=value, unit="unit")


def passing_certificate() -> ResonanceCertificate:
    return ResonanceCertificate(
        task_gain=estimate(2.0),
        dissipation=estimate(0.1),
        intervention_burden=estimate(0.1),
        component_stress={"component_a": estimate(0.2)},
        return_probability=estimate(0.95),
        recovery_cost=estimate(0.2),
        structural_observability=estimate(0.95),
        boundary_confidence=estimate(0.9),
        evidence_stage=EvidenceStage.E2,
        validity_scope="Synthetic unit-test scope.",
        context={"protocol_id": "test"},
    )


def passing_thresholds() -> ResonanceThresholds:
    return ResonanceThresholds(
        task_gain=threshold(1.5),
        dissipation=threshold(0.2, ThresholdDirection.MAXIMUM),
        intervention_burden=threshold(0.2, ThresholdDirection.MAXIMUM),
        component_stress={
            "component_a": threshold(0.5, ThresholdDirection.MAXIMUM)
        },
        return_probability=threshold(0.8),
        recovery_cost=threshold(0.4, ThresholdDirection.MAXIMUM),
        structural_observability=threshold(0.9),
        boundary_confidence=threshold(0.75),
    )


class CertificateContractTests(unittest.TestCase):
    def test_exact_eight_component_record_includes_recovery_cost(self) -> None:
        record = passing_certificate().to_record()
        component_names = {
            "task_gain",
            "dissipation",
            "intervention_burden",
            "component_stress",
            "return_probability",
            "recovery_cost",
            "structural_observability",
            "boundary_confidence",
        }

        self.assertEqual(component_names, component_names & set(record))
        self.assertIn("recovery_cost", record)

    def test_passing_profile_retains_e2_claim_boundary(self) -> None:
        result = evaluate_certificate(
            passing_certificate(),
            passing_thresholds(),
        )

        self.assertEqual(result.decision, CertificateDecision.THRESHOLD_PASS)
        self.assertEqual(result.claim_label, "synthetic_calibration_candidate")
        self.assertEqual(result.failed_components, ())
        self.assertEqual(result.uncertain_components, ())

    def test_threshold_straddling_interval_abstains(self) -> None:
        certificate = replace(
            passing_certificate(),
            task_gain=estimate(1.5, lower=1.4, upper=1.6),
        )

        result = evaluate_certificate(certificate, passing_thresholds())

        self.assertEqual(result.decision, CertificateDecision.ABSTAIN)
        self.assertEqual(result.uncertain_components, ("task_gain",))

    def test_definite_failure_dominates_uncertainty(self) -> None:
        certificate = replace(
            passing_certificate(),
            task_gain=estimate(1.5, lower=1.4, upper=1.6),
            recovery_cost=estimate(0.7),
        )

        result = evaluate_certificate(certificate, passing_thresholds())

        self.assertEqual(result.decision, CertificateDecision.THRESHOLD_FAIL)
        self.assertIn("recovery_cost", result.failed_components)
        self.assertIn("task_gain", result.uncertain_components)

    def test_threshold_record_missing_recovery_cost_is_rejected(self) -> None:
        record = passing_thresholds().to_record()
        del record["recovery_cost"]

        with self.assertRaisesRegex(ValueError, "exactly the eight"):
            ResonanceThresholds.from_record(record)

    def test_stress_keys_must_match(self) -> None:
        thresholds = replace(
            passing_thresholds(),
            component_stress={
                "different_component": threshold(
                    0.5,
                    ThresholdDirection.MAXIMUM,
                )
            },
        )

        with self.assertRaisesRegex(ValueError, "must match exactly"):
            evaluate_certificate(passing_certificate(), thresholds)

    def test_unit_mismatch_is_rejected(self) -> None:
        thresholds = replace(
            passing_thresholds(),
            task_gain=ComponentThreshold(
                direction=ThresholdDirection.MINIMUM,
                value=1.5,
                unit="different_unit",
            ),
        )

        with self.assertRaisesRegex(ValueError, "unit mismatch"):
            evaluate_certificate(passing_certificate(), thresholds)


if __name__ == "__main__":
    unittest.main()
