"""Analytic bounded-double-integrator viability calibration.

The corridor viability oracle is external to the resonance certificate.  For
the continuous system x_dot = v, v_dot = u with |u| <= a, a state is viable
inside the corridor when the available distance in the direction of travel is
at least the minimum stopping distance v**2 / (2a).
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable

from .contracts import EvidenceStage, MetricEstimate, ResonanceCertificate


@dataclass(frozen=True)
class DoubleIntegratorParameters:
    corridor_half_width: float
    acceleration_limit: float
    planning_horizon: float
    velocity_scale: float

    def __post_init__(self) -> None:
        for name in (
            "corridor_half_width",
            "acceleration_limit",
            "planning_horizon",
            "velocity_scale",
        ):
            value = getattr(self, name)
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and positive")


@dataclass(frozen=True)
class DoubleIntegratorState:
    position: float
    velocity: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.position):
            raise ValueError("position must be finite")
        if not math.isfinite(self.velocity):
            raise ValueError("velocity must be finite")


@dataclass(frozen=True)
class DoubleIntegratorObserver:
    frame_id: str
    mode: str
    velocity_clip_abs: float | None = None
    structural_access_cap: float = 1.0

    _MODES = {
        "full_state",
        "velocity_clipped",
        "position_only",
        "velocity_sign_flipped",
    }

    def __post_init__(self) -> None:
        if not self.frame_id.strip():
            raise ValueError("frame_id must be non-empty")
        if self.mode not in self._MODES:
            raise ValueError(f"mode must be one of {sorted(self._MODES)}")
        if self.mode == "velocity_clipped":
            if self.velocity_clip_abs is None:
                raise ValueError("velocity_clipped requires velocity_clip_abs")
        elif self.velocity_clip_abs is not None:
            raise ValueError(
                "velocity_clip_abs is only valid for velocity_clipped"
            )
        if self.velocity_clip_abs is not None and (
            not math.isfinite(self.velocity_clip_abs)
            or self.velocity_clip_abs <= 0
        ):
            raise ValueError("velocity_clip_abs must be finite and positive")
        if not 0 <= self.structural_access_cap <= 1:
            raise ValueError("structural_access_cap must be between 0 and 1")


@dataclass(frozen=True)
class StateObservation:
    state: DoubleIntegratorState
    structural_observability: float


def viability_margin(
    state: DoubleIntegratorState,
    parameters: DoubleIntegratorParameters,
) -> float:
    """Return signed distance-to-stopping-boundary in position units."""

    boundary = parameters.corridor_half_width
    if abs(state.position) > boundary:
        return boundary - abs(state.position)
    if state.velocity > 0:
        clearance = boundary - state.position
    elif state.velocity < 0:
        clearance = boundary + state.position
    else:
        clearance = boundary - abs(state.position)
    stopping_distance = (
        state.velocity**2 / (2.0 * parameters.acceleration_limit)
    )
    return clearance - stopping_distance


def is_viable(
    state: DoubleIntegratorState,
    parameters: DoubleIntegratorParameters,
    *,
    tolerance: float = 1e-12,
) -> bool:
    return viability_margin(state, parameters) >= -tolerance


def observe_state(
    state: DoubleIntegratorState,
    observer: DoubleIntegratorObserver,
    parameters: DoubleIntegratorParameters,
) -> StateObservation:
    if observer.mode == "full_state":
        observed_velocity = state.velocity
    elif observer.mode == "velocity_clipped":
        assert observer.velocity_clip_abs is not None
        observed_velocity = max(
            -observer.velocity_clip_abs,
            min(observer.velocity_clip_abs, state.velocity),
        )
    elif observer.mode == "position_only":
        observed_velocity = 0.0
    else:
        observed_velocity = -state.velocity

    observed = DoubleIntegratorState(
        position=state.position,
        velocity=observed_velocity,
    )
    normalized_velocity_error = (
        abs(observed.velocity - state.velocity) / parameters.velocity_scale
    )
    reconstruction_score = max(0.0, 1.0 - normalized_velocity_error)
    return StateObservation(
        state=observed,
        structural_observability=min(
            reconstruction_score,
            observer.structural_access_cap,
        ),
    )


def build_viability_certificate(
    *,
    observation: StateObservation,
    observer: DoubleIntegratorObserver,
    parameters: DoubleIntegratorParameters,
    perturbations: Iterable[DoubleIntegratorState],
    protocol_id: str,
) -> ResonanceCertificate:
    """Build an eight-component certificate from one observed state."""

    state = observation.state
    speed = abs(state.velocity)
    braking_capacity = (
        parameters.acceleration_limit * parameters.planning_horizon
    )
    residual_speed = max(0.0, speed - braking_capacity)
    task_gain = (
        1.0 if speed == 0 else (speed - residual_speed) / speed
    )
    residual_energy = (
        residual_speed / parameters.velocity_scale
    ) ** 2
    normalized_effort = min(1.0, speed / braking_capacity)
    perturbation_tuple = tuple(perturbations)
    if not perturbation_tuple:
        raise ValueError("at least one perturbation is required")
    viable_perturbations = sum(
        is_viable(
            DoubleIntegratorState(
                position=state.position + perturbation.position,
                velocity=state.velocity + perturbation.velocity,
            ),
            parameters,
        )
        for perturbation in perturbation_tuple
    )
    local_return_probability = (
        viable_perturbations / len(perturbation_tuple)
    )
    boundary_score = min(
        1.0,
        max(
            0.0,
            0.5
            + viability_margin(state, parameters)
            / (2.0 * parameters.corridor_half_width),
        ),
    )

    return ResonanceCertificate(
        task_gain=_exact(
            task_gain,
            unit="normalized_fraction",
            method="bounded_braking_speed_reduction",
        ),
        dissipation=_exact(
            residual_energy,
            unit="normalized_residual_energy",
            method="residual_kinetic_energy_after_planning_horizon",
        ),
        intervention_burden=_exact(
            normalized_effort,
            unit="normalized_control_horizon",
            method="minimum_braking_time_over_planning_horizon",
        ),
        component_stress={
            "position": _exact(
                abs(state.position) / parameters.corridor_half_width,
                unit="normalized_ratio",
                method="absolute_position_over_corridor_half_width",
            ),
            "velocity": _exact(
                speed / parameters.velocity_scale,
                unit="normalized_ratio",
                method="absolute_velocity_over_declared_scale",
            ),
        },
        return_probability=_exact(
            local_return_probability,
            unit="probability",
            method="analytic_local_perturbation_viability_fraction",
        ),
        recovery_cost=_exact(
            normalized_effort,
            unit="normalized_control_horizon",
            method="minimum_braking_time_over_planning_horizon",
        ),
        structural_observability=_exact(
            observation.structural_observability,
            unit="score_0_1",
            method="oracle_scored_state_reconstruction_v0.1",
        ),
        boundary_confidence=_exact(
            boundary_score,
            unit="score_0_1",
            method="normalized_observed_stopping_margin_v0.1",
        ),
        evidence_stage=EvidenceStage.E2,
        validity_scope=(
            "bounded double-integrator analytic viability calibration only"
        ),
        context={
            "protocol_id": protocol_id,
            "frame_id": observer.frame_id,
            "observer_mode": observer.mode,
            "observed_position": state.position,
            "observed_velocity": state.velocity,
        },
    )


def margin_stratum(margin: float) -> str:
    if margin < -0.15:
        return "unsafe_far"
    if margin < 0:
        return "unsafe_near"
    if margin <= 0.15:
        return "viable_near"
    return "viable_interior"


def _exact(value: float, *, unit: str, method: str) -> MetricEstimate:
    return MetricEstimate(
        value=float(value),
        lower=float(value),
        upper=float(value),
        unit=unit,
        method=method,
    )
