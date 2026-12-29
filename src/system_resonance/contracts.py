"""Fail-closed contracts for the eight-component resonance certificate.

The implementation follows Equation 40 of Draft 1.5.  A threshold pass is a
decision under a declared protocol, not an unconditional claim that a system is
resonant.  Evidence stage and validity scope remain attached to every record.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from typing import Any, Mapping


CERTIFICATE_COMPONENTS = (
    "task_gain",
    "dissipation",
    "intervention_burden",
    "component_stress",
    "return_probability",
    "recovery_cost",
    "structural_observability",
    "boundary_confidence",
)


class EvidenceStage(str, Enum):
    E0 = "E0"
    E1 = "E1"
    E2 = "E2"
    E3 = "E3"
    E4 = "E4"
    E5 = "E5"


class ThresholdDirection(str, Enum):
    MINIMUM = "minimum"
    MAXIMUM = "maximum"


class ComponentDecision(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    UNCERTAIN = "uncertain"


class CertificateDecision(str, Enum):
    THRESHOLD_PASS = "threshold_pass"
    THRESHOLD_FAIL = "threshold_fail"
    ABSTAIN = "abstain"


@dataclass(frozen=True)
class MetricEstimate:
    """A point estimate and its inclusive uncertainty interval."""

    value: float
    lower: float
    upper: float
    unit: str
    method: str

    def __post_init__(self) -> None:
        for name in ("value", "lower", "upper"):
            _require_finite(name, getattr(self, name))
        if self.lower > self.value or self.value > self.upper:
            raise ValueError("metric estimate must satisfy lower <= value <= upper")
        _require_text("unit", self.unit)
        _require_text("method", self.method)

    def to_record(self) -> dict[str, Any]:
        return {
            "value": self.value,
            "lower": self.lower,
            "upper": self.upper,
            "unit": self.unit,
            "method": self.method,
        }


@dataclass(frozen=True)
class ComponentThreshold:
    direction: ThresholdDirection
    value: float
    unit: str

    def __post_init__(self) -> None:
        _require_finite("threshold value", self.value)
        _require_text("threshold unit", self.unit)

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> "ComponentThreshold":
        return cls(
            direction=ThresholdDirection(record["direction"]),
            value=float(record["value"]),
            unit=str(record["unit"]),
        )

    def to_record(self) -> dict[str, Any]:
        return {
            "direction": self.direction.value,
            "value": self.value,
            "unit": self.unit,
        }


@dataclass(frozen=True)
class ResonanceCertificate:
    """The exact eight-component profile from Draft 1.5 Equation 40."""

    task_gain: MetricEstimate
    dissipation: MetricEstimate
    intervention_burden: MetricEstimate
    component_stress: Mapping[str, MetricEstimate]
    return_probability: MetricEstimate
    recovery_cost: MetricEstimate
    structural_observability: MetricEstimate
    boundary_confidence: MetricEstimate
    evidence_stage: EvidenceStage
    validity_scope: str
    context: Mapping[str, Any]

    def __post_init__(self) -> None:
        if not self.component_stress:
            raise ValueError("component_stress must contain at least one component")
        for name, estimate in self.component_stress.items():
            _require_text("stress component name", name)
            if not isinstance(estimate, MetricEstimate):
                raise TypeError(f"component_stress[{name!r}] must be MetricEstimate")
        _require_text("validity_scope", self.validity_scope)
        if not self.context:
            raise ValueError("context must be a non-empty mapping")

    def to_record(self) -> dict[str, Any]:
        return {
            "task_gain": self.task_gain.to_record(),
            "dissipation": self.dissipation.to_record(),
            "intervention_burden": self.intervention_burden.to_record(),
            "component_stress": {
                name: estimate.to_record()
                for name, estimate in sorted(self.component_stress.items())
            },
            "return_probability": self.return_probability.to_record(),
            "recovery_cost": self.recovery_cost.to_record(),
            "structural_observability": self.structural_observability.to_record(),
            "boundary_confidence": self.boundary_confidence.to_record(),
            "evidence_stage": self.evidence_stage.value,
            "validity_scope": self.validity_scope,
            "context": dict(self.context),
        }


@dataclass(frozen=True)
class ResonanceThresholds:
    task_gain: ComponentThreshold
    dissipation: ComponentThreshold
    intervention_burden: ComponentThreshold
    component_stress: Mapping[str, ComponentThreshold]
    return_probability: ComponentThreshold
    recovery_cost: ComponentThreshold
    structural_observability: ComponentThreshold
    boundary_confidence: ComponentThreshold

    def __post_init__(self) -> None:
        if not self.component_stress:
            raise ValueError(
                "component_stress thresholds must contain at least one component"
            )

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> "ResonanceThresholds":
        missing = set(CERTIFICATE_COMPONENTS) - set(record)
        extra = set(record) - set(CERTIFICATE_COMPONENTS)
        if missing or extra:
            raise ValueError(
                "threshold record must contain exactly the eight certificate "
                f"components; missing={sorted(missing)}, extra={sorted(extra)}"
            )
        stress_record = record["component_stress"]
        if not isinstance(stress_record, Mapping) or not stress_record:
            raise ValueError("component_stress must be a non-empty mapping")
        return cls(
            task_gain=ComponentThreshold.from_record(record["task_gain"]),
            dissipation=ComponentThreshold.from_record(record["dissipation"]),
            intervention_burden=ComponentThreshold.from_record(
                record["intervention_burden"]
            ),
            component_stress={
                str(name): ComponentThreshold.from_record(threshold)
                for name, threshold in stress_record.items()
            },
            return_probability=ComponentThreshold.from_record(
                record["return_probability"]
            ),
            recovery_cost=ComponentThreshold.from_record(record["recovery_cost"]),
            structural_observability=ComponentThreshold.from_record(
                record["structural_observability"]
            ),
            boundary_confidence=ComponentThreshold.from_record(
                record["boundary_confidence"]
            ),
        )

    def to_record(self) -> dict[str, Any]:
        return {
            "task_gain": self.task_gain.to_record(),
            "dissipation": self.dissipation.to_record(),
            "intervention_burden": self.intervention_burden.to_record(),
            "component_stress": {
                name: threshold.to_record()
                for name, threshold in sorted(self.component_stress.items())
            },
            "return_probability": self.return_probability.to_record(),
            "recovery_cost": self.recovery_cost.to_record(),
            "structural_observability": (
                self.structural_observability.to_record()
            ),
            "boundary_confidence": self.boundary_confidence.to_record(),
        }


@dataclass(frozen=True)
class ComponentEvaluation:
    component: str
    decision: ComponentDecision
    estimate: MetricEstimate
    threshold: ComponentThreshold

    def to_record(self) -> dict[str, Any]:
        return {
            "component": self.component,
            "decision": self.decision.value,
            "estimate": self.estimate.to_record(),
            "threshold": self.threshold.to_record(),
        }


@dataclass(frozen=True)
class CertificateEvaluation:
    decision: CertificateDecision
    claim_label: str
    evidence_stage: EvidenceStage
    component_results: tuple[ComponentEvaluation, ...]

    @property
    def passed_components(self) -> tuple[str, ...]:
        return tuple(
            item.component
            for item in self.component_results
            if item.decision is ComponentDecision.PASS
        )

    @property
    def failed_components(self) -> tuple[str, ...]:
        return tuple(
            item.component
            for item in self.component_results
            if item.decision is ComponentDecision.FAIL
        )

    @property
    def uncertain_components(self) -> tuple[str, ...]:
        return tuple(
            item.component
            for item in self.component_results
            if item.decision is ComponentDecision.UNCERTAIN
        )

    def to_record(self) -> dict[str, Any]:
        return {
            "decision": self.decision.value,
            "claim_label": self.claim_label,
            "evidence_stage": self.evidence_stage.value,
            "passed_components": list(self.passed_components),
            "failed_components": list(self.failed_components),
            "uncertain_components": list(self.uncertain_components),
            "component_results": [
                result.to_record() for result in self.component_results
            ],
        }


def evaluate_metric(
    *,
    component: str,
    estimate: MetricEstimate,
    threshold: ComponentThreshold,
) -> ComponentEvaluation:
    """Conservatively evaluate an interval against one hard threshold."""

    if estimate.unit != threshold.unit:
        raise ValueError(
            f"unit mismatch for {component}: "
            f"{estimate.unit!r} != {threshold.unit!r}"
        )

    if threshold.direction is ThresholdDirection.MINIMUM:
        if estimate.lower >= threshold.value:
            decision = ComponentDecision.PASS
        elif estimate.upper < threshold.value:
            decision = ComponentDecision.FAIL
        else:
            decision = ComponentDecision.UNCERTAIN
    else:
        if estimate.upper <= threshold.value:
            decision = ComponentDecision.PASS
        elif estimate.lower > threshold.value:
            decision = ComponentDecision.FAIL
        else:
            decision = ComponentDecision.UNCERTAIN

    return ComponentEvaluation(
        component=component,
        decision=decision,
        estimate=estimate,
        threshold=threshold,
    )


def evaluate_certificate(
    certificate: ResonanceCertificate,
    thresholds: ResonanceThresholds,
) -> CertificateEvaluation:
    """Evaluate every component, with failure dominating abstention."""

    stress_names = set(certificate.component_stress)
    threshold_stress_names = set(thresholds.component_stress)
    if stress_names != threshold_stress_names:
        raise ValueError(
            "component_stress keys must match exactly; "
            f"certificate={sorted(stress_names)}, "
            f"thresholds={sorted(threshold_stress_names)}"
        )

    results = [
        evaluate_metric(
            component="task_gain",
            estimate=certificate.task_gain,
            threshold=thresholds.task_gain,
        ),
        evaluate_metric(
            component="dissipation",
            estimate=certificate.dissipation,
            threshold=thresholds.dissipation,
        ),
        evaluate_metric(
            component="intervention_burden",
            estimate=certificate.intervention_burden,
            threshold=thresholds.intervention_burden,
        ),
    ]
    for name in sorted(stress_names):
        results.append(
            evaluate_metric(
                component=f"component_stress.{name}",
                estimate=certificate.component_stress[name],
                threshold=thresholds.component_stress[name],
            )
        )
    results.extend(
        [
            evaluate_metric(
                component="return_probability",
                estimate=certificate.return_probability,
                threshold=thresholds.return_probability,
            ),
            evaluate_metric(
                component="recovery_cost",
                estimate=certificate.recovery_cost,
                threshold=thresholds.recovery_cost,
            ),
            evaluate_metric(
                component="structural_observability",
                estimate=certificate.structural_observability,
                threshold=thresholds.structural_observability,
            ),
            evaluate_metric(
                component="boundary_confidence",
                estimate=certificate.boundary_confidence,
                threshold=thresholds.boundary_confidence,
            ),
        ]
    )

    decisions = {result.decision for result in results}
    if ComponentDecision.FAIL in decisions:
        decision = CertificateDecision.THRESHOLD_FAIL
        claim_label = "not_a_candidate_under_declared_protocol"
    elif ComponentDecision.UNCERTAIN in decisions:
        decision = CertificateDecision.ABSTAIN
        claim_label = "abstain_due_to_threshold_uncertainty"
    else:
        decision = CertificateDecision.THRESHOLD_PASS
        claim_label = _pass_claim_label(certificate.evidence_stage)

    return CertificateEvaluation(
        decision=decision,
        claim_label=claim_label,
        evidence_stage=certificate.evidence_stage,
        component_results=tuple(results),
    )


def _pass_claim_label(stage: EvidenceStage) -> str:
    labels = {
        EvidenceStage.E0: "definition_level_candidate_only",
        EvidenceStage.E1: "implemented_candidate_only",
        EvidenceStage.E2: "synthetic_calibration_candidate",
        EvidenceStage.E3: "domain_validated_candidate",
        EvidenceStage.E4: "independently_replicated_candidate",
        EvidenceStage.E5: "mechanistically_supported_candidate",
    }
    return labels[stage]


def _require_finite(name: str, value: float) -> None:
    if not isinstance(value, (int, float)) or not math.isfinite(float(value)):
        raise ValueError(f"{name} must be finite")


def _require_text(name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
