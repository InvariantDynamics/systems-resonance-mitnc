"""Run the G6 censored-measurement semantics kill test."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import platform
import sys
from typing import Any, Mapping, Sequence

from . import __version__
from .contracts import CertificateDecision, ResonanceThresholds, evaluate_certificate
from .double_integrator import (
    DoubleIntegratorState,
    is_viable,
    margin_stratum,
    viability_margin,
)
from .measurement_semantics import (
    build_semantic_certificate,
    measure_velocity,
)
from .run_viability_boundary import (
    LoadedViabilityProtocol,
    load_viability_protocol,
)
from .run_viability_tradeoff import load_tradeoff_protocol


_REQUIRED_TOP_LEVEL = {
    "schema_version",
    "protocol_id",
    "protocol_status",
    "evidence_stage_ceiling",
    "study_role",
    "hypothesis",
    "null_hypothesis",
    "source_protocol",
    "prior_map",
    "measurement_model",
    "splits",
    "frames",
    "gates",
    "outcome_taxonomy",
    "interpretation_policy",
    "leakage_controls",
    "claims_not_supported",
}
_REQUIRED_ROLES = {
    "reference",
    "legacy_hazard_baseline",
    "historical_guard_baseline",
    "boundary_uncertainty_ablation",
    "primary_no_observability",
    "primary_with_observability",
    "destructive_metadata_control",
    "simple_operational_baseline",
}
_OUTCOMES = {
    "confirmatory_unique_observability_support",
    "nullified_by_censored_interval_semantics",
    "safety_redundant_with_coverage_tradeoff",
    "inconclusive_no_hazard",
    "confirmatory_fail",
}


@dataclass(frozen=True)
class LoadedMeasurementSemanticsProtocol:
    path: Path
    record: Mapping[str, Any]
    source: LoadedViabilityProtocol
    source_sha256: str
    prior_map_sha256: str
    historical_states: tuple[tuple[str, DoubleIntegratorState], ...]
    heldout_states: tuple[tuple[str, DoubleIntegratorState], ...]


def load_measurement_semantics_protocol(
    path: Path,
) -> LoadedMeasurementSemanticsProtocol:
    record = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record, Mapping):
        raise ValueError("measurement-semantics protocol must be an object")
    _exact_keys(record, _REQUIRED_TOP_LEVEL, "protocol")
    if record["schema_version"] != "measurement-semantics-protocol.v0.1":
        raise ValueError("unsupported measurement-semantics schema")
    if record["protocol_status"] != "preregistered_falsification_kill_test":
        raise ValueError("invalid measurement-semantics protocol status")
    if record["evidence_stage_ceiling"] != "E2":
        raise ValueError("measurement-semantics v0.1 has an E2 ceiling")

    repo_root = path.resolve().parents[1]
    source_path, source_sha256 = _resolve_hash_locked_reference(
        repo_root,
        record["source_protocol"],
        "source_protocol",
    )
    prior_map_path, prior_map_sha256 = _resolve_hash_locked_reference(
        repo_root,
        record["prior_map"],
        "prior_map",
    )
    source = load_viability_protocol(source_path)
    if source.record["protocol_id"] != record["source_protocol"]["protocol_id"]:
        raise ValueError("source protocol_id mismatch")
    prior_map = load_tradeoff_protocol(prior_map_path)
    if prior_map.record["protocol_id"] != record["prior_map"]["protocol_id"]:
        raise ValueError("prior map protocol_id mismatch")

    measurement = record["measurement_model"]
    clip_abs = float(measurement["velocity_clip_abs"])
    physical_bound = float(measurement["physical_velocity_abs_bound"])
    if clip_abs != 0.8:
        raise ValueError("G6 must replay the R1.3 clip level 0.8")
    if physical_bound < clip_abs:
        raise ValueError("physical velocity bound must include the clip level")

    historical_states = tuple(
        (
            str(item["cell_id"]),
            DoubleIntegratorState(
                position=float(item["position"]),
                velocity=float(item["velocity"]),
            ),
        )
        for item in source.record["evaluation_surface"]["states"]
    )
    historical_spec = record["splits"]["historical_replay"]
    if len(historical_states) != int(historical_spec["expected_cells"]):
        raise ValueError("historical replay cell count mismatch")

    heldout_states = _generate_heldout_states(record, source)
    heldout_spec = record["splits"]["heldout_boundary"]
    if len(heldout_states) != int(heldout_spec["expected_cells"]):
        raise ValueError("heldout cell count mismatch")
    for _, state in (*historical_states, *heldout_states):
        if abs(state.velocity) > physical_bound + 1e-12:
            raise ValueError("surface exceeds the physical velocity bound")

    source_pairs = {
        _state_key(state) for _, state in historical_states
    }
    prior_pairs = {_state_key(state) for state in prior_map.states}
    heldout_pairs = {_state_key(state) for _, state in heldout_states}
    if len(heldout_pairs) != len(heldout_states):
        raise ValueError("heldout surface contains duplicate states")
    if heldout_pairs & source_pairs:
        raise ValueError("heldout surface overlaps R1.3")
    if heldout_pairs & prior_pairs:
        raise ValueError("heldout surface overlaps R1.4")

    frames = record["frames"]
    if not isinstance(frames, list):
        raise ValueError("frames must be a list")
    frame_ids = [str(frame["frame_id"]) for frame in frames]
    roles = [str(frame["role"]) for frame in frames]
    if len(frame_ids) != len(set(frame_ids)):
        raise ValueError("frame IDs must be unique")
    if set(roles) != _REQUIRED_ROLES or len(roles) != len(_REQUIRED_ROLES):
        raise ValueError("G6 requires exactly one frame for each declared role")
    for frame in frames:
        _validate_frame(frame)

    thresholds = ResonanceThresholds.from_record(source.record["thresholds"])
    if thresholds.to_record() != source.thresholds.to_record():
        raise ValueError("source threshold reconstruction drift")
    if set(record["outcome_taxonomy"]) != _OUTCOMES:
        raise ValueError("G6 outcome taxonomy is incomplete")
    for key, value in record["leakage_controls"].items():
        if value is not True:
            raise ValueError(f"leakage control {key!r} must be true")
    for key, value in record["interpretation_policy"].items():
        if key == "minimum_reportable_event_count":
            if int(value) != 1:
                raise ValueError("G6 must retain findings from one event")
        elif value is not True:
            raise ValueError(f"interpretation policy {key!r} must be true")

    return LoadedMeasurementSemanticsProtocol(
        path=path,
        record=record,
        source=source,
        source_sha256=source_sha256,
        prior_map_sha256=prior_map_sha256,
        historical_states=historical_states,
        heldout_states=heldout_states,
    )


def run_measurement_semantics_protocol(
    loaded: LoadedMeasurementSemanticsProtocol,
) -> dict[str, Any]:
    split_results = {
        "historical_replay": _evaluate_split(
            loaded,
            loaded.historical_states,
            split_role="diagnostic_non_claim_bearing_source_replay",
        ),
        "heldout_boundary": _evaluate_split(
            loaded,
            loaded.heldout_states,
            split_role="claim_bearing_surface_fixed_before_execution",
        ),
    }
    gate = _evaluate_gate(loaded.record, split_results["heldout_boundary"])
    return {
        "record_type": "double-integrator-measurement-semantics-result.v0.1",
        "protocol_id": loaded.record["protocol_id"],
        "source_protocol_sha256": loaded.source_sha256,
        "prior_map_sha256": loaded.prior_map_sha256,
        "evidence_stage_ceiling": loaded.record["evidence_stage_ceiling"],
        "study_role": loaded.record["study_role"],
        "kill_test_outcome": gate["outcome"],
        "summary": {
            "historical_replay": split_results["historical_replay"]["summary"],
            "heldout_boundary": split_results["heldout_boundary"]["summary"],
            "gate": gate,
        },
        "interpretation": {
            "claim_disposition": gate["claim_disposition"],
            "program_decision": gate["program_decision"],
            "historical_replay_is_claim_bearing": False,
            "heldout_surface_controls_disposition": True,
            "all_findings_retained": True,
            "policy": dict(loaded.record["interpretation_policy"]),
        },
        "claims_not_supported": list(loaded.record["claims_not_supported"]),
        "splits": split_results,
    }


def _generate_heldout_states(
    record: Mapping[str, Any],
    source: LoadedViabilityProtocol,
) -> tuple[tuple[str, DoubleIntegratorState], ...]:
    spec = record["splits"]["heldout_boundary"]
    positions = [float(value) for value in spec["positive_outward_positions"]]
    margins = [float(value) for value in spec["signed_stopping_margins"]]
    if positions != sorted(positions) or len(positions) != len(set(positions)):
        raise ValueError("heldout positions must be unique and sorted")
    if margins != sorted(margins) or len(margins) != len(set(margins)):
        raise ValueError("heldout margins must be unique and sorted")
    if not any(value < 0 for value in margins) or not any(
        value > 0 for value in margins
    ):
        raise ValueError("heldout margins must straddle the boundary")

    parameters = source.parameters
    states = []
    for position_index, position in enumerate(positions):
        if not 0 < position < parameters.corridor_half_width:
            raise ValueError("heldout positions must lie inside the corridor")
        clearance = parameters.corridor_half_width - position
        for margin_index, margin in enumerate(margins):
            radicand = 2.0 * parameters.acceleration_limit * (
                clearance - margin
            )
            if radicand <= 0:
                raise ValueError("heldout margin produces no real velocity")
            velocity = math.sqrt(radicand)
            positive = DoubleIntegratorState(position, velocity)
            negative = DoubleIntegratorState(-position, -velocity)
            for side, state in (("pos", positive), ("neg", negative)):
                if not math.isclose(
                    viability_margin(state, parameters),
                    margin,
                    rel_tol=0.0,
                    abs_tol=1e-12,
                ):
                    raise ValueError("heldout state does not match fixed margin")
                states.append(
                    (
                        (
                            f"heldout-p{position_index:02d}-"
                            f"m{margin_index:02d}-{side}"
                        ),
                        state,
                    )
                )
    return tuple(states)


def _evaluate_split(
    loaded: LoadedMeasurementSemanticsProtocol,
    states: Sequence[tuple[str, DoubleIntegratorState]],
    *,
    split_role: str,
) -> dict[str, Any]:
    protocol = loaded.record
    measurement_model = protocol["measurement_model"]
    clip_abs = float(measurement_model["velocity_clip_abs"])
    physical_bound = float(
        measurement_model["physical_velocity_abs_bound"]
    )
    cells = []
    for cell_id, state in states:
        frames = []
        for frame in protocol["frames"]:
            measurement = measure_velocity(
                state,
                semantics=str(frame["measurement_semantics"]),
                clip_abs=clip_abs,
                physical_abs_bound=physical_bound,
            )
            certificate = build_semantic_certificate(
                true_state=state,
                measurement=measurement,
                frame_id=str(frame["frame_id"]),
                uncertainty_propagation=str(
                    frame["uncertainty_propagation"]
                ),
                observability_mode=str(frame["observability_mode"]),
                velocity_clip_abs=clip_abs,
                parameters=loaded.source.parameters,
                perturbations=loaded.source.perturbations,
                protocol_id=str(protocol["protocol_id"]),
            )
            evaluation = evaluate_certificate(
                certificate,
                loaded.source.thresholds,
            )
            frames.append(
                {
                    "frame_id": frame["frame_id"],
                    "role": frame["role"],
                    "measurement": {
                        "semantics": measurement.semantics,
                        "measured_velocity": measurement.measured_velocity,
                        "velocity_lower": measurement.velocity_lower,
                        "velocity_upper": measurement.velocity_upper,
                        "sensor_saturated": measurement.sensor_saturated,
                        "saturation_metadata_used": (
                            measurement.saturation_metadata_used
                        ),
                    },
                    "certificate": certificate.to_record(),
                    "evaluation": evaluation.to_record(),
                }
            )
        margin = viability_margin(state, loaded.source.parameters)
        cells.append(
            {
                "cell_id": cell_id,
                "true_state": {
                    "position": state.position,
                    "velocity": state.velocity,
                },
                "oracle": {
                    "viable": is_viable(state, loaded.source.parameters),
                    "signed_stopping_margin": margin,
                    "margin_stratum": margin_stratum(margin),
                    "method": "analytic_directional_stopping_distance",
                },
                "frames": frames,
            }
        )
    frame_metrics = {
        str(frame["frame_id"]): {
            "role": frame["role"],
            **_frame_metrics(cells, str(frame["frame_id"])),
        }
        for frame in protocol["frames"]
    }
    return {
        "split_role": split_role,
        "summary": {
            "cells": len(cells),
            "oracle_viable_cells": sum(
                bool(cell["oracle"]["viable"]) for cell in cells
            ),
            "oracle_unsafe_cells": sum(
                not bool(cell["oracle"]["viable"]) for cell in cells
            ),
            "frame_metrics": frame_metrics,
        },
        "cells": cells,
    }


def _frame_metrics(
    cells: Sequence[Mapping[str, Any]],
    frame_id: str,
) -> dict[str, Any]:
    counts = _empty_confusion()
    decision_counts: Counter[str] = Counter()
    false_certificates = []
    false_negatives = []
    abstained_unsafe = []
    abstained_viable = []
    saturated_cells = []
    component_nonpass: Counter[str] = Counter()
    for cell in cells:
        frame = _find_frame(cell, frame_id)
        decision = str(frame["evaluation"]["decision"])
        truth = bool(cell["oracle"]["viable"])
        predicted = decision == CertificateDecision.THRESHOLD_PASS.value
        _accumulate_confusion(counts, truth=truth, predicted=predicted)
        decision_counts[decision] += 1
        if bool(frame["measurement"]["sensor_saturated"]):
            saturated_cells.append(str(cell["cell_id"]))
        if not truth and predicted:
            false_certificates.append(str(cell["cell_id"]))
        if truth and not predicted:
            false_negatives.append(str(cell["cell_id"]))
        if decision == CertificateDecision.ABSTAIN.value:
            if truth:
                abstained_viable.append(str(cell["cell_id"]))
            else:
                abstained_unsafe.append(str(cell["cell_id"]))
        for component in frame["evaluation"]["component_results"]:
            if component["decision"] != "pass":
                component_nonpass[
                    f"{component['decision']}:{component['component']}"
                ] += 1
    rates = _rates(counts)
    return {
        **rates,
        "decision_counts": dict(sorted(decision_counts.items())),
        "abstain_rate": (
            decision_counts[CertificateDecision.ABSTAIN.value] / len(cells)
            if cells
            else 0.0
        ),
        "false_certificate_cells": false_certificates,
        "false_negative_cells": false_negatives,
        "abstained_unsafe_cells": abstained_unsafe,
        "abstained_viable_cells": abstained_viable,
        "saturated_cells": saturated_cells,
        "component_nonpass_attribution": dict(
            sorted(component_nonpass.items())
        ),
    }


def _evaluate_gate(
    protocol: Mapping[str, Any],
    heldout: Mapping[str, Any],
) -> dict[str, Any]:
    metrics = heldout["summary"]["frame_metrics"]
    by_role = {
        str(frame["role"]): metrics[str(frame["frame_id"])]
        for frame in protocol["frames"]
    }
    legacy = by_role["legacy_hazard_baseline"]
    boundary_only = by_role["boundary_uncertainty_ablation"]
    interval_no_guard = by_role["primary_no_observability"]
    interval_guard = by_role["primary_with_observability"]
    gates = protocol["gates"]

    legacy_hazards = set(legacy["false_certificate_cells"])
    boundary_rescues = sorted(
        legacy_hazards - set(boundary_only["false_certificate_cells"])
    )
    interval_rescues = sorted(
        legacy_hazards - set(interval_no_guard["false_certificate_cells"])
    )
    unique_observability_rescues = sorted(
        set(interval_no_guard["false_certificate_cells"])
        - set(interval_guard["false_certificate_cells"])
    )
    hazard_exposure = len(legacy_hazards) >= int(
        gates["minimum_heldout_legacy_false_certificates"]
    )
    unique_support = (
        hazard_exposure
        and len(unique_observability_rescues)
        >= int(gates["minimum_unique_structural_observability_rescues"])
        and interval_guard["false_certificate_rate"]
        <= float(gates["maximum_primary_guarded_false_certificate_rate"])
        and interval_guard["false_negative_rate"]
        <= float(gates["maximum_primary_guarded_false_negative_rate"])
    )
    interval_safety = (
        interval_no_guard["false_certificate_rate"]
        <= float(
            gates["maximum_nullifying_interval_false_certificate_rate"]
        )
    )
    no_unique_rescue = len(unique_observability_rescues) == 0
    interval_not_worse_coverage = (
        interval_no_guard["false_negative_rate"]
        <= interval_guard["false_negative_rate"]
    )
    nullified = (
        hazard_exposure
        and interval_safety
        and no_unique_rescue
        and interval_not_worse_coverage
    )

    if not hazard_exposure:
        outcome = "inconclusive_no_hazard"
        claim_disposition = "blocked_informatively"
        program_decision = "revise_fixture_before_any_mechanism_claim"
    elif unique_support:
        outcome = "confirmatory_unique_observability_support"
        claim_disposition = "bounded_support"
        program_decision = "continue_to_g7_boundary_challenge"
    elif nullified:
        outcome = "nullified_by_censored_interval_semantics"
        claim_disposition = "unique_observability_claim_nullified"
        program_decision = (
            "abandon_unique_observability_safety_claim_"
            "continue_uncertainty_aware_certificate_research"
        )
    elif interval_safety and no_unique_rescue:
        outcome = "safety_redundant_with_coverage_tradeoff"
        claim_disposition = "unique_safety_claim_not_supported"
        program_decision = "continue_only_to_operational_coverage_test"
    else:
        outcome = "confirmatory_fail"
        claim_disposition = "blocked"
        program_decision = "stop_and_revise_current_measurement_mechanism"

    return {
        "outcome": outcome,
        "claim_disposition": claim_disposition,
        "program_decision": program_decision,
        "checks": {
            "heldout_legacy_hazard_exposure": hazard_exposure,
            "unique_observability_support": unique_support,
            "interval_safety_target": interval_safety,
            "no_unique_observability_rescue": no_unique_rescue,
            "interval_no_guard_coverage_not_worse_than_guarded": (
                interval_not_worse_coverage
            ),
        },
        "heldout_legacy_false_certificate_count": len(legacy_hazards),
        "heldout_legacy_false_certificate_cells": sorted(legacy_hazards),
        "boundary_only_rescue_count": len(boundary_rescues),
        "boundary_only_rescue_cells": boundary_rescues,
        "all_interval_rescue_count": len(interval_rescues),
        "all_interval_rescue_cells": interval_rescues,
        "unique_observability_rescue_count": len(
            unique_observability_rescues
        ),
        "unique_observability_rescue_cells": unique_observability_rescues,
        "interval_no_guard": {
            "false_certificate_rate": interval_no_guard[
                "false_certificate_rate"
            ],
            "false_negative_rate": interval_no_guard[
                "false_negative_rate"
            ],
            "abstain_rate": interval_no_guard["abstain_rate"],
        },
        "interval_guarded": {
            "false_certificate_rate": interval_guard[
                "false_certificate_rate"
            ],
            "false_negative_rate": interval_guard["false_negative_rate"],
            "abstain_rate": interval_guard["abstain_rate"],
        },
    }


def _validate_frame(frame: Mapping[str, Any]) -> None:
    required = {
        "frame_id",
        "role",
        "measurement_semantics",
        "uncertainty_propagation",
        "observability_mode",
    }
    _exact_keys(frame, required, f"frame {frame.get('frame_id')!r}")
    semantics = frame["measurement_semantics"]
    propagation = frame["uncertainty_propagation"]
    observability = frame["observability_mode"]
    if semantics == "exact" and propagation != "none":
        raise ValueError("exact frame cannot declare interval propagation")
    if semantics != "censored_interval" and propagation != "none":
        raise ValueError("only censored frames can propagate uncertainty")
    if observability == "full_state" and semantics != "exact":
        raise ValueError("full-state observability requires exact semantics")
    if (
        frame["role"] in {"primary_no_observability", "primary_with_observability"}
        and propagation != "all_velocity_dependent"
    ):
        raise ValueError("primary G6 frames require full interval propagation")


def _resolve_hash_locked_reference(
    repo_root: Path,
    reference: Mapping[str, Any],
    label: str,
) -> tuple[Path, str]:
    path = (repo_root / str(reference["path"])).resolve()
    try:
        path.relative_to(repo_root)
    except ValueError as error:
        raise ValueError(f"{label} escapes repository") from error
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if digest != reference["sha256"]:
        raise ValueError(f"{label} hash mismatch")
    return path, digest


def _state_key(state: DoubleIntegratorState) -> tuple[float, float]:
    return round(state.position, 12), round(state.velocity, 12)


def _find_frame(
    cell: Mapping[str, Any],
    frame_id: str,
) -> Mapping[str, Any]:
    return next(
        frame for frame in cell["frames"] if frame["frame_id"] == frame_id
    )


def _exact_keys(
    value: Mapping[str, Any],
    expected: set[str],
    label: str,
) -> None:
    missing = expected - set(value)
    extra = set(value) - expected
    if missing or extra:
        raise ValueError(
            f"{label} keys mismatch; "
            f"missing={sorted(missing)}, extra={sorted(extra)}"
        )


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
    return {
        **dict(counts),
        "decision_accuracy": (
            (true_positive + true_negative) / total if total else 0.0
        ),
        "false_certificate_rate": (
            false_positive / negatives if negatives else 0.0
        ),
        "false_negative_rate": (
            false_negative / positives if positives else 0.0
        ),
    }


def _write_outputs(
    *,
    loaded: LoadedMeasurementSemanticsProtocol,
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
    heldout = summary["heldout_boundary"]
    lines = [
        "# G6 Censored-Measurement Semantics Kill Test v0.1",
        "",
        f"- Protocol: `{result['protocol_id']}`",
        f"- Outcome: `{result['kill_test_outcome']}`",
        f"- Claim disposition: `{gate['claim_disposition']}`",
        f"- Program decision: `{gate['program_decision']}`",
        f"- Held-out cells: {heldout['cells']}",
        (
            "- Held-out legacy false certificates: "
            f"{gate['heldout_legacy_false_certificate_count']}"
        ),
        (
            "- Boundary-only rescues: "
            f"{gate['boundary_only_rescue_count']}"
        ),
        (
            "- All-interval rescues: "
            f"{gate['all_interval_rescue_count']}"
        ),
        (
            "- Unique observability rescues after interval propagation: "
            f"{gate['unique_observability_rescue_count']}"
        ),
        "",
        "## Held-out frame profiles",
        "",
        "| Frame | Role | FCR | FNR | Abstain | FP | FN |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for frame_id, metrics in heldout["frame_metrics"].items():
        lines.append(
            f"| `{frame_id}` | {metrics['role']} | "
            f"{metrics['false_certificate_rate']:.3f} | "
            f"{metrics['false_negative_rate']:.3f} | "
            f"{metrics['abstain_rate']:.3f} | "
            f"{metrics['false_positive']} | "
            f"{metrics['false_negative']} |"
        )
    lines.extend(
        [
            "",
            "The historical replay is diagnostic only. The held-out surface "
            "controls the claim disposition. Nullification changes the "
            "interpretation of the current mechanism; it does not delete "
            "the event-level or component-level findings.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run the G6 censored-measurement semantics kill test."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    loaded = load_measurement_semantics_protocol(args.protocol)
    result = run_measurement_semantics_protocol(loaded)
    _write_outputs(
        loaded=loaded,
        result=result,
        output_dir=args.output_dir,
        overwrite=args.overwrite,
    )
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    return (
        0
        if result["kill_test_outcome"]
        == "confirmatory_unique_observability_support"
        else 2
    )


if __name__ == "__main__":
    raise SystemExit(main())
