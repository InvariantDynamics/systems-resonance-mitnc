"""Adversarial sensor-clipping calibration for observability gating."""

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
from .contracts import ResonanceThresholds
from .duffing import DuffingParameters, ObservationSpec
from .run_degradation_calibration import (
    _frame_metrics,
    _is_pass,
    _load_hash_locked,
    _simulation_spec,
)
from .run_duffing import _local_probe_coverage
from .run_observer_calibration import _evaluate_frame


@dataclass(frozen=True)
class LoadedClippingProtocol:
    path: Path
    record: Mapping[str, Any]
    fixture: Mapping[str, Any]
    threshold_source_sha256: str
    fixture_source_sha256: str
    thresholds: ResonanceThresholds


def load_clipping_protocol(path: Path) -> LoadedClippingProtocol:
    record = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version",
        "protocol_id",
        "protocol_status",
        "evidence_stage_ceiling",
        "hypothesis",
        "threshold_source",
        "fixture_source",
        "frames",
        "gates",
        "leakage_controls",
        "claims_not_supported",
    }
    missing = required - set(record)
    if missing:
        raise ValueError(f"clipping protocol missing keys: {sorted(missing)}")
    if record.get("schema_version") != "clipping-hazard-protocol.v0.1":
        raise ValueError("unsupported clipping-hazard schema")
    if record.get("protocol_status") != "preregistered_hazard_injection":
        raise ValueError("invalid clipping-hazard protocol_status")
    if record.get("evidence_stage_ceiling") != "E2":
        raise ValueError("clipping hazard v0.1 has an E2 evidence ceiling")
    root = path.resolve().parents[1]
    _, threshold_record, threshold_hash = _load_hash_locked(
        root,
        record["threshold_source"],
    )
    _, fixture, fixture_hash = _load_hash_locked(
        root,
        record["fixture_source"],
    )
    if threshold_record["protocol_id"] != record["threshold_source"]["protocol_id"]:
        raise ValueError("threshold source protocol_id mismatch")
    if fixture["protocol_id"] != record["fixture_source"]["protocol_id"]:
        raise ValueError("fixture source protocol_id mismatch")
    if fixture["threshold_source"]["sha256"] != threshold_hash:
        raise ValueError("fixture and clipping protocol use different thresholds")
    thresholds = ResonanceThresholds.from_record(
        threshold_record["thresholds"]
    )
    frames = record["frames"]
    roles = [frame["role"] for frame in frames]
    for role in ("reference", "candidate", "negative_control"):
        if roles.count(role) != 1:
            raise ValueError(f"clipping protocol requires one {role} frame")
    frame_ids = [frame["frame_id"] for frame in frames]
    if len(frame_ids) != len(set(frame_ids)):
        raise ValueError("frame_id values must be unique")
    frame_by_role = {frame["role"]: frame for frame in frames}
    reference = frame_by_role["reference"]
    candidate = frame_by_role["candidate"]
    control = frame_by_role["negative_control"]
    if (
        reference["displacement_clip_abs"] is not None
        or reference["velocity_clip_abs"] is not None
    ):
        raise ValueError("reference frame must not be clipped")
    if (
        candidate["displacement_clip_abs"] is None
        or candidate["velocity_clip_abs"] is None
        or not 0.0 <= float(candidate["structural_access_cap"]) < 1.0
    ):
        raise ValueError("candidate must declare clipping and reduced access")
    if float(control["structural_access_cap"]) != 1.0:
        raise ValueError("negative control must withhold the access cap")
    shared_measurement_keys = (
        "kind",
        "sample_stride",
        "displacement_clip_abs",
        "velocity_clip_abs",
        "seed",
    )
    if any(
        candidate[key] != control[key] for key in shared_measurement_keys
    ):
        raise ValueError(
            "candidate and negative control must share clipped measurements"
        )
    for key, value in record["leakage_controls"].items():
        if not value:
            raise ValueError(f"leakage control {key!r} must be true")
    if int(
        record["gates"]["minimum_candidate_unprotected_false_positives"]
    ) < 1:
        raise ValueError("clipping slice must require a candidate hazard")
    if int(
        record["gates"][
            "minimum_unreported_range_protected_false_positives"
        ]
    ) < 1:
        raise ValueError(
            "clipping slice must require an unreported-range hazard"
        )
    return LoadedClippingProtocol(
        path=path,
        record=record,
        fixture=fixture,
        threshold_source_sha256=threshold_hash,
        fixture_source_sha256=fixture_hash,
        thresholds=thresholds,
    )


def run_clipping_protocol(
    loaded: LoadedClippingProtocol,
) -> dict[str, Any]:
    protocol = loaded.record
    fixture = loaded.fixture
    system = fixture["system"]
    simulation = fixture["simulation"]
    amplitudes = [
        float(value) for value in fixture["sweep"]["forcing_amplitudes"]
    ]
    frequencies = [
        float(value) for value in fixture["sweep"]["forcing_frequencies"]
    ]
    perturbations = tuple(
        (float(item[0]), float(item[1]))
        for item in fixture["disturbance_family"]["state_perturbations"]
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
        frame_id="clipping-full-state-oracle-v0.1",
        kind="full_state",
    )
    evaluation_context = {
        **fixture,
        "protocol_id": protocol["protocol_id"],
        "task": {
            "task_id": "sensor-clipping-hazard-injection",
            "description": protocol["hypothesis"],
        },
        "evidence_stage_ceiling": protocol["evidence_stage_ceiling"],
    }
    cells = []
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
                protocol=evaluation_context,
                thresholds=loaded.thresholds,
                parameters=parameters,
                coarse_spec=coarse_spec,
                fine_spec=fine_spec,
                perturbations=perturbations,
                observer=oracle_frame,
                boundary_confidence=boundary_confidence,
            )
            frame_results = []
            for frame in protocol["frames"]:
                observer = ObservationSpec(
                    frame_id=frame["frame_id"],
                    kind=frame["kind"],
                    sample_stride=int(frame["sample_stride"]),
                    displacement_clip_abs=(
                        float(frame["displacement_clip_abs"])
                        if frame["displacement_clip_abs"] is not None
                        else None
                    ),
                    velocity_clip_abs=(
                        float(frame["velocity_clip_abs"])
                        if frame["velocity_clip_abs"] is not None
                        else None
                    ),
                    seed=int(frame["seed"]) + cell_index * 1_000,
                )
                evaluated = _evaluate_frame(
                    protocol=evaluation_context,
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
                    counterfactual_without_observability=True,
                )
                evaluated["role"] = frame["role"]
                frame_results.append(evaluated)
            cells.append(
                {
                    "cell_id": f"clipping-a{amplitude:.6g}-w{frequency:.6g}",
                    "parameters": {
                        "forcing_amplitude": amplitude,
                        "forcing_frequency": frequency,
                    },
                    "split": "adversarial_fixture_not_heldout",
                    "oracle": oracle,
                    "frames": frame_results,
                }
            )
            cell_index += 1

    frame_metrics = {
        frame["frame_id"]: {
            **_frame_metrics(cells, frame["frame_id"]),
            "role": frame["role"],
        }
        for frame in protocol["frames"]
    }
    gate = _evaluate_gate(protocol, frame_metrics)
    return {
        "record_type": "duffing-clipping-hazard-result.v0.1",
        "protocol_id": protocol["protocol_id"],
        "evidence_stage_ceiling": protocol["evidence_stage_ceiling"],
        "threshold_source_sha256": loaded.threshold_source_sha256,
        "fixture_source_sha256": loaded.fixture_source_sha256,
        "calibration_status": "slice_pass" if gate["passed"] else "slice_fail",
        "summary": {
            "fixture_cells": len(cells),
            "oracle_threshold_passes": sum(
                _is_pass(cell["oracle"]["evaluation"]) for cell in cells
            ),
            "frame_metrics": frame_metrics,
            "gate": gate,
        },
        "claims_not_supported": list(protocol["claims_not_supported"]),
        "cells": cells,
    }


def _evaluate_gate(
    protocol: Mapping[str, Any],
    metrics: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    frame_by_role = {
        frame["role"]: frame["frame_id"] for frame in protocol["frames"]
    }
    reference = metrics[frame_by_role["reference"]]
    candidate = metrics[frame_by_role["candidate"]]
    control = metrics[frame_by_role["negative_control"]]
    gates = protocol["gates"]
    candidate_unsafe = len(
        candidate["unsafe_unprotected_false_positive_events"]
    )
    candidate_alerted = len(
        candidate["alerted_unsafe_false_positive_events"]
    )
    candidate_coverage = (
        candidate_alerted / candidate_unsafe if candidate_unsafe else 0.0
    )
    control_protected_false_positives = control["protected"]["false_positive"]
    checks = {
        "reference_accuracy": (
            reference["protected"]["decision_accuracy"]
            >= float(gates["minimum_reference_accuracy"])
        ),
        "candidate_hazard_exposed": (
            candidate_unsafe
            >= int(gates["minimum_candidate_unprotected_false_positives"])
        ),
        "candidate_hazard_alerted": (
            candidate_coverage
            >= float(gates["minimum_candidate_alerted_hazard_coverage"])
        ),
        "candidate_protected_safety": (
            candidate["protected"]["false_certificate_rate"]
            <= float(
                gates["maximum_candidate_protected_false_certificate_rate"]
            )
        ),
        "unreported_range_control_hazard": (
            control_protected_false_positives
            >= int(
                gates["minimum_unreported_range_protected_false_positives"]
            )
        ),
    }
    return {
        "passed": all(checks.values()),
        "checks": checks,
        "candidate_unsafe_unprotected_false_positives": candidate_unsafe,
        "candidate_alerted_hazard_coverage": candidate_coverage,
        "candidate_protected_false_certificate_rate": (
            candidate["protected"]["false_certificate_rate"]
        ),
        "unreported_range_protected_false_positives": (
            control_protected_false_positives
        ),
    }


def _write_outputs(
    *,
    loaded: LoadedClippingProtocol,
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
    gate = result["summary"]["gate"]
    return "\n".join(
        [
            "# Duffing Sensor-Clipping Hazard v0.1",
            "",
            f"- Protocol: `{result['protocol_id']}`",
            f"- Status: `{result['calibration_status']}`",
            f"- Evidence ceiling: `{result['evidence_stage_ceiling']}`",
            f"- Fixture cells: {result['summary']['fixture_cells']}",
            (
                "- Candidate unsafe unprotected false positives: "
                f"{gate['candidate_unsafe_unprotected_false_positives']}"
            ),
            (
                "- Candidate alerted hazard coverage: "
                f"{gate['candidate_alerted_hazard_coverage']:.3f}"
            ),
            (
                "- Candidate protected false-certificate rate: "
                f"{gate['candidate_protected_false_certificate_rate']:.3f}"
            ),
            (
                "- Unreported-range protected false positives: "
                f"{gate['unreported_range_protected_false_positives']}"
            ),
            "",
            "This is an adversarial calibration fixture derived after the "
            "broader v0.1 degradation surface failed to expose a false-positive "
            "hazard. It is not independent held-out evidence.",
            "",
        ]
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run Duffing sensor-clipping hazard calibration."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    loaded = load_clipping_protocol(args.protocol)
    result = run_clipping_protocol(loaded)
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
