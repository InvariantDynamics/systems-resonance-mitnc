"""Deterministic driven-Duffing simulation and certificate measurements."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Any, Iterable

import numpy as np


@dataclass(frozen=True)
class DuffingParameters:
    damping: float
    linear_stiffness: float
    cubic_stiffness: float
    forcing_amplitude: float
    forcing_frequency: float

    def __post_init__(self) -> None:
        for name in (
            "damping",
            "linear_stiffness",
            "cubic_stiffness",
            "forcing_amplitude",
            "forcing_frequency",
        ):
            value = getattr(self, name)
            if not math.isfinite(value):
                raise ValueError(f"{name} must be finite")
        if self.damping < 0:
            raise ValueError("damping must be nonnegative")
        if self.forcing_amplitude <= 0:
            raise ValueError("forcing_amplitude must be positive")
        if self.forcing_frequency <= 0:
            raise ValueError("forcing_frequency must be positive")


@dataclass(frozen=True)
class SimulationSpec:
    dt: float
    total_cycles: float
    measurement_cycles: float
    recovery_cycles: float
    recovery_tolerance: float
    recovery_settle_cycles: float
    displacement_scale: float
    velocity_scale: float

    def __post_init__(self) -> None:
        for name in (
            "dt",
            "total_cycles",
            "measurement_cycles",
            "recovery_cycles",
            "recovery_tolerance",
            "recovery_settle_cycles",
            "displacement_scale",
            "velocity_scale",
        ):
            value = getattr(self, name)
            if not math.isfinite(value) or value <= 0:
                raise ValueError(f"{name} must be finite and positive")
        if self.measurement_cycles >= self.total_cycles:
            raise ValueError("measurement_cycles must be less than total_cycles")
        if self.recovery_settle_cycles >= self.recovery_cycles:
            raise ValueError(
                "recovery_settle_cycles must be less than recovery_cycles"
            )


@dataclass(frozen=True)
class ObservationSpec:
    """A declared observer frame over simulated Duffing trajectories."""

    frame_id: str
    kind: str
    sample_stride: int = 1
    delay_samples: int = 0
    delay_seconds: float = 0.0
    displacement_noise_std: float = 0.0
    velocity_noise_std: float = 0.0
    displacement_clip_abs: float | None = None
    velocity_clip_abs: float | None = None
    time_permutation: bool = False
    seed: int = 0

    _KINDS = {"full_state", "displacement_only"}

    def __post_init__(self) -> None:
        if not self.frame_id.strip():
            raise ValueError("frame_id must be non-empty")
        if self.kind not in self._KINDS:
            raise ValueError(f"kind must be one of {sorted(self._KINDS)}")
        if self.sample_stride < 1:
            raise ValueError("sample_stride must be at least 1")
        if self.delay_samples < 0:
            raise ValueError("delay_samples must be nonnegative")
        if not math.isfinite(self.delay_seconds) or self.delay_seconds < 0:
            raise ValueError("delay_seconds must be finite and nonnegative")
        if self.delay_samples and self.delay_seconds:
            raise ValueError(
                "declare delay_samples or delay_seconds, not both"
            )
        for name in ("displacement_noise_std", "velocity_noise_std"):
            value = getattr(self, name)
            if not math.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and nonnegative")
        for name in ("displacement_clip_abs", "velocity_clip_abs"):
            value = getattr(self, name)
            if value is not None and (
                not math.isfinite(value) or value <= 0
            ):
                raise ValueError(f"{name} must be finite and positive")

    @classmethod
    def full_state(cls) -> "ObservationSpec":
        return cls(frame_id="full-state-default", kind="full_state")


@dataclass(frozen=True)
class Trajectory:
    time: np.ndarray
    state: np.ndarray
    actual_dt: float

    def __post_init__(self) -> None:
        if self.time.ndim != 1:
            raise ValueError("time must be one-dimensional")
        if self.state.shape != (self.time.size, 2):
            raise ValueError("state must have shape (len(time), 2)")
        if self.time.size < 2:
            raise ValueError("trajectory must contain at least two samples")
        if not np.isfinite(self.time).all() or not np.isfinite(self.state).all():
            raise ValueError("trajectory contains non-finite values")


@dataclass(frozen=True)
class RecoveryResult:
    returned: bool
    normalized_recovery_cost: float


@dataclass(frozen=True)
class DuffingMeasurements:
    task_gain: float
    dissipation: float
    intervention_burden: float
    peak_displacement: float
    peak_velocity: float
    return_successes: int
    return_trials: int
    recovery_costs: tuple[float, ...]
    response_amplitude: float
    structural_observability: float
    actual_dt: float

    @property
    def return_probability(self) -> float:
        return self.return_successes / self.return_trials

    @property
    def recovery_cost(self) -> float:
        return float(np.mean(self.recovery_costs))

    def to_record(self) -> dict[str, Any]:
        return {
            "task_gain": self.task_gain,
            "dissipation": self.dissipation,
            "intervention_burden": self.intervention_burden,
            "peak_displacement": self.peak_displacement,
            "peak_velocity": self.peak_velocity,
            "return_successes": self.return_successes,
            "return_trials": self.return_trials,
            "return_probability": self.return_probability,
            "recovery_cost": self.recovery_cost,
            "recovery_costs": list(self.recovery_costs),
            "response_amplitude": self.response_amplitude,
            "structural_observability": self.structural_observability,
            "actual_dt": self.actual_dt,
        }


def simulate(
    parameters: DuffingParameters,
    *,
    cycles: float,
    dt: float,
    initial_state: tuple[float, float] = (0.0, 0.0),
    start_time: float = 0.0,
) -> Trajectory:
    """Integrate the driven Duffing equation using fixed-step RK4."""

    if cycles <= 0 or dt <= 0:
        raise ValueError("cycles and dt must be positive")
    period = 2.0 * math.pi / parameters.forcing_frequency
    duration = cycles * period
    steps = max(1, math.ceil(duration / dt))
    actual_dt = duration / steps
    time = start_time + np.arange(steps + 1, dtype=float) * actual_dt
    state = np.empty((steps + 1, 2), dtype=float)
    state[0] = initial_state

    for index in range(steps):
        t = time[index]
        y = state[index]
        k1 = _derivative(t, y, parameters)
        k2 = _derivative(t + 0.5 * actual_dt, y + 0.5 * actual_dt * k1, parameters)
        k3 = _derivative(t + 0.5 * actual_dt, y + 0.5 * actual_dt * k2, parameters)
        k4 = _derivative(t + actual_dt, y + actual_dt * k3, parameters)
        state[index + 1] = y + (actual_dt / 6.0) * (
            k1 + 2.0 * k2 + 2.0 * k3 + k4
        )

    return Trajectory(time=time, state=state, actual_dt=actual_dt)


def measure(
    parameters: DuffingParameters,
    spec: SimulationSpec,
    perturbations: Iterable[tuple[float, float]],
    observer: ObservationSpec | None = None,
) -> DuffingMeasurements:
    """Compute the domain-specific measurements used by the toy certificate."""

    perturbation_tuple = tuple(perturbations)
    if not perturbation_tuple:
        raise ValueError("at least one recovery perturbation is required")
    observer = observer or ObservationSpec.full_state()

    trajectory = simulate(
        parameters,
        cycles=spec.total_cycles,
        dt=spec.dt,
    )
    period = 2.0 * math.pi / parameters.forcing_frequency
    measurement_start = trajectory.time[-1] - spec.measurement_cycles * period
    mask = trajectory.time >= measurement_start
    measurement_observation, structural_observability = _observe_trajectory(
        time=trajectory.time[mask],
        state=trajectory.state[mask],
        observer=observer,
        displacement_scale=spec.displacement_scale,
        velocity_scale=spec.velocity_scale,
        seed=observer.seed,
    )
    measurement_time = measurement_observation.time
    measurement_state = measurement_observation.state
    displacement = measurement_state[:, 0]
    velocity = measurement_state[:, 1]
    forcing = parameters.forcing_amplitude * np.cos(
        parameters.forcing_frequency * measurement_time
    )

    response_amplitude = _fundamental_amplitude(
        measurement_time,
        displacement,
        parameters.forcing_frequency,
    )
    task_gain = response_amplitude / parameters.forcing_amplitude
    dissipation = float(np.mean(parameters.damping * velocity**2))
    intervention_burden = float(np.mean(forcing**2))
    peak_displacement = float(np.max(np.abs(displacement)))
    peak_velocity = float(np.max(np.abs(velocity)))

    base_state = (
        float(trajectory.state[-1, 0]),
        float(trajectory.state[-1, 1]),
    )
    start_time = float(trajectory.time[-1])
    reference = simulate(
        parameters,
        cycles=spec.recovery_cycles,
        dt=spec.dt,
        initial_state=base_state,
        start_time=start_time,
    )
    observed_reference, _ = _observe_trajectory(
        time=reference.time,
        state=reference.state,
        observer=observer,
        displacement_scale=spec.displacement_scale,
        velocity_scale=spec.velocity_scale,
        seed=observer.seed + 10_000,
    )
    recovery_results = []
    for trial_index, (displacement_delta, velocity_delta) in enumerate(
        perturbation_tuple
    ):
        perturbed = simulate(
            parameters,
            cycles=spec.recovery_cycles,
            dt=spec.dt,
            initial_state=(
                base_state[0] + displacement_delta,
                base_state[1] + velocity_delta,
            ),
            start_time=start_time,
        )
        observed_perturbed, _ = _observe_trajectory(
            time=perturbed.time,
            state=perturbed.state,
            observer=observer,
            displacement_scale=spec.displacement_scale,
            velocity_scale=spec.velocity_scale,
            seed=observer.seed + 20_000 + trial_index,
        )
        recovery_results.append(
            _assess_recovery(
                observed_reference,
                observed_perturbed,
                period=period,
                spec=spec,
            )
        )

    return DuffingMeasurements(
        task_gain=task_gain,
        dissipation=dissipation,
        intervention_burden=intervention_burden,
        peak_displacement=peak_displacement,
        peak_velocity=peak_velocity,
        return_successes=sum(result.returned for result in recovery_results),
        return_trials=len(recovery_results),
        recovery_costs=tuple(
            result.normalized_recovery_cost for result in recovery_results
        ),
        response_amplitude=response_amplitude,
        structural_observability=structural_observability,
        actual_dt=measurement_observation.actual_dt,
    )


def _derivative(
    time: float,
    state: np.ndarray,
    parameters: DuffingParameters,
) -> np.ndarray:
    displacement, velocity = state
    acceleration = (
        -parameters.damping * velocity
        - parameters.linear_stiffness * displacement
        - parameters.cubic_stiffness * displacement**3
        + parameters.forcing_amplitude
        * math.cos(parameters.forcing_frequency * time)
    )
    return np.array([velocity, acceleration], dtype=float)


def _fundamental_amplitude(
    time: np.ndarray,
    displacement: np.ndarray,
    frequency: float,
) -> float:
    duration = float(time[-1] - time[0])
    if duration <= 0:
        raise ValueError("measurement interval must have positive duration")
    centered = displacement - np.mean(displacement)
    cosine = np.cos(frequency * time)
    sine = np.sin(frequency * time)
    cosine_coefficient = 2.0 * float(np.trapezoid(centered * cosine, time)) / duration
    sine_coefficient = 2.0 * float(np.trapezoid(centered * sine, time)) / duration
    return math.hypot(cosine_coefficient, sine_coefficient)


def _observe_trajectory(
    *,
    time: np.ndarray,
    state: np.ndarray,
    observer: ObservationSpec,
    displacement_scale: float,
    velocity_scale: float,
    seed: int,
) -> tuple[Trajectory, float]:
    if time.ndim != 1 or state.shape != (time.size, 2):
        raise ValueError("observation source has invalid shape")
    source_dt = float(np.median(np.diff(time)))
    delay_steps = observer.delay_samples
    if observer.delay_seconds:
        delay_steps = int(round(observer.delay_seconds / source_dt))
    first_target = delay_steps
    target_indices = np.arange(
        first_target,
        time.size,
        observer.sample_stride,
        dtype=int,
    )
    if target_indices.size < 3:
        raise ValueError("observer frame produced fewer than three samples")
    source_indices = target_indices - delay_steps
    observed_time = time[target_indices].copy()
    target_state = state[target_indices]
    source_state = state[source_indices]
    generator = np.random.default_rng(seed)

    displacement = source_state[:, 0].copy()
    if observer.displacement_noise_std:
        displacement += generator.normal(
            loc=0.0,
            scale=observer.displacement_noise_std,
            size=displacement.size,
        )
    if observer.time_permutation:
        displacement = displacement[generator.permutation(displacement.size)]
    if observer.displacement_clip_abs is not None:
        displacement = np.clip(
            displacement,
            -observer.displacement_clip_abs,
            observer.displacement_clip_abs,
        )

    if observer.kind == "full_state":
        velocity = source_state[:, 1].copy()
        if observer.velocity_noise_std:
            velocity += generator.normal(
                loc=0.0,
                scale=observer.velocity_noise_std,
                size=velocity.size,
            )
        if observer.time_permutation:
            velocity = velocity[generator.permutation(velocity.size)]
    else:
        velocity = np.gradient(displacement, observed_time, edge_order=2)
    if observer.velocity_clip_abs is not None:
        velocity = np.clip(
            velocity,
            -observer.velocity_clip_abs,
            observer.velocity_clip_abs,
        )

    estimated_state = np.column_stack((displacement, velocity))
    actual_dt = float(np.median(np.diff(observed_time)))
    observed = Trajectory(
        time=observed_time,
        state=estimated_state,
        actual_dt=actual_dt,
    )
    normalized_error = np.sqrt(
        ((estimated_state[:, 0] - target_state[:, 0]) / displacement_scale) ** 2
        + ((estimated_state[:, 1] - target_state[:, 1]) / velocity_scale) ** 2
    )
    observability_score = max(0.0, 1.0 - float(np.sqrt(np.mean(normalized_error**2))))
    return observed, observability_score


def _assess_recovery(
    reference: Trajectory,
    perturbed: Trajectory,
    *,
    period: float,
    spec: SimulationSpec,
) -> RecoveryResult:
    if reference.state.shape != perturbed.state.shape:
        raise ValueError("reference and perturbed trajectories must be comparable")
    delta = perturbed.state - reference.state
    distance = np.sqrt(
        (delta[:, 0] / spec.displacement_scale) ** 2
        + (delta[:, 1] / spec.velocity_scale) ** 2
    )
    settle_samples = max(
        1,
        math.ceil(spec.recovery_settle_cycles * period / reference.actual_dt),
    )
    final_start = distance.size - settle_samples
    returned = bool(
        final_start >= 0
        and np.all(distance[final_start:] <= spec.recovery_tolerance)
    )

    if returned:
        recovery_index = final_start
        for index in range(0, final_start + 1):
            window = distance[index : index + settle_samples]
            if (
                window.size == settle_samples
                and np.all(window <= spec.recovery_tolerance)
            ):
                recovery_index = index
                break
        normalized_cost = recovery_index / max(1, distance.size - 1)
    else:
        normalized_cost = 1.0

    return RecoveryResult(
        returned=returned,
        normalized_recovery_cost=float(normalized_cost),
    )
