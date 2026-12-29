"""Run the preregistered Duffing worked-example protocol."""

from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
from typing import Any, Mapping, Sequence

import numpy as np

from . import __version__
from .contracts import (
    CERTIFICATE_COMPONENTS,
    CertificateDecision,
    EvidenceStage,
    MetricEstimate,
    ResonanceCertificate,
    ResonanceThresholds,
    evaluate_certificate,
)
from .duffing import (
    DuffingMeasurements,
    DuffingParameters,
    SimulationSpec,
    measure,
)


def load_protocol(path: Path) -> dict[str, Any]:
    record = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version",
        "protocol_id",
        "protocol_status",
        "evidence_stage_ceiling",
        "system",
        "task",
        "observer_frame",
        "resource_profile",
        "disturbance_family",
        "simulation",
        "sweep",
        "thresholds",
        "controls",
        "claims_not_supported",
    }
    missing = required - set(record)
    if missing:
        raise ValueError(f"protocol missing required keys: {sorted(missing)}")
    if record["schema_version"] != "experimental-protocol.v0.1":
        raise ValueError("unsupported schema_version")
    if record["protocol_status"] != "preregistered_calibration":
        raise ValueError("protocol_status must be preregistered_calibration")
    if record["evidence_stage_ceiling"] != EvidenceStage.E2.value:
        raise ValueError("the v0.1 Duffing runner has an E2 evidence ceiling")
    if record["system"].get("family") != "driven_duffing_oscillator":
        raise ValueError("system.family must be driven_duffing_oscillator")
    if record["observer_frame"].get("kind") != "full_state_synthetic":
        raise ValueError("v0.1 supports only the full_state_synthetic frame")

    threshold_keys = set(record["thresholds"])
    if threshold_keys != set(CERTIFICATE_COMPONENTS):
        raise ValueError(
            "protocol thresholds must contain the exact eight-component "
            f"certificate; got {sorted(threshold_keys)}"
        )
    ResonanceThresholds.from_record(record["thresholds"])

    controls = record["controls"]
    required_controls = tuple(controls.get("required", ()))
    if required_controls != ("gain_only",):
        raise ValueError("v0.1 requires exactly the gain_only negative control")
    if controls.get("minimum_false_positives", 0) < 1:
        raise ValueError("gain_only control must require a false positive")

    simulation = record["simulation"]
    if simulation.get("convergence_refinement", 0) <= 1:
        raise ValueError("convergence_refinement must be greater than 1")
    sweep = record["sweep"]
    for key in ("forcing_amplitudes", "forcing_frequencies"):
        values = sweep.get(key)
        if not isinstance(values, list) or len(values) < 3:
            raise ValueError(f"{key} must contain at least three values")
        if len(set(values)) != len(values):
            raise ValueError(f"{key} must not contain duplicates")
    return record


def run_protocol(protocol: Mapping[str, Any]) -> dict[str, Any]:
    thresholds = ResonanceThresholds.from_record(protocol["thresholds"])
    system = protocol["system"]
    simulation = protocol["simulation"]
    sweep = protocol["sweep"]
    observer = protocol["observer_frame"]

    base_parameters = DuffingParameters(
        damping=float(system["damping"]),
        linear_stiffness=float(system["linear_stiffness"]),
        cubic_stiffness=float(system["cubic_stiffness"]),
        forcing_amplitude=float(sweep["forcing_amplitudes"][0]),
        forcing_frequency=float(sweep["forcing_frequencies"][0]),
    )
    coarse_spec = SimulationSpec(
        dt=float(simulation["dt"]),
        total_cycles=float(simulation["total_cycles"]),
        measurement_cycles=float(simulation["measurement_cycles"]),
        recovery_cycles=float(simulation["recovery_cycles"]),
        recovery_tolerance=float(simulation["recovery_tolerance"]),
        recovery_settle_cycles=float(simulation["recovery_settle_cycles"]),
        displacement_scale=float(simulation["displacement_scale"]),
        velocity_scale=float(simulation["velocity_scale"]),
    )
    fine_spec = replace(
        coarse_spec,
        dt=coarse_spec.dt / float(simulation["convergence_refinement"]),
    )
    perturbations = tuple(
        (float(item[0]), float(item[1]))
        for item in protocol["disturbance_family"]["state_perturbations"]
    )

    amplitudes = [float(value) for value in sweep["forcing_amplitudes"]]
    frequencies = [float(value) for value in sweep["forcing_frequencies"]]
    results: list[dict[str, Any]] = []
    for amplitude_index, amplitude in enumerate(amplitudes):
        for frequency_index, frequency in enumerate(frequencies):
            parameters = replace(
                base_parameters,
                forcing_amplitude=amplitude,
                forcing_frequency=frequency,
            )
            coarse = measure(parameters, coarse_spec, perturbations)
            fine = measure(parameters, fine_spec, perturbations)
            boundary_confidence = _local_probe_coverage(
                amplitude_index=amplitude_index,
                frequency_index=frequency_index,
                amplitude_count=len(amplitudes),
                frequency_count=len(frequencies),
            )
            certificate = _build_certificate(
                protocol=protocol,
                parameters=parameters,
                coarse=coarse,
                fine=fine,
                observer=observer,
                boundary_confidence=boundary_confidence,
            )
            evaluation = evaluate_certificate(certificate, thresholds)
            gain_only = _gain_only_decision(certificate, thresholds)
            results.append(
                {
                    "region_id": (
                        f"duffing-a{amplitude:.6g}-w{frequency:.6g}"
                    ),
                    "parameters": {
                        "forcing_amplitude": amplitude,
                        "forcing_frequency": frequency,
                    },
                    "raw_measurements": {
                        "coarse": coarse.to_record(),
                        "fine": fine.to_record(),
                    },
                    "certificate": certificate.to_record(),
                    "evaluation": evaluation.to_record(),
                    "controls": {
                        "gain_only": gain_only,
                        "gain_only_false_positive": (
                            gain_only == "pass"
                            and evaluation.decision
                            is not CertificateDecision.THRESHOLD_PASS
                        ),
                    },
                }
            )

    decision_counts = {
        decision.value: sum(
            item["evaluation"]["decision"] == decision.value
            for item in results
        )
        for decision in CertificateDecision
    }
    gain_only_false_positives = sum(
        item["controls"]["gain_only_false_positive"] for item in results
    )
    control_passed = (
        gain_only_false_positives
        >= int(protocol["controls"]["minimum_false_positives"])
    )
    calibration_status = (
        "slice_pass"
        if decision_counts[CertificateDecision.THRESHOLD_PASS.value] >= 1
        and control_passed
        else "slice_fail"
    )

    return {
        "record_type": "duffing-worked-example-result.v0.1",
        "protocol_id": protocol["protocol_id"],
        "evidence_stage_ceiling": protocol["evidence_stage_ceiling"],
        "calibration_status": calibration_status,
        "summary": {
            "parameter_cells": len(results),
            "decision_counts": decision_counts,
            "gain_only_false_positives": gain_only_false_positives,
            "gain_only_control_passed": control_passed,
        },
        "claims_not_supported": list(protocol["claims_not_supported"]),
        "results": results,
    }


def _build_certificate(
    *,
    protocol: Mapping[str, Any],
    parameters: DuffingParameters,
    coarse: DuffingMeasurements,
    fine: DuffingMeasurements,
    observer: Mapping[str, Any],
    boundary_confidence: float,
) -> ResonanceCertificate:
    margin = float(protocol["simulation"]["numerical_relative_margin"])
    return_lower, return_upper = _wilson_interval(
        fine.return_successes,
        fine.return_trials,
        z=float(protocol["simulation"]["return_interval_z"]),
    )
    return_lower = min(return_lower, coarse.return_probability)
    return_upper = max(return_upper, coarse.return_probability)
    recovery_lower, recovery_upper = _mean_interval(
        fine.recovery_costs,
        z=float(protocol["simulation"]["recovery_interval_z"]),
    )
    recovery_lower = min(recovery_lower, coarse.recovery_cost)
    recovery_upper = max(recovery_upper, coarse.recovery_cost)

    observability_interval = observer["score_interval"]
    context = {
        "protocol_id": protocol["protocol_id"],
        "system_id": protocol["system"]["system_id"],
        "task_id": protocol["task"]["task_id"],
        "observer_frame_id": observer["frame_id"],
        "resource_profile_id": protocol["resource_profile"][
            "resource_profile_id"
        ],
        "disturbance_family_id": protocol["disturbance_family"][
            "disturbance_family_id"
        ],
        "forcing_amplitude": parameters.forcing_amplitude,
        "forcing_frequency": parameters.forcing_frequency,
    }
    validity_scope = (
        "Synthetic driven Duffing oscillator under the exact v0.1 protocol, "
        "full-state observer frame, declared parameter grid, numerical "
        "convergence pair, and finite perturbation family."
    )
    return ResonanceCertificate(
        task_gain=_numerical_estimate(
            fine.task_gain,
            coarse.task_gain,
            unit="response_amplitude_per_forcing_amplitude",
            method="rk4_coarse_fine_envelope",
            relative_margin=margin,
        ),
        dissipation=_numerical_estimate(
            fine.dissipation,
            coarse.dissipation,
            unit="mean_damping_velocity_squared",
            method="rk4_coarse_fine_envelope",
            relative_margin=margin,
        ),
        intervention_burden=_numerical_estimate(
            fine.intervention_burden,
            coarse.intervention_burden,
            unit="mean_forcing_squared",
            method="rk4_coarse_fine_envelope",
            relative_margin=margin,
        ),
        component_stress={
            "peak_displacement": _numerical_estimate(
                fine.peak_displacement,
                coarse.peak_displacement,
                unit="displacement",
                method="rk4_coarse_fine_envelope",
                relative_margin=margin,
            ),
            "peak_velocity": _numerical_estimate(
                fine.peak_velocity,
                coarse.peak_velocity,
                unit="velocity",
                method="rk4_coarse_fine_envelope",
                relative_margin=margin,
            ),
        },
        return_probability=MetricEstimate(
            value=fine.return_probability,
            lower=max(0.0, return_lower),
            upper=min(1.0, return_upper),
            unit="probability",
            method="finite_perturbation_wilson_interval_with_coarse_check",
        ),
        recovery_cost=MetricEstimate(
            value=fine.recovery_cost,
            lower=max(0.0, recovery_lower),
            upper=min(1.0, recovery_upper),
            unit="fraction_of_recovery_horizon",
            method="mean_perturbation_recovery_time_interval_with_coarse_check",
        ),
        structural_observability=MetricEstimate(
            value=float(observer["score"]),
            lower=float(observability_interval[0]),
            upper=float(observability_interval[1]),
            unit="declared_target_coverage",
            method=str(observer["score_method"]),
        ),
        boundary_confidence=MetricEstimate(
            value=boundary_confidence,
            lower=boundary_confidence,
            upper=boundary_confidence,
            unit="local_cardinal_probe_coverage",
            method="evaluated_cardinal_neighbors_over_four_v0.1",
        ),
        evidence_stage=EvidenceStage(protocol["evidence_stage_ceiling"]),
        validity_scope=validity_scope,
        context=context,
    )


def _numerical_estimate(
    fine: float,
    coarse: float,
    *,
    unit: str,
    method: str,
    relative_margin: float,
) -> MetricEstimate:
    padding = max(abs(fine), abs(coarse), 1e-12) * relative_margin
    return MetricEstimate(
        value=float(fine),
        lower=float(min(fine, coarse) - padding),
        upper=float(max(fine, coarse) + padding),
        unit=unit,
        method=method,
    )


def _gain_only_decision(
    certificate: ResonanceCertificate,
    thresholds: ResonanceThresholds,
) -> str:
    threshold = thresholds.task_gain
    if threshold.direction.value != "minimum":
        raise ValueError("gain-only control requires a minimum task-gain threshold")
    if certificate.task_gain.lower >= threshold.value:
        return "pass"
    if certificate.task_gain.upper < threshold.value:
        return "fail"
    return "abstain"


def _local_probe_coverage(
    *,
    amplitude_index: int,
    frequency_index: int,
    amplitude_count: int,
    frequency_count: int,
) -> float:
    neighbors = 0
    if amplitude_index > 0:
        neighbors += 1
    if amplitude_index + 1 < amplitude_count:
        neighbors += 1
    if frequency_index > 0:
        neighbors += 1
    if frequency_index + 1 < frequency_count:
        neighbors += 1
    return neighbors / 4.0


def _wilson_interval(successes: int, trials: int, *, z: float) -> tuple[float, float]:
    if trials <= 0 or successes < 0 or successes > trials:
        raise ValueError("invalid binomial counts")
    proportion = successes / trials
    denominator = 1.0 + z * z / trials
    center = (proportion + z * z / (2.0 * trials)) / denominator
    radius = (
        z
        * math.sqrt(
            proportion * (1.0 - proportion) / trials
            + z * z / (4.0 * trials * trials)
        )
        / denominator
    )
    return center - radius, center + radius


def _mean_interval(values: Sequence[float], *, z: float) -> tuple[float, float]:
    if not values:
        raise ValueError("values must be non-empty")
    array = np.asarray(values, dtype=float)
    mean = float(np.mean(array))
    if array.size == 1:
        return mean, mean
    standard_error = float(np.std(array, ddof=1) / math.sqrt(array.size))
    return mean - z * standard_error, mean + z * standard_error


def _fingerprint(protocol_path: Path) -> dict[str, Any]:
    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(),
        "python_executable": sys.executable,
        "numpy": np.__version__,
        "platform": platform.platform(),
        "harness_version": __version__,
        "git_commit": _safe_command(["git", "rev-parse", "HEAD"]),
        "git_status": _safe_command(["git", "status", "--short"]),
        "protocol_sha256": hashlib.sha256(protocol_path.read_bytes()).hexdigest(),
    }


def _safe_command(command: list[str]) -> str | None:
    try:
        value = subprocess.check_output(
            command,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    return value or None


def _write_outputs(
    *,
    output_dir: Path,
    protocol_path: Path,
    protocol: Mapping[str, Any],
    result: Mapping[str, Any],
    overwrite: bool,
) -> None:
    if output_dir.exists():
        existing = tuple(output_dir.iterdir())
        if existing and not overwrite:
            raise FileExistsError(
                f"output directory is not empty: {output_dir}; "
                "use --overwrite to replace known output files"
            )
    else:
        output_dir.mkdir(parents=True)

    combined = {
        "fingerprint": _fingerprint(protocol_path),
        "protocol": dict(protocol),
        **dict(result),
    }
    (output_dir / "result.json").write_text(
        json.dumps(combined, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "summary.md").write_text(
        _summary_markdown(combined),
        encoding="utf-8",
    )


def _summary_markdown(result: Mapping[str, Any]) -> str:
    summary = result["summary"]
    counts = summary["decision_counts"]
    passing = [
        item
        for item in result["results"]
        if item["evaluation"]["decision"]
        == CertificateDecision.THRESHOLD_PASS.value
    ]
    false_positives = [
        item
        for item in result["results"]
        if item["controls"]["gain_only_false_positive"]
    ]
    lines = [
        "# Duffing Worked Example v0.1",
        "",
        f"- Protocol: `{result['protocol_id']}`",
        f"- Calibration status: `{result['calibration_status']}`",
        f"- Evidence ceiling: `{result['evidence_stage_ceiling']}`",
        f"- Parameter cells: {summary['parameter_cells']}",
        (
            "- Full-vector decisions: "
            f"{counts['threshold_pass']} pass, "
            f"{counts['threshold_fail']} fail, "
            f"{counts['abstain']} abstain"
        ),
        (
            "- Gain-only false positives: "
            f"{summary['gain_only_false_positives']}"
        ),
        "",
        "## Threshold-pass cells",
        "",
    ]
    if passing:
        lines.extend(
            f"- `{item['region_id']}` - "
            f"{item['evaluation']['claim_label']}"
            for item in passing
        )
    else:
        lines.append("- None.")
    lines.extend(["", "## Gain-only false positives", ""])
    if false_positives:
        for item in false_positives:
            failed = ", ".join(item["evaluation"]["failed_components"])
            uncertain = ", ".join(item["evaluation"]["uncertain_components"])
            details = failed or uncertain or "non-gain certificate terms"
            lines.append(f"- `{item['region_id']}` - rejected/abstained on {details}")
    else:
        lines.append("- None; the predeclared control did not separate.")
    lines.extend(
        [
            "",
            "## Claim boundary",
            "",
            "This is an E2-ceiling synthetic calibration candidate under one "
            "declared protocol. It does not validate generalized System "
            "Resonance, another domain, or a product capability.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the System Resonance Duffing worked example."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="replace result.json and summary.md in a non-empty output directory",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    protocol = load_protocol(args.protocol)
    result = run_protocol(protocol)
    _write_outputs(
        output_dir=args.output_dir,
        protocol_path=args.protocol,
        protocol=protocol,
        result=result,
        overwrite=args.overwrite,
    )
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    return 0 if result["calibration_status"] == "slice_pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
