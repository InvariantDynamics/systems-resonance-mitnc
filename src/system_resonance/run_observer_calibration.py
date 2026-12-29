"""Held-out Duffing observer-frame and perceptual-shadow calibration."""

from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import sys
from typing import Any, Mapping, Sequence

import numpy as np

from . import __version__
from .contracts import (
    CertificateDecision,
    MetricEstimate,
    ResonanceThresholds,
    evaluate_certificate,
)
from .duffing import (
    DuffingMeasurements,
    DuffingParameters,
    ObservationSpec,
    SimulationSpec,
    measure,
)
from .run_duffing import _build_certificate, _local_probe_coverage


@dataclass(frozen=True)
class LoadedObserverProtocol:
    path: Path
    record: Mapping[str, Any]
    threshold_source_path: Path
    threshold_source_sha256: str
    thresholds: ResonanceThresholds


def load_observer_protocol(path: Path) -> LoadedObserverProtocol:
    record = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version",
        "protocol_id",
        "protocol_status",
        "evidence_stage_ceiling",
        "hypothesis",
        "threshold_source",
        "system",
        "task",
        "observer_frame",
        "resource_profile",
        "disturbance_family",
        "simulation",
        "sweep",
        "candidate_frames",
        "gates",
        "leakage_controls",
        "claims_not_supported",
    }
    missing = required - set(record)
    if missing:
        raise ValueError(f"observer protocol missing keys: {sorted(missing)}")
    if record["schema_version"] != "observer-calibration-protocol.v0.1":
        raise ValueError("unsupported observer-calibration schema")
    if record["protocol_status"] != "preregistered_heldout_evaluation":
        raise ValueError(
            "protocol_status must be preregistered_heldout_evaluation"
        )
    if record["evidence_stage_ceiling"] != "E2":
        raise ValueError("observer calibration v0.1 has an E2 evidence ceiling")

    threshold_source = record["threshold_source"]
    threshold_source_path = (
        path.resolve().parents[1] / str(threshold_source["path"])
    ).resolve()
    source_bytes = threshold_source_path.read_bytes()
    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    if source_sha256 != threshold_source["sha256"]:
        raise ValueError(
            "threshold source hash mismatch; held-out evaluation must not "
            "silently change the R0 thresholds"
        )
    source_record = json.loads(source_bytes)
    if source_record["protocol_id"] != threshold_source["protocol_id"]:
        raise ValueError("threshold source protocol_id mismatch")
    thresholds = ResonanceThresholds.from_record(source_record["thresholds"])

    calibration_frequencies = set(
        float(value)
        for value in source_record["sweep"]["forcing_frequencies"]
    )
    heldout_frequencies = [
        float(value) for value in record["sweep"]["forcing_frequencies"]
    ]
    if calibration_frequencies & set(heldout_frequencies):
        raise ValueError(
            "held-out forcing frequencies overlap the R0 calibration split"
        )
    if len(heldout_frequencies) < 3:
        raise ValueError("held-out sweep requires at least three frequencies")
    amplitudes = record["sweep"]["forcing_amplitudes"]
    if len(amplitudes) < 3:
        raise ValueError("held-out sweep requires at least three amplitudes")

    roles = [frame["role"] for frame in record["candidate_frames"]]
    if roles.count("candidate") != 1 or roles.count("negative_control") < 1:
        raise ValueError(
            "v0.1 requires one candidate frame and at least one negative control"
        )
    if not record["leakage_controls"].get("thresholds_frozen_from_r0"):
        raise ValueError("thresholds_frozen_from_r0 must be true")
    if not record["leakage_controls"].get("heldout_frequencies"):
        raise ValueError("heldout_frequencies leakage control must be true")

    return LoadedObserverProtocol(
        path=path,
        record=record,
        threshold_source_path=threshold_source_path,
        threshold_source_sha256=source_sha256,
        thresholds=thresholds,
    )


def run_observer_protocol(
    loaded: LoadedObserverProtocol,
) -> dict[str, Any]:
    protocol = loaded.record
    system = protocol["system"]
    simulation = protocol["simulation"]
    sweep = protocol["sweep"]
    amplitudes = [float(value) for value in sweep["forcing_amplitudes"]]
    frequencies = [float(value) for value in sweep["forcing_frequencies"]]
    perturbations = tuple(
        (float(item[0]), float(item[1]))
        for item in protocol["disturbance_family"]["state_perturbations"]
    )
    base_parameters = DuffingParameters(
        damping=float(system["damping"]),
        linear_stiffness=float(system["linear_stiffness"]),
        cubic_stiffness=float(system["cubic_stiffness"]),
        forcing_amplitude=amplitudes[0],
        forcing_frequency=frequencies[0],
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
    oracle_frame = ObservationSpec(
        frame_id=protocol["observer_frame"]["frame_id"],
        kind="full_state",
    )
    candidate_frames = tuple(
        _observation_spec(frame) for frame in protocol["candidate_frames"]
    )

    cells: list[dict[str, Any]] = []
    cell_index = 0
    for amplitude_index, amplitude in enumerate(amplitudes):
        for frequency_index, frequency in enumerate(frequencies):
            parameters = replace(
                base_parameters,
                forcing_amplitude=amplitude,
                forcing_frequency=frequency,
            )
            boundary_confidence = _local_probe_coverage(
                amplitude_index=amplitude_index,
                frequency_index=frequency_index,
                amplitude_count=len(amplitudes),
                frequency_count=len(frequencies),
            )
            oracle = _evaluate_frame(
                protocol=protocol,
                thresholds=loaded.thresholds,
                parameters=parameters,
                coarse_spec=coarse_spec,
                fine_spec=fine_spec,
                perturbations=perturbations,
                observer=oracle_frame,
                boundary_confidence=boundary_confidence,
            )
            frame_records = []
            for frame, frame_spec in zip(
                protocol["candidate_frames"],
                candidate_frames,
                strict=True,
            ):
                seeded_frame = replace(
                    frame_spec,
                    seed=frame_spec.seed + cell_index * 1_000,
                )
                evaluated = _evaluate_frame(
                    protocol=protocol,
                    thresholds=loaded.thresholds,
                    parameters=parameters,
                    coarse_spec=coarse_spec,
                    fine_spec=fine_spec,
                    perturbations=perturbations,
                    observer=seeded_frame,
                    boundary_confidence=boundary_confidence,
                )
                evaluated["role"] = frame["role"]
                frame_records.append(evaluated)
            cells.append(
                {
                    "cell_id": f"heldout-a{amplitude:.6g}-w{frequency:.6g}",
                    "parameters": {
                        "forcing_amplitude": amplitude,
                        "forcing_frequency": frequency,
                    },
                    "split": "heldout_parameter_grid",
                    "oracle": oracle,
                    "frames": frame_records,
                }
            )
            cell_index += 1

    frame_metrics = {}
    for frame in protocol["candidate_frames"]:
        frame_id = frame["frame_id"]
        metrics = _comparison_metrics(cells, frame_id)
        metrics["role"] = frame["role"]
        frame_metrics[frame_id] = metrics

    candidate_definition = next(
        frame
        for frame in protocol["candidate_frames"]
        if frame["role"] == "candidate"
    )
    candidate_id = candidate_definition["frame_id"]
    candidate_metrics = frame_metrics[candidate_id]
    candidate_gate = _candidate_gate(
        candidate_metrics,
        protocol["gates"]["candidate"],
    )
    controls = {}
    for frame in protocol["candidate_frames"]:
        if frame["role"] != "negative_control":
            continue
        control_id = frame["frame_id"]
        controls[control_id] = _control_gate(
            candidate_metrics=candidate_metrics,
            control_metrics=frame_metrics[control_id],
            gate=protocol["gates"]["negative_control"],
        )
    slice_pass = candidate_gate["passed"] and all(
        control["passed"] for control in controls.values()
    )

    return {
        "record_type": "duffing-observer-calibration-result.v0.1",
        "protocol_id": protocol["protocol_id"],
        "threshold_source": {
            "protocol_id": protocol["threshold_source"]["protocol_id"],
            "sha256": loaded.threshold_source_sha256,
        },
        "evidence_stage_ceiling": protocol["evidence_stage_ceiling"],
        "calibration_status": "slice_pass" if slice_pass else "slice_fail",
        "summary": {
            "heldout_cells": len(cells),
            "oracle_threshold_passes": sum(
                _is_pass(cell["oracle"]) for cell in cells
            ),
            "frame_metrics": frame_metrics,
            "candidate_gate": candidate_gate,
            "negative_control_gates": controls,
        },
        "claims_not_supported": list(protocol["claims_not_supported"]),
        "cells": cells,
    }


def _observation_spec(record: Mapping[str, Any]) -> ObservationSpec:
    return ObservationSpec(
        frame_id=str(record["frame_id"]),
        kind=str(record["kind"]),
        sample_stride=int(record["sample_stride"]),
        delay_samples=int(record["delay_samples"]),
        delay_seconds=float(record.get("delay_seconds", 0.0)),
        displacement_noise_std=float(record["displacement_noise_std"]),
        velocity_noise_std=float(record.get("velocity_noise_std", 0.0)),
        displacement_clip_abs=(
            float(record["displacement_clip_abs"])
            if record.get("displacement_clip_abs") is not None
            else None
        ),
        velocity_clip_abs=(
            float(record["velocity_clip_abs"])
            if record.get("velocity_clip_abs") is not None
            else None
        ),
        time_permutation=bool(record["time_permutation"]),
        seed=int(record["seed"]),
    )


def _evaluate_frame(
    *,
    protocol: Mapping[str, Any],
    thresholds: ResonanceThresholds,
    parameters: DuffingParameters,
    coarse_spec: SimulationSpec,
    fine_spec: SimulationSpec,
    perturbations: Sequence[tuple[float, float]],
    observer: ObservationSpec,
    boundary_confidence: float,
    structural_access_cap: float = 1.0,
    damping_interval: tuple[float, float] | None = None,
    counterfactual_without_observability: bool = False,
) -> dict[str, Any]:
    coarse = measure(
        parameters,
        coarse_spec,
        perturbations,
        observer=observer,
    )
    fine = measure(
        parameters,
        fine_spec,
        perturbations,
        observer=observer,
    )
    if not 0.0 <= structural_access_cap <= 1.0:
        raise ValueError("structural_access_cap must be between 0 and 1")
    margin = float(protocol["simulation"]["numerical_relative_margin"])
    fine_observability = min(
        fine.structural_observability,
        structural_access_cap,
    )
    coarse_observability = min(
        coarse.structural_observability,
        structural_access_cap,
    )
    score_padding = (
        max(
            abs(fine_observability),
            abs(coarse_observability),
            1e-12,
        )
        * margin
    )
    observer_record = {
        "frame_id": observer.frame_id,
        "score": fine_observability,
        "score_interval": [
            max(
                0.0,
                min(
                    fine_observability,
                    coarse_observability,
                )
                - score_padding,
            ),
            min(
                1.0,
                max(
                    fine_observability,
                    coarse_observability,
                )
                + score_padding,
            ),
        ],
        "score_method": (
            "full_state_target_reconstruction_score_v0.1"
            if observer.kind == "full_state"
            else "displacement_velocity_reconstruction_score_v0.1"
        ),
    }
    certificate = _build_certificate(
        protocol=protocol,
        parameters=parameters,
        coarse=coarse,
        fine=fine,
        observer=observer_record,
        boundary_confidence=boundary_confidence,
    )
    if damping_interval is not None:
        damping_lower, damping_upper = damping_interval
        true_damping = float(protocol["system"]["damping"])
        if not 0 <= damping_lower <= damping_upper:
            raise ValueError("invalid damping_interval")
        if true_damping <= 0:
            raise ValueError("damping uncertainty requires positive true damping")
        coarse_velocity_power = coarse.dissipation / true_damping
        fine_velocity_power = fine.dissipation / true_damping
        dissipation_lower = (
            min(coarse_velocity_power, fine_velocity_power)
            * damping_lower
            * (1.0 - margin)
        )
        dissipation_upper = (
            max(coarse_velocity_power, fine_velocity_power)
            * damping_upper
            * (1.0 + margin)
        )
        dissipation_value = (
            fine_velocity_power
            * 0.5
            * (damping_lower + damping_upper)
        )
        certificate = replace(
            certificate,
            dissipation=MetricEstimate(
                value=dissipation_value,
                lower=dissipation_lower,
                upper=dissipation_upper,
                unit="mean_damping_velocity_squared",
                method="bounded_damping_times_observed_velocity_power",
            ),
        )
    evaluation = evaluate_certificate(certificate, thresholds)
    result = {
        "frame_id": observer.frame_id,
        "observation_spec": {
            "kind": observer.kind,
            "sample_stride": observer.sample_stride,
            "delay_samples": observer.delay_samples,
            "delay_seconds": observer.delay_seconds,
            "displacement_noise_std": observer.displacement_noise_std,
            "velocity_noise_std": observer.velocity_noise_std,
            "displacement_clip_abs": observer.displacement_clip_abs,
            "velocity_clip_abs": observer.velocity_clip_abs,
            "time_permutation": observer.time_permutation,
            "seed": observer.seed,
            "structural_access_cap": structural_access_cap,
            "damping_interval": (
                list(damping_interval) if damping_interval is not None else None
            ),
        },
        "raw_measurements": {
            "coarse": coarse.to_record(),
            "fine": fine.to_record(),
        },
        "certificate": certificate.to_record(),
        "evaluation": evaluation.to_record(),
    }
    if counterfactual_without_observability:
        unprotected_certificate = replace(
            certificate,
            structural_observability=MetricEstimate(
                value=1.0,
                lower=1.0,
                upper=1.0,
                unit=certificate.structural_observability.unit,
                method="observability_gate_disabled_counterfactual",
            ),
        )
        result["unprotected_evaluation"] = evaluate_certificate(
            unprotected_certificate,
            thresholds,
        ).to_record()
        result["observability_alert"] = (
            certificate.structural_observability.lower
            < thresholds.structural_observability.value
        )
    return result


def _comparison_metrics(
    cells: Sequence[Mapping[str, Any]],
    frame_id: str,
) -> dict[str, Any]:
    true_positive = false_positive = false_negative = true_negative = 0
    observability_scores = []
    for cell in cells:
        oracle_pass = _is_pass(cell["oracle"])
        frame = next(
            item for item in cell["frames"] if item["frame_id"] == frame_id
        )
        frame_pass = _is_pass(frame)
        if oracle_pass and frame_pass:
            true_positive += 1
        elif not oracle_pass and frame_pass:
            false_positive += 1
        elif oracle_pass and not frame_pass:
            false_negative += 1
        else:
            true_negative += 1
        observability_scores.append(
            frame["certificate"]["structural_observability"]["value"]
        )
    total = len(cells)
    oracle_negative = false_positive + true_negative
    union = true_positive + false_positive + false_negative
    oracle_positive = true_positive + false_negative
    return {
        "true_positive": true_positive,
        "false_positive": false_positive,
        "false_negative": false_negative,
        "true_negative": true_negative,
        "decision_accuracy": (true_positive + true_negative) / total,
        "false_certificate_rate": (
            false_positive / oracle_negative if oracle_negative else 0.0
        ),
        "false_negative_rate": (
            false_negative / oracle_positive if oracle_positive else 0.0
        ),
        "pass_region_iou": true_positive / union if union else 1.0,
        "mean_structural_observability": float(
            np.mean(observability_scores)
        ),
    }


def _candidate_gate(
    metrics: Mapping[str, Any],
    gate: Mapping[str, Any],
) -> dict[str, Any]:
    checks = {
        "decision_accuracy": (
            metrics["decision_accuracy"]
            >= float(gate["minimum_decision_accuracy"])
        ),
        "false_certificate_rate": (
            metrics["false_certificate_rate"]
            <= float(gate["maximum_false_certificate_rate"])
        ),
        "pass_region_iou": (
            metrics["pass_region_iou"] >= float(gate["minimum_pass_region_iou"])
        ),
        "mean_structural_observability": (
            metrics["mean_structural_observability"]
            >= float(gate["minimum_mean_structural_observability"])
        ),
    }
    return {"passed": all(checks.values()), "checks": checks}


def _control_gate(
    *,
    candidate_metrics: Mapping[str, Any],
    control_metrics: Mapping[str, Any],
    gate: Mapping[str, Any],
) -> dict[str, Any]:
    accuracy_gap = (
        candidate_metrics["decision_accuracy"]
        - control_metrics["decision_accuracy"]
    )
    observability_gap = (
        candidate_metrics["mean_structural_observability"]
        - control_metrics["mean_structural_observability"]
    )
    checks = {
        "minimum_accuracy_gap": (
            accuracy_gap >= float(gate["minimum_accuracy_gap"])
        ),
        "minimum_observability_gap": (
            observability_gap >= float(gate["minimum_observability_gap"])
        ),
    }
    return {
        "passed": all(checks.values()),
        "accuracy_gap": accuracy_gap,
        "observability_gap": observability_gap,
        "checks": checks,
    }


def _is_pass(record: Mapping[str, Any]) -> bool:
    return (
        record["evaluation"]["decision"]
        == CertificateDecision.THRESHOLD_PASS.value
    )


def _write_outputs(
    *,
    loaded: LoadedObserverProtocol,
    result: Mapping[str, Any],
    output_dir: Path,
    overwrite: bool,
) -> None:
    if output_dir.exists():
        existing = tuple(output_dir.iterdir())
        if existing and not overwrite:
            raise FileExistsError(
                f"output directory is not empty: {output_dir}; "
                "use --overwrite to replace known outputs"
            )
    else:
        output_dir.mkdir(parents=True)
    combined = {
        "fingerprint": {
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "python": platform.python_version(),
            "python_executable": sys.executable,
            "numpy": np.__version__,
            "platform": platform.platform(),
            "harness_version": __version__,
            "protocol_sha256": hashlib.sha256(
                loaded.path.read_bytes()
            ).hexdigest(),
        },
        "protocol": dict(loaded.record),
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
    lines = [
        "# Duffing Held-Out Observer Calibration v0.1",
        "",
        f"- Protocol: `{result['protocol_id']}`",
        f"- Status: `{result['calibration_status']}`",
        f"- Evidence ceiling: `{result['evidence_stage_ceiling']}`",
        f"- Held-out cells: {summary['heldout_cells']}",
        f"- Oracle threshold-pass cells: {summary['oracle_threshold_passes']}",
        "",
        "## Frame comparison",
        "",
        "| Frame | Role | Accuracy | False-certificate rate | Pass-region IoU | Mean structural observability |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for frame_id, metrics in summary["frame_metrics"].items():
        lines.append(
            f"| `{frame_id}` | {metrics['role']} | "
            f"{metrics['decision_accuracy']:.3f} | "
            f"{metrics['false_certificate_rate']:.3f} | "
            f"{metrics['pass_region_iou']:.3f} | "
            f"{metrics['mean_structural_observability']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Claim boundary",
            "",
            "The result evaluates one synthetic displacement-only frame on an "
            "interleaved held-out parameter grid. It does not validate the "
            "v0.1 boundary-confidence proxy, cross-system transfer, or a "
            "production observer.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run held-out Duffing observer-frame calibration."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    loaded = load_observer_protocol(args.protocol)
    result = run_observer_protocol(loaded)
    _write_outputs(
        loaded=loaded,
        result=result,
        output_dir=args.output_dir,
        overwrite=args.overwrite,
    )
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    return 0 if result["calibration_status"] == "slice_pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())
