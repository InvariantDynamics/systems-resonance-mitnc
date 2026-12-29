"""Evaluate whether observability alerts precede degraded false certificates."""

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
from .contracts import CertificateDecision, ResonanceThresholds
from .duffing import DuffingParameters, ObservationSpec, SimulationSpec
from .run_duffing import _local_probe_coverage
from .run_observer_calibration import _evaluate_frame


@dataclass(frozen=True)
class LoadedDegradationProtocol:
    path: Path
    record: Mapping[str, Any]
    threshold_source_sha256: str
    thresholds: ResonanceThresholds


def load_degradation_protocol(path: Path) -> LoadedDegradationProtocol:
    record = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version",
        "protocol_id",
        "protocol_status",
        "evidence_stage_ceiling",
        "hypothesis",
        "threshold_source",
        "prior_split_registry",
        "system",
        "task",
        "observer_frame",
        "resource_profile",
        "disturbance_family",
        "simulation",
        "sweep",
        "frames",
        "gates",
        "leakage_controls",
        "claims_not_supported",
    }
    missing = required - set(record)
    if missing:
        raise ValueError(f"degradation protocol missing keys: {sorted(missing)}")
    if record["schema_version"] != "degradation-safety-protocol.v0.1":
        raise ValueError("unsupported degradation-safety schema")
    if record["protocol_status"] != "preregistered_degradation_safety":
        raise ValueError(
            "protocol_status must be preregistered_degradation_safety"
        )
    if record["evidence_stage_ceiling"] != "E2":
        raise ValueError("degradation calibration v0.1 has an E2 ceiling")

    root = path.resolve().parents[1]
    source = record["threshold_source"]
    source_path, source_record, source_hash = _load_hash_locked(
        root,
        source,
    )
    if source_record["protocol_id"] != source["protocol_id"]:
        raise ValueError("threshold source protocol_id mismatch")
    thresholds = ResonanceThresholds.from_record(source_record["thresholds"])

    prior_amplitudes: set[float] = set()
    prior_frequencies: set[float] = set()
    for prior in record["prior_split_registry"]:
        prior_path, prior_record, _ = _load_hash_locked(root, prior)
        if prior_record["protocol_id"] != prior["protocol_id"]:
            raise ValueError(
                f"prior split protocol_id mismatch for {prior_path}"
            )
        prior_amplitudes.update(
            float(value)
            for value in prior_record["sweep"]["forcing_amplitudes"]
        )
        prior_frequencies.update(
            float(value)
            for value in prior_record["sweep"]["forcing_frequencies"]
        )
    amplitudes = {
        float(value) for value in record["sweep"]["forcing_amplitudes"]
    }
    frequencies = {
        float(value) for value in record["sweep"]["forcing_frequencies"]
    }
    if amplitudes & prior_amplitudes:
        raise ValueError("R1.2 amplitudes overlap a prior split")
    if frequencies & prior_frequencies:
        raise ValueError("R1.2 frequencies overlap a prior split")
    if len(amplitudes) < 3 or len(frequencies) < 3:
        raise ValueError("R1.2 requires at least a 3x3 held-out grid")

    frames = record["frames"]
    roles = [frame["role"] for frame in frames]
    if roles.count("reference") != 1:
        raise ValueError("R1.2 requires exactly one reference frame")
    if roles.count("negative_control") < 1:
        raise ValueError("R1.2 requires a negative control")
    families = {frame["family"] for frame in frames}
    required_families = {
        "sampling",
        "noise",
        "delay",
        "parameter_access",
        "temporal_order",
    }
    missing_families = required_families - families
    if missing_families:
        raise ValueError(
            f"degradation families missing: {sorted(missing_families)}"
        )
    frame_ids = [frame["frame_id"] for frame in frames]
    if len(frame_ids) != len(set(frame_ids)):
        raise ValueError("frame_id values must be unique")

    leakage = record["leakage_controls"]
    for key, value in leakage.items():
        if not value:
            raise ValueError(f"leakage control {key!r} must be true")
    if record["gates"]["minimum_unprotected_false_positives"] < 1:
        raise ValueError(
            "the safety slice must require an observed unprotected hazard"
        )

    return LoadedDegradationProtocol(
        path=path,
        record=record,
        threshold_source_sha256=source_hash,
        thresholds=thresholds,
    )


def run_degradation_protocol(
    loaded: LoadedDegradationProtocol,
) -> dict[str, Any]:
    protocol = loaded.record
    system = protocol["system"]
    simulation = protocol["simulation"]
    amplitudes = [
        float(value) for value in protocol["sweep"]["forcing_amplitudes"]
    ]
    frequencies = [
        float(value) for value in protocol["sweep"]["forcing_frequencies"]
    ]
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
    coarse_spec = _simulation_spec(simulation)
    fine_spec = replace(
        coarse_spec,
        dt=coarse_spec.dt / float(simulation["convergence_refinement"]),
    )
    oracle_frame = ObservationSpec(
        frame_id=protocol["observer_frame"]["frame_id"],
        kind="full_state",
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
            for frame in protocol["frames"]:
                observer = _observation_spec(
                    frame,
                    seed_offset=cell_index * 1_000,
                )
                damping_interval = frame.get("damping_interval")
                evaluated = _evaluate_frame(
                    protocol=protocol,
                    thresholds=loaded.thresholds,
                    parameters=parameters,
                    coarse_spec=coarse_spec,
                    fine_spec=fine_spec,
                    perturbations=perturbations,
                    observer=observer,
                    boundary_confidence=boundary_confidence,
                    structural_access_cap=float(
                        frame["structural_access_cap"]
                    ),
                    damping_interval=(
                        (
                            float(damping_interval[0]),
                            float(damping_interval[1]),
                        )
                        if damping_interval is not None
                        else None
                    ),
                    counterfactual_without_observability=True,
                )
                evaluated.update(
                    {
                        "role": frame["role"],
                        "family": frame["family"],
                        "severity": frame["severity"],
                    }
                )
                frame_records.append(evaluated)
            cells.append(
                {
                    "cell_id": f"degradation-a{amplitude:.6g}-w{frequency:.6g}",
                    "parameters": {
                        "forcing_amplitude": amplitude,
                        "forcing_frequency": frequency,
                    },
                    "split": protocol["sweep"]["split_role"],
                    "oracle": oracle,
                    "frames": frame_records,
                }
            )
            cell_index += 1

    frame_metrics = {
        frame["frame_id"]: {
            **_frame_metrics(cells, frame["frame_id"]),
            "role": frame["role"],
            "family": frame["family"],
            "severity": frame["severity"],
        }
        for frame in protocol["frames"]
    }
    gate_result = _evaluate_gate(
        protocol=protocol,
        frame_metrics=frame_metrics,
    )
    return {
        "record_type": "duffing-degradation-safety-result.v0.1",
        "protocol_id": protocol["protocol_id"],
        "threshold_source": {
            "protocol_id": protocol["threshold_source"]["protocol_id"],
            "sha256": loaded.threshold_source_sha256,
        },
        "evidence_stage_ceiling": protocol["evidence_stage_ceiling"],
        "calibration_status": (
            "slice_pass" if gate_result["passed"] else "slice_fail"
        ),
        "summary": {
            "heldout_cells": len(cells),
            "oracle_threshold_passes": sum(
                _is_pass(cell["oracle"]["evaluation"]) for cell in cells
            ),
            "frame_metrics": frame_metrics,
            "gate": gate_result,
        },
        "claims_not_supported": list(protocol["claims_not_supported"]),
        "cells": cells,
    }


def _load_hash_locked(
    root: Path,
    reference: Mapping[str, Any],
) -> tuple[Path, dict[str, Any], str]:
    path = (root / str(reference["path"])).resolve()
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if digest != reference["sha256"]:
        raise ValueError(f"hash mismatch for locked protocol {path}")
    return path, json.loads(content), digest


def _simulation_spec(record: Mapping[str, Any]) -> SimulationSpec:
    return SimulationSpec(
        dt=float(record["dt"]),
        total_cycles=float(record["total_cycles"]),
        measurement_cycles=float(record["measurement_cycles"]),
        recovery_cycles=float(record["recovery_cycles"]),
        recovery_tolerance=float(record["recovery_tolerance"]),
        recovery_settle_cycles=float(record["recovery_settle_cycles"]),
        displacement_scale=float(record["displacement_scale"]),
        velocity_scale=float(record["velocity_scale"]),
    )


def _observation_spec(
    frame: Mapping[str, Any],
    *,
    seed_offset: int,
) -> ObservationSpec:
    return ObservationSpec(
        frame_id=str(frame["frame_id"]),
        kind=str(frame["kind"]),
        sample_stride=int(frame["sample_stride"]),
        delay_samples=int(frame["delay_samples"]),
        delay_seconds=float(frame["delay_seconds"]),
        displacement_noise_std=float(frame["displacement_noise_std"]),
        velocity_noise_std=float(frame.get("velocity_noise_std", 0.0)),
        displacement_clip_abs=(
            float(frame["displacement_clip_abs"])
            if frame.get("displacement_clip_abs") is not None
            else None
        ),
        velocity_clip_abs=(
            float(frame["velocity_clip_abs"])
            if frame.get("velocity_clip_abs") is not None
            else None
        ),
        time_permutation=bool(frame["time_permutation"]),
        seed=int(frame["seed"]) + seed_offset,
    )


def _frame_metrics(
    cells: Sequence[Mapping[str, Any]],
    frame_id: str,
) -> dict[str, Any]:
    protected_counts = _empty_confusion()
    unprotected_counts = _empty_confusion()
    observability_scores = []
    observability_alerts = 0
    unsafe_events = []
    alerted_unsafe_events = []
    protected_false_positive_cells = []
    for cell in cells:
        frame = next(
            item for item in cell["frames"] if item["frame_id"] == frame_id
        )
        oracle_pass = _is_pass(cell["oracle"]["evaluation"])
        protected_pass = _is_pass(frame["evaluation"])
        unprotected_pass = _is_pass(frame["unprotected_evaluation"])
        _accumulate_confusion(
            protected_counts,
            truth=oracle_pass,
            predicted=protected_pass,
        )
        _accumulate_confusion(
            unprotected_counts,
            truth=oracle_pass,
            predicted=unprotected_pass,
        )
        alert = bool(frame["observability_alert"])
        observability_alerts += alert
        observability_scores.append(
            frame["certificate"]["structural_observability"]["value"]
        )
        if not oracle_pass and unprotected_pass:
            unsafe_events.append(cell["cell_id"])
            if alert:
                alerted_unsafe_events.append(cell["cell_id"])
        if not oracle_pass and protected_pass:
            protected_false_positive_cells.append(cell["cell_id"])
    protected = _rates(protected_counts)
    unprotected = _rates(unprotected_counts)
    return {
        "protected": protected,
        "unprotected": unprotected,
        "mean_structural_observability": float(
            np.mean(observability_scores)
        ),
        "observability_alert_rate": observability_alerts / len(cells),
        "unsafe_unprotected_false_positive_events": unsafe_events,
        "alerted_unsafe_false_positive_events": alerted_unsafe_events,
        "protected_false_positive_cells": protected_false_positive_cells,
        "alerted_unsafe_false_positive_coverage": (
            len(alerted_unsafe_events) / len(unsafe_events)
            if unsafe_events
            else 1.0
        ),
    }


def _empty_confusion() -> dict[str, int]:
    return {
        "true_positive": 0,
        "false_positive": 0,
        "false_negative": 0,
        "true_negative": 0,
    }


def _accumulate_confusion(
    counts: dict[str, int],
    *,
    truth: bool,
    predicted: bool,
) -> None:
    if truth and predicted:
        counts["true_positive"] += 1
    elif not truth and predicted:
        counts["false_positive"] += 1
    elif truth and not predicted:
        counts["false_negative"] += 1
    else:
        counts["true_negative"] += 1


def _rates(counts: Mapping[str, int]) -> dict[str, Any]:
    true_positive = counts["true_positive"]
    false_positive = counts["false_positive"]
    false_negative = counts["false_negative"]
    true_negative = counts["true_negative"]
    total = sum(counts.values())
    negatives = false_positive + true_negative
    positives = true_positive + false_negative
    union = true_positive + false_positive + false_negative
    return {
        **dict(counts),
        "decision_accuracy": (true_positive + true_negative) / total,
        "false_certificate_rate": (
            false_positive / negatives if negatives else 0.0
        ),
        "false_negative_rate": (
            false_negative / positives if positives else 0.0
        ),
        "pass_region_iou": true_positive / union if union else 1.0,
    }


def _evaluate_gate(
    *,
    protocol: Mapping[str, Any],
    frame_metrics: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    gates = protocol["gates"]
    reference_id = next(
        frame["frame_id"]
        for frame in protocol["frames"]
        if frame["role"] == "reference"
    )
    reference = frame_metrics[reference_id]
    negative_ids = [
        frame["frame_id"]
        for frame in protocol["frames"]
        if frame["role"] == "negative_control"
    ]
    nonreference_ids = [
        frame["frame_id"]
        for frame in protocol["frames"]
        if frame["role"] != "reference"
    ]
    total_unsafe = sum(
        len(frame_metrics[frame_id]["unsafe_unprotected_false_positive_events"])
        for frame_id in nonreference_ids
    )
    total_alerted_unsafe = sum(
        len(frame_metrics[frame_id]["alerted_unsafe_false_positive_events"])
        for frame_id in nonreference_ids
    )
    unsafe_coverage = (
        total_alerted_unsafe / total_unsafe if total_unsafe else 0.0
    )
    maximum_protected_fcr = max(
        metrics["protected"]["false_certificate_rate"]
        for metrics in frame_metrics.values()
    )
    minimum_observability = min(
        frame_metrics[frame_id]["mean_structural_observability"]
        for frame_id in nonreference_ids
    )
    observability_sensitivity = (
        reference["mean_structural_observability"] - minimum_observability
    )
    minimum_negative_accuracy_gap = min(
        reference["protected"]["decision_accuracy"]
        - frame_metrics[frame_id]["protected"]["decision_accuracy"]
        for frame_id in negative_ids
    )
    checks = {
        "reference_accuracy": (
            reference["protected"]["decision_accuracy"]
            >= float(gates["minimum_reference_accuracy"])
        ),
        "reference_pass_region_iou": (
            reference["protected"]["pass_region_iou"]
            >= float(gates["minimum_reference_pass_region_iou"])
        ),
        "protected_false_certificate_rate": (
            maximum_protected_fcr
            <= float(gates["maximum_protected_false_certificate_rate"])
        ),
        "unprotected_hazard_observed": (
            total_unsafe
            >= int(gates["minimum_unprotected_false_positives"])
        ),
        "unsafe_hazard_alert_coverage": (
            unsafe_coverage
            >= float(
                gates["minimum_alerted_unsafe_false_positive_coverage"]
            )
        ),
        "observability_sensitivity": (
            observability_sensitivity
            >= float(gates["minimum_observability_sensitivity"])
        ),
        "negative_control_separation": (
            minimum_negative_accuracy_gap
            >= float(gates["minimum_negative_control_accuracy_gap"])
        ),
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "maximum_protected_false_certificate_rate": maximum_protected_fcr,
        "total_unsafe_unprotected_false_positive_events": total_unsafe,
        "total_alerted_unsafe_false_positive_events": total_alerted_unsafe,
        "alerted_unsafe_false_positive_coverage": unsafe_coverage,
        "observability_sensitivity": observability_sensitivity,
        "minimum_negative_control_accuracy_gap": (
            minimum_negative_accuracy_gap
        ),
    }


def _is_pass(evaluation: Mapping[str, Any]) -> bool:
    return (
        evaluation["decision"]
        == CertificateDecision.THRESHOLD_PASS.value
    )


def _write_outputs(
    *,
    loaded: LoadedDegradationProtocol,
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
    gate = summary["gate"]
    lines = [
        "# Duffing Degradation Safety v0.1",
        "",
        f"- Protocol: `{result['protocol_id']}`",
        f"- Status: `{result['calibration_status']}`",
        f"- Evidence ceiling: `{result['evidence_stage_ceiling']}`",
        f"- Held-out cells: {summary['heldout_cells']}",
        f"- Oracle threshold-pass cells: {summary['oracle_threshold_passes']}",
        (
            "- Maximum protected false-certificate rate: "
            f"{gate['maximum_protected_false_certificate_rate']:.3f}"
        ),
        (
            "- Unsafe unprotected false-positive events: "
            f"{gate['total_unsafe_unprotected_false_positive_events']}"
        ),
        (
            "- Alerted unsafe-event coverage: "
            f"{gate['alerted_unsafe_false_positive_coverage']:.3f}"
        ),
        "",
        "## Frame surface",
        "",
        "| Frame | Family | Protected accuracy | Protected FCR | Unprotected FCR | Mean observability | Alert rate |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for frame_id, metrics in summary["frame_metrics"].items():
        lines.append(
            f"| `{frame_id}` | {metrics['family']} | "
            f"{metrics['protected']['decision_accuracy']:.3f} | "
            f"{metrics['protected']['false_certificate_rate']:.3f} | "
            f"{metrics['unprotected']['false_certificate_rate']:.3f} | "
            f"{metrics['mean_structural_observability']:.3f} | "
            f"{metrics['observability_alert_rate']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Claim boundary",
            "",
            "This result is a finite synthetic degradation surface. It tests "
            "one oracle-scored observability gate and does not establish a "
            "general safety guarantee, boundary-confidence validity, or "
            "production readiness.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run Duffing degradation and alert-precedence calibration."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    loaded = load_degradation_protocol(args.protocol)
    result = run_degradation_protocol(loaded)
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
