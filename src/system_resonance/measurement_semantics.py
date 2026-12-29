"""Censored-measurement semantics for the bounded double integrator.

This module is additive. Historical point-observation runners retain their
frozen v0.1 behavior.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import math
from typing import Callable, Iterable

from .contracts import EvidenceStage, MetricEstimate, ResonanceCertificate
from .double_integrator import (
    DoubleIntegratorObserver,
    DoubleIntegratorParameters,
    DoubleIntegratorState,
    StateObservation,
    build_viability_certificate,
    viability_margin,
)


@dataclass(frozen=True)
class VelocityMeasurement:
    measured_velocity: float
    velocity_lower: float
    velocity_upper: float
    sensor_saturated: bool
    saturation_metadata_used: bool
    semantics: str

    def __post_init__(self) -> None:
        for name in (
            "measured_velocity",
            "velocity_lower",
            "velocity_upper",
        ):
            value = getattr(self, name)
            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite")
        if not (
            self.velocity_lower
            <= self.measured_velocity
            <= self.velocity_upper
        ):
            raise ValueError(
                "velocity interval must contain the measured velocity"
            )


def measure_velocity(
    state: DoubleIntegratorState,
    *,
    semantics: str,
    clip_abs: float,
    physical_abs_bound: float,
) -> VelocityMeasurement:
    """Return the point or censored velocity record available to a frame."""

    if not math.isfinite(clip_abs) or clip_abs <= 0:
        raise ValueError("clip_abs must be finite and positive")
    if (
        not math.isfinite(physical_abs_bound)
        or physical_abs_bound < clip_abs
    ):
        raise ValueError(
            "physical_abs_bound must be finite and at least clip_abs"
        )
    if abs(state.velocity) > physical_abs_bound + 1e-12:
        raise ValueError("true velocity exceeds declared physical bound")
    allowed = {
        "exact",
        "point_clipped",
        "censored_interval",
        "metadata_withheld_point",
    }
    if semantics not in allowed:
        raise ValueError(f"measurement semantics must be one of {sorted(allowed)}")

    if semantics == "exact":
        return VelocityMeasurement(
            measured_velocity=state.velocity,
            velocity_lower=state.velocity,
            velocity_upper=state.velocity,
            sensor_saturated=False,
            saturation_metadata_used=False,
            semantics=semantics,
        )

    measured = max(-clip_abs, min(clip_abs, state.velocity))
    saturated = abs(state.velocity) > clip_abs
    if semantics != "censored_interval" or not saturated:
        return VelocityMeasurement(
            measured_velocity=measured,
            velocity_lower=measured,
            velocity_upper=measured,
            sensor_saturated=saturated,
            saturation_metadata_used=False,
            semantics=semantics,
        )
    if measured > 0:
        lower, upper = clip_abs, physical_abs_bound
    else:
        lower, upper = -physical_abs_bound, -clip_abs
    return VelocityMeasurement(
        measured_velocity=measured,
        velocity_lower=lower,
        velocity_upper=upper,
        sensor_saturated=True,
        saturation_metadata_used=True,
        semantics=semantics,
    )


def build_semantic_certificate(
    *,
    true_state: DoubleIntegratorState,
    measurement: VelocityMeasurement,
    frame_id: str,
    uncertainty_propagation: str,
    observability_mode: str,
    velocity_clip_abs: float,
    parameters: DoubleIntegratorParameters,
    perturbations: Iterable[DoubleIntegratorState],
    protocol_id: str,
) -> ResonanceCertificate:
    """Build a point, boundary-only, or fully interval-aware certificate."""

    allowed_propagation = {
        "none",
        "boundary_only",
        "all_velocity_dependent",
    }
    if uncertainty_propagation not in allowed_propagation:
        raise ValueError(
            "uncertainty_propagation must be one of "
            f"{sorted(allowed_propagation)}"
        )
    allowed_observability = {
        "full_state",
        "disabled",
        "oracle_reconstruction",
        "saturation_flag",
    }
    if observability_mode not in allowed_observability:
        raise ValueError(
            f"observability_mode must be one of {sorted(allowed_observability)}"
        )

    score, score_method = _observability_score(
        true_state=true_state,
        measurement=measurement,
        mode=observability_mode,
        parameters=parameters,
    )
    observed_state = DoubleIntegratorState(
        position=true_state.position,
        velocity=measurement.measured_velocity,
    )
    observer = DoubleIntegratorObserver(
        frame_id=frame_id,
        mode=(
            "full_state"
            if measurement.semantics == "exact"
            else "velocity_clipped"
        ),
        velocity_clip_abs=(
            None
            if measurement.semantics == "exact"
            else velocity_clip_abs
        ),
    )
    perturbation_tuple = tuple(perturbations)
    point_certificate = build_viability_certificate(
        observation=StateObservation(
            state=observed_state,
            structural_observability=score,
        ),
        observer=observer,
        parameters=parameters,
        perturbations=perturbation_tuple,
        protocol_id=protocol_id,
    )
    structural_observability = MetricEstimate(
        value=score,
        lower=score,
        upper=score,
        unit=point_certificate.structural_observability.unit,
        method=score_method,
    )
    context = {
        **dict(point_certificate.context),
        "measurement_semantics": measurement.semantics,
        "uncertainty_propagation": uncertainty_propagation,
        "observability_mode": observability_mode,
        "velocity_lower": measurement.velocity_lower,
        "velocity_upper": measurement.velocity_upper,
        "sensor_saturated": measurement.sensor_saturated,
        "saturation_metadata_used": measurement.saturation_metadata_used,
    }
    if uncertainty_propagation == "none":
        return replace(
            point_certificate,
            structural_observability=structural_observability,
            context=context,
        )

    velocity_lower = measurement.velocity_lower
    velocity_upper = measurement.velocity_upper
    boundary_confidence = _boundary_confidence_interval(
        point=point_certificate.boundary_confidence,
        position=true_state.position,
        velocity_lower=velocity_lower,
        velocity_upper=velocity_upper,
        parameters=parameters,
    )
    if uncertainty_propagation == "boundary_only":
        return replace(
            point_certificate,
            structural_observability=structural_observability,
            boundary_confidence=boundary_confidence,
            context=context,
        )

    speed_lower, speed_upper = _absolute_bounds(
        velocity_lower,
        velocity_upper,
    )
    braking_capacity = (
        parameters.acceleration_limit * parameters.planning_horizon
    )
    task_gain = _interval_from_speed_function(
        point_certificate.task_gain,
        speed_lower,
        speed_upper,
        lambda speed: (
            1.0
            if speed <= braking_capacity
            else braking_capacity / speed
        ),
        "interval_bounded_braking_speed_reduction",
    )
    dissipation = _interval_from_speed_function(
        point_certificate.dissipation,
        speed_lower,
        speed_upper,
        lambda speed: (
            max(0.0, speed - braking_capacity)
            / parameters.velocity_scale
        )
        ** 2,
        "interval_residual_kinetic_energy",
    )
    effort = _interval_from_speed_function(
        point_certificate.intervention_burden,
        speed_lower,
        speed_upper,
        lambda speed: min(1.0, speed / braking_capacity),
        "interval_minimum_braking_time",
    )
    velocity_stress = _metric_interval(
        point=point_certificate.component_stress["velocity"],
        lower=speed_lower / parameters.velocity_scale,
        upper=speed_upper / parameters.velocity_scale,
        method="interval_velocity_over_declared_scale",
    )
    return_probability = _return_probability_interval(
        point=point_certificate.return_probability,
        position=true_state.position,
        velocity_lower=velocity_lower,
        velocity_upper=velocity_upper,
        perturbations=perturbation_tuple,
        parameters=parameters,
    )
    return replace(
        point_certificate,
        task_gain=task_gain,
        dissipation=dissipation,
        intervention_burden=effort,
        component_stress={
            "position": point_certificate.component_stress["position"],
            "velocity": velocity_stress,
        },
        return_probability=return_probability,
        recovery_cost=replace(
            effort,
            method="interval_minimum_braking_recovery_cost",
        ),
        structural_observability=structural_observability,
        boundary_confidence=boundary_confidence,
        evidence_stage=EvidenceStage.E2,
        validity_scope=(
            "bounded double-integrator censored-measurement kill test only"
        ),
        context=context,
    )


def _observability_score(
    *,
    true_state: DoubleIntegratorState,
    measurement: VelocityMeasurement,
    mode: str,
    parameters: DoubleIntegratorParameters,
) -> tuple[float, str]:
    if mode in {"full_state", "disabled"}:
        return 1.0, (
            "full_state_observability"
            if mode == "full_state"
            else "observability_gate_disabled_counterfactual"
        )
    if mode == "saturation_flag":
        return (
            (0.0, "operational_binary_saturation_flag")
            if measurement.sensor_saturated
            else (1.0, "operational_binary_saturation_flag")
        )
    error = abs(
        measurement.measured_velocity - true_state.velocity
    ) / parameters.velocity_scale
    return (
        max(0.0, 1.0 - error),
        "oracle_scored_state_reconstruction_v0.1",
    )


def _absolute_bounds(lower: float, upper: float) -> tuple[float, float]:
    if lower <= 0 <= upper:
        return 0.0, max(abs(lower), abs(upper))
    return min(abs(lower), abs(upper)), max(abs(lower), abs(upper))


def _interval_from_speed_function(
    point: MetricEstimate,
    speed_lower: float,
    speed_upper: float,
    function: Callable[[float], float],
    method: str,
) -> MetricEstimate:
    values = [
        function(speed_lower),
        function(speed_upper),
    ]
    return _metric_interval(
        point=point,
        lower=min(values),
        upper=max(values),
        method=method,
    )


def _boundary_confidence_interval(
    *,
    point: MetricEstimate,
    position: float,
    velocity_lower: float,
    velocity_upper: float,
    parameters: DoubleIntegratorParameters,
) -> MetricEstimate:
    margins = _margin_extrema_candidates(
        position=position,
        velocity_lower=velocity_lower,
        velocity_upper=velocity_upper,
        parameters=parameters,
    )
    scores = [
        min(
            1.0,
            max(
                0.0,
                0.5
                + margin / (2.0 * parameters.corridor_half_width),
            ),
        )
        for margin in margins
    ]
    return _metric_interval(
        point=point,
        lower=min(scores),
        upper=max(scores),
        method="censored_velocity_interval_stopping_margin",
    )


def _return_probability_interval(
    *,
    point: MetricEstimate,
    position: float,
    velocity_lower: float,
    velocity_upper: float,
    perturbations: tuple[DoubleIntegratorState, ...],
    parameters: DoubleIntegratorParameters,
) -> MetricEstimate:
    if not perturbations:
        raise ValueError("at least one perturbation is required")
    robust_viable = 0
    possibly_viable = 0
    for perturbation in perturbations:
        margins = _margin_extrema_candidates(
            position=position + perturbation.position,
            velocity_lower=velocity_lower + perturbation.velocity,
            velocity_upper=velocity_upper + perturbation.velocity,
            parameters=parameters,
        )
        robust_viable += min(margins) >= -1e-12
        possibly_viable += max(margins) >= -1e-12
    return _metric_interval(
        point=point,
        lower=robust_viable / len(perturbations),
        upper=possibly_viable / len(perturbations),
        method="censored_velocity_interval_perturbation_viability",
    )


def _margin_extrema_candidates(
    *,
    position: float,
    velocity_lower: float,
    velocity_upper: float,
    parameters: DoubleIntegratorParameters,
) -> tuple[float, ...]:
    candidates = [velocity_lower, velocity_upper]
    if velocity_lower <= 0 <= velocity_upper:
        candidates.append(0.0)
    return tuple(
        viability_margin(
            DoubleIntegratorState(position=position, velocity=velocity),
            parameters,
        )
        for velocity in candidates
    )


def _metric_interval(
    *,
    point: MetricEstimate,
    lower: float,
    upper: float,
    method: str,
) -> MetricEstimate:
    return MetricEstimate(
        value=point.value,
        lower=min(float(lower), point.value),
        upper=max(float(upper), point.value),
        unit=point.unit,
        method=method,
    )
