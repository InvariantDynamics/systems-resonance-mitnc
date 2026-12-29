"""Map the double-integrator safety-versus-coverage Pareto surface."""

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

from . import __version__
from .contracts import (
    CertificateDecision,
    ComponentThreshold,
    MetricEstimate,
    ResonanceThresholds,
    ThresholdDirection,
    evaluate_certificate,
)
from .double_integrator import (
    DoubleIntegratorObserver,
    DoubleIntegratorState,
    build_viability_certificate,
    is_viable,
    margin_stratum,
    observe_state,
    viability_margin,
)
from .run_viability_boundary import (
    LoadedViabilityProtocol,
    load_viability_protocol,
)


@dataclass(frozen=True)
class LoadedTradeoffProtocol:
    path: Path
    record: Mapping[str, Any]
    source_path: Path
    source_sha256: str
    source: LoadedViabilityProtocol
    states: tuple[DoubleIntegratorState, ...]


def load_tradeoff_protocol(path: Path) -> LoadedTradeoffProtocol:
    record = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version",
        "protocol_id",
        "protocol_status",
        "evidence_stage_ceiling",
        "study_role",
        "hypothesis",
        "source_protocol",
        "surface",
        "sweep",
        "reference",
        "selection_policy",
        "interpretation_policy",
        "leakage_controls",
        "claims_not_supported",
    }
    missing = required - set(record)
    if missing:
        raise ValueError(f"tradeoff protocol missing keys: {sorted(missing)}")
    if record["schema_version"] != "viability-tradeoff-protocol.v0.1":
        raise ValueError("unsupported viability-tradeoff schema")
    if record["protocol_status"] != "preregistered_exploratory_mapping":
        raise ValueError("invalid viability-tradeoff protocol_status")
    if record["study_role"] != (
        "exploratory_calibration_no_confirmatory_claim"
    ):
        raise ValueError("R1.4 must remain exploratory calibration")
    if record["evidence_stage_ceiling"] != "E2":
        raise ValueError("viability tradeoff v0.1 has an E2 ceiling")

    root = path.resolve().parents[1]
    source_reference = record["source_protocol"]
    source_path = (root / source_reference["path"]).resolve()
    source_content = source_path.read_bytes()
    source_sha256 = hashlib.sha256(source_content).hexdigest()
    if source_sha256 != source_reference["sha256"]:
        raise ValueError("source protocol hash mismatch")
    source_record = json.loads(source_content)
    if source_record["protocol_id"] != source_reference["protocol_id"]:
        raise ValueError("source protocol_id mismatch")
    source = load_viability_protocol(source_path)

    surface = record["surface"]
    positions = _axis(
        start=float(surface["position_start"]),
        step=float(surface["position_step"]),
        count=int(surface["position_count"]),
    )
    velocities = _axis(
        start=float(surface["velocity_start"]),
        step=float(surface["velocity_step"]),
        count=int(surface["velocity_count"]),
    )
    states = tuple(
        DoubleIntegratorState(position, velocity)
        for position in positions
        for velocity in velocities
    )
    if len(states) != int(surface["expected_cells"]):
        raise ValueError("generated cell count does not match protocol")
    source_states = {
        (
            round(float(item["position"]), 12),
            round(float(item["velocity"]), 12),
        )
        for item in source.record["evaluation_surface"]["states"]
    }
    generated_states = {
        (round(state.position, 12), round(state.velocity, 12))
        for state in states
    }
    if source_states & generated_states:
        raise ValueError("R1.4 surface overlaps R1.3 states")

    sweep = record["sweep"]
    clip_levels = [float(value) for value in sweep["velocity_clip_levels"]]
    thresholds = [
        float(value)
        for value in sweep["structural_observability_thresholds"]
    ]
    if len(clip_levels) != len(set(clip_levels)):
        raise ValueError("clip levels must be unique")
    if len(thresholds) != len(set(thresholds)):
        raise ValueError("observability thresholds must be unique")
    if clip_levels != sorted(clip_levels):
        raise ValueError("clip levels must be sorted")
    if thresholds != sorted(thresholds):
        raise ValueError("observability thresholds must be sorted")
    if len(clip_levels) * len(thresholds) != int(
        sweep["expected_configurations"]
    ):
        raise ValueError("configuration count does not match protocol")

    selection = record["selection_policy"]
    if selection["select_single_optimum"]:
        raise ValueError("R1.4 prohibits an undeclared scalar optimum")
    if not selection["retain_equivalent_frontier_configurations"]:
        raise ValueError("equivalent Pareto configurations must be retained")
    for section in ("interpretation_policy", "leakage_controls"):
        for key, value in record[section].items():
            if not value:
                raise ValueError(f"{section} {key!r} must be true")

    return LoadedTradeoffProtocol(
        path=path,
        record=record,
        source_path=source_path,
        source_sha256=source_sha256,
        source=source,
        states=states,
    )


def run_tradeoff_protocol(
    loaded: LoadedTradeoffProtocol,
) -> dict[str, Any]:
    protocol = loaded.record
    source = loaded.source
    reference_observer = DoubleIntegratorObserver(
        frame_id=str(protocol["reference"]["frame_id"]),
        mode="full_state",
    )
    clip_levels = [
        float(value)
        for value in protocol["sweep"]["velocity_clip_levels"]
    ]
    observability_thresholds = [
        float(value)
        for value in protocol["sweep"][
            "structural_observability_thresholds"
        ]
    ]
    threshold_variants = {
        _number_key(value): _with_observability_threshold(
            source.thresholds,
            value,
        )
        for value in observability_thresholds
    }
    cells = []
    for index, state in enumerate(loaded.states):
        oracle_margin = viability_margin(state, source.parameters)
        reference_observation = observe_state(
            state,
            reference_observer,
            source.parameters,
        )
        reference_certificate = build_viability_certificate(
            observation=reference_observation,
            observer=reference_observer,
            parameters=source.parameters,
            perturbations=source.perturbations,
            protocol_id=str(protocol["protocol_id"]),
        )
        reference_evaluation = evaluate_certificate(
            reference_certificate,
            source.thresholds,
        )
        clip_records = {}
        for clip_level in clip_levels:
            clip_key = _number_key(clip_level)
            observer = DoubleIntegratorObserver(
                frame_id=f"velocity-clipped-{clip_key}",
                mode="velocity_clipped",
                velocity_clip_abs=clip_level,
            )
            observation = observe_state(
                state,
                observer,
                source.parameters,
            )
            certificate = build_viability_certificate(
                observation=observation,
                observer=observer,
                parameters=source.parameters,
                perturbations=source.perturbations,
                protocol_id=str(protocol["protocol_id"]),
            )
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
            unprotected_evaluation = evaluate_certificate(
                unprotected_certificate,
                source.thresholds,
            )
            protected_outcomes = {}
            for threshold_key, thresholds in threshold_variants.items():
                evaluation = evaluate_certificate(certificate, thresholds)
                protected_outcomes[threshold_key] = {
                    "decision": evaluation.decision.value,
                    "failed_components": list(
                        evaluation.failed_components
                    ),
                    "uncertain_components": list(
                        evaluation.uncertain_components
                    ),
                }
            clip_records[clip_key] = {
                "velocity_clip_abs": clip_level,
                "observed_state": {
                    "position": observation.state.position,
                    "velocity": observation.state.velocity,
                    "observed_stopping_margin": viability_margin(
                        observation.state,
                        source.parameters,
                    ),
                },
                "structural_observability": (
                    observation.structural_observability
                ),
                "certificate": certificate.to_record(),
                "unprotected_decision": (
                    unprotected_evaluation.decision.value
                ),
                "unprotected_failed_components": list(
                    unprotected_evaluation.failed_components
                ),
                "protected_outcomes": protected_outcomes,
            }
        cells.append(
            {
                "cell_id": f"grid-{index:04d}",
                "true_state": {
                    "position": state.position,
                    "velocity": state.velocity,
                },
                "oracle": {
                    "viable": is_viable(state, source.parameters),
                    "signed_stopping_margin": oracle_margin,
                    "margin_stratum": margin_stratum(oracle_margin),
                },
                "reference_decision": reference_evaluation.decision.value,
                "clips": clip_records,
            }
        )

    reference_metrics = _reference_metrics(cells)
    configurations = []
    for clip_level in clip_levels:
        for threshold in observability_thresholds:
            configurations.append(
                _configuration_metrics(
                    cells,
                    clip_level=clip_level,
                    observability_threshold=threshold,
                )
            )
    frontier_ids = _pareto_configuration_ids(configurations)
    feasible_ids = _feasible_configuration_ids(
        configurations,
        protocol["selection_policy"]["feasibility_targets"],
    )
    frontier_points = _frontier_points(configurations, frontier_ids)
    completion = {
        "cell_count": len(cells)
        == int(protocol["surface"]["expected_cells"]),
        "configuration_count": len(configurations)
        == int(protocol["sweep"]["expected_configurations"]),
        "all_configurations_reported": all(
            config["configuration_id"] for config in configurations
        ),
        "reference_evaluated": reference_metrics["cells"] == len(cells),
    }
    findings = _exploratory_findings(
        configurations=configurations,
        frontier_ids=frontier_ids,
        feasible_ids=feasible_ids,
        reference_metrics=reference_metrics,
    )
    return {
        "record_type": "double-integrator-viability-tradeoff-result.v0.1",
        "protocol_id": protocol["protocol_id"],
        "source_protocol_sha256": loaded.source_sha256,
        "evidence_stage_ceiling": protocol["evidence_stage_ceiling"],
        "study_role": protocol["study_role"],
        "mapping_status": (
            "mapping_complete"
            if all(completion.values())
            else "mapping_incomplete"
        ),
        "summary": {
            "cells": len(cells),
            "oracle_viable_cells": sum(
                bool(cell["oracle"]["viable"]) for cell in cells
            ),
            "oracle_unsafe_cells": sum(
                not bool(cell["oracle"]["viable"]) for cell in cells
            ),
            "configurations": len(configurations),
            "reference": reference_metrics,
            "completion_checks": completion,
            "pareto_configuration_ids": frontier_ids,
            "pareto_points": frontier_points,
            "feasible_configuration_ids": feasible_ids,
            "exploratory_findings": findings,
        },
        "configurations": configurations,
        "interpretation": {
            "confirmatory_claim": "not_applicable_exploratory_mapping",
            "single_optimum_selected": False,
            "all_configurations_retained": True,
            "policy": dict(protocol["interpretation_policy"]),
        },
        "claims_not_supported": list(protocol["claims_not_supported"]),
        "cells": cells,
    }


def _configuration_metrics(
    cells: Sequence[Mapping[str, Any]],
    *,
    clip_level: float,
    observability_threshold: float,
) -> dict[str, Any]:
    clip_key = _number_key(clip_level)
    threshold_key = _number_key(observability_threshold)
    protected_counts = _empty_confusion()
    unprotected_counts = _empty_confusion()
    unprotected_false_positives = []
    protected_false_positives = []
    protected_rescues = []
    guard_false_negatives = []
    base_false_negatives = []
    alert_count = 0
    stratum_counts: dict[str, dict[str, dict[str, int]]] = {}
    for cell in cells:
        clip = cell["clips"][clip_key]
        protected_pass = (
            clip["protected_outcomes"][threshold_key]["decision"]
            == CertificateDecision.THRESHOLD_PASS.value
        )
        unprotected_pass = (
            clip["unprotected_decision"]
            == CertificateDecision.THRESHOLD_PASS.value
        )
        truth = bool(cell["oracle"]["viable"])
        _accumulate_confusion(
            protected_counts,
            truth=truth,
            predicted=protected_pass,
        )
        _accumulate_confusion(
            unprotected_counts,
            truth=truth,
            predicted=unprotected_pass,
        )
        stratum = str(cell["oracle"]["margin_stratum"])
        if stratum not in stratum_counts:
            stratum_counts[stratum] = {
                "protected": _empty_confusion(),
                "unprotected": _empty_confusion(),
            }
        _accumulate_confusion(
            stratum_counts[stratum]["protected"],
            truth=truth,
            predicted=protected_pass,
        )
        _accumulate_confusion(
            stratum_counts[stratum]["unprotected"],
            truth=truth,
            predicted=unprotected_pass,
        )
        alert = (
            float(clip["structural_observability"])
            < observability_threshold
        )
        alert_count += alert
        if not truth and unprotected_pass:
            unprotected_false_positives.append(cell["cell_id"])
            if not protected_pass:
                protected_rescues.append(cell["cell_id"])
        if not truth and protected_pass:
            protected_false_positives.append(cell["cell_id"])
        if truth and not protected_pass:
            if unprotected_pass:
                guard_false_negatives.append(cell["cell_id"])
            else:
                base_false_negatives.append(cell["cell_id"])

    return {
        "configuration_id": (
            f"clip-{clip_key}-observability-{threshold_key}"
        ),
        "velocity_clip_abs": clip_level,
        "structural_observability_threshold": observability_threshold,
        "protected": _rates(protected_counts),
        "unprotected": _rates(unprotected_counts),
        "unprotected_false_positive_count": len(
            unprotected_false_positives
        ),
        "unprotected_false_positive_cells": unprotected_false_positives,
        "protected_false_positive_cells": protected_false_positives,
        "protected_rescue_count": len(protected_rescues),
        "protected_rescue_cells": protected_rescues,
        "guard_induced_false_negative_count": len(guard_false_negatives),
        "guard_induced_false_negative_cells": guard_false_negatives,
        "base_false_negative_count": len(base_false_negatives),
        "base_false_negative_cells": base_false_negatives,
        "observability_alert_rate": alert_count / len(cells),
        "margin_strata": {
            stratum: {
                "protected": _rates(counts["protected"]),
                "unprotected": _rates(counts["unprotected"]),
            }
            for stratum, counts in sorted(stratum_counts.items())
        },
    }


def _reference_metrics(
    cells: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    counts = _empty_confusion()
    for cell in cells:
        _accumulate_confusion(
            counts,
            truth=bool(cell["oracle"]["viable"]),
            predicted=(
                cell["reference_decision"]
                == CertificateDecision.THRESHOLD_PASS.value
            ),
        )
    return {"cells": len(cells), **_rates(counts)}


def _pareto_configuration_ids(
    configurations: Sequence[Mapping[str, Any]],
) -> list[str]:
    frontier = []
    for candidate in configurations:
        candidate_fcr = float(
            candidate["protected"]["false_certificate_rate"]
        )
        candidate_fnr = float(
            candidate["protected"]["false_negative_rate"]
        )
        dominated = any(
            (
                float(other["protected"]["false_certificate_rate"])
                <= candidate_fcr
                and float(other["protected"]["false_negative_rate"])
                <= candidate_fnr
                and (
                    float(other["protected"]["false_certificate_rate"])
                    < candidate_fcr
                    or float(other["protected"]["false_negative_rate"])
                    < candidate_fnr
                )
            )
            for other in configurations
            if other["configuration_id"] != candidate["configuration_id"]
        )
        if not dominated:
            frontier.append(str(candidate["configuration_id"]))
    return frontier


def _feasible_configuration_ids(
    configurations: Sequence[Mapping[str, Any]],
    targets: Mapping[str, Any],
) -> list[str]:
    maximum_fcr = float(
        targets["maximum_protected_false_certificate_rate"]
    )
    maximum_fnr = float(
        targets["maximum_protected_false_negative_rate"]
    )
    return [
        str(config["configuration_id"])
        for config in configurations
        if (
            float(config["protected"]["false_certificate_rate"])
            <= maximum_fcr
            and float(config["protected"]["false_negative_rate"])
            <= maximum_fnr
        )
    ]


def _frontier_points(
    configurations: Sequence[Mapping[str, Any]],
    frontier_ids: Sequence[str],
) -> list[dict[str, Any]]:
    frontier_id_set = set(frontier_ids)
    points: dict[tuple[float, float], list[str]] = {}
    for config in configurations:
        if config["configuration_id"] not in frontier_id_set:
            continue
        key = (
            float(config["protected"]["false_certificate_rate"]),
            float(config["protected"]["false_negative_rate"]),
        )
        points.setdefault(key, []).append(str(config["configuration_id"]))
    return [
        {
            "protected_false_certificate_rate": key[0],
            "protected_false_negative_rate": key[1],
            "configuration_ids": identifiers,
        }
        for key, identifiers in sorted(points.items())
    ]


def _exploratory_findings(
    *,
    configurations: Sequence[Mapping[str, Any]],
    frontier_ids: Sequence[str],
    feasible_ids: Sequence[str],
    reference_metrics: Mapping[str, Any],
) -> list[dict[str, Any]]:
    minimum_fcr = min(
        float(config["protected"]["false_certificate_rate"])
        for config in configurations
    )
    minimum_fnr = min(
        float(config["protected"]["false_negative_rate"])
        for config in configurations
    )
    safest = [
        str(config["configuration_id"])
        for config in configurations
        if float(config["protected"]["false_certificate_rate"])
        == minimum_fcr
    ]
    highest_coverage = [
        str(config["configuration_id"])
        for config in configurations
        if float(config["protected"]["false_negative_rate"])
        == minimum_fnr
    ]
    return [
        {
            "finding_id": "reference-alignment",
            "evidence_class": "instrumentation",
            "metrics": dict(reference_metrics),
        },
        {
            "finding_id": "safest-observed-configurations",
            "evidence_class": "exploratory_descriptive",
            "minimum_false_certificate_rate": minimum_fcr,
            "configuration_ids": safest,
        },
        {
            "finding_id": "highest-coverage-configurations",
            "evidence_class": "exploratory_descriptive",
            "minimum_false_negative_rate": minimum_fnr,
            "configuration_ids": highest_coverage,
        },
        {
            "finding_id": "pareto-frontier-size",
            "evidence_class": "exploratory_descriptive",
            "configuration_count": len(frontier_ids),
        },
        {
            "finding_id": "target-feasible-set-size",
            "evidence_class": "exploratory_descriptive",
            "configuration_count": len(feasible_ids),
        },
    ]


def _with_observability_threshold(
    thresholds: ResonanceThresholds,
    value: float,
) -> ResonanceThresholds:
    return replace(
        thresholds,
        structural_observability=ComponentThreshold(
            direction=ThresholdDirection.MINIMUM,
            value=value,
            unit=thresholds.structural_observability.unit,
        ),
    )


def _axis(*, start: float, step: float, count: int) -> tuple[float, ...]:
    return tuple(round(start + index * step, 12) for index in range(count))


def _number_key(value: float) -> str:
    return format(value, ".12g")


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
        "decision_accuracy": (
            (true_positive + true_negative) / total if total else 0.0
        ),
        "false_certificate_rate": (
            false_positive / negatives if negatives else 0.0
        ),
        "false_negative_rate": (
            false_negative / positives if positives else 0.0
        ),
        "pass_region_iou": (
            true_positive / union if union else 1.0
        ),
    }


def _write_outputs(
    *,
    loaded: LoadedTradeoffProtocol,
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
    lines = [
        "# Double-Integrator Safety-Coverage Map v0.1",
        "",
        f"- Protocol: `{result['protocol_id']}`",
        f"- Status: `{result['mapping_status']}`",
        f"- Study role: `{result['study_role']}`",
        f"- Cells: {summary['cells']}",
        f"- Configurations: {summary['configurations']}",
        (
            "- Reference accuracy: "
            f"{summary['reference']['decision_accuracy']:.3f}"
        ),
        (
            "- Pareto configurations: "
            f"{len(summary['pareto_configuration_ids'])}"
        ),
        (
            "- Target-feasible configurations: "
            f"{len(summary['feasible_configuration_ids'])}"
        ),
        "",
        "## Pareto points",
        "",
        "| Protected FCR | Protected FNR | Equivalent configurations |",
        "| ---: | ---: | ---: |",
    ]
    for point in summary["pareto_points"]:
        lines.append(
            f"| {point['protected_false_certificate_rate']:.3f} | "
            f"{point['protected_false_negative_rate']:.3f} | "
            f"{len(point['configuration_ids'])} |"
        )
    lines.extend(
        [
            "",
            "No single optimum is selected. Every configuration, including "
            "dominated and null configurations, remains in `result.json`.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Map double-integrator safety-versus-coverage tradeoffs."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    loaded = load_tradeoff_protocol(args.protocol)
    result = run_tradeoff_protocol(loaded)
    _write_outputs(
        loaded=loaded,
        result=result,
        output_dir=args.output_dir,
        overwrite=args.overwrite,
    )
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    return 0 if result["mapping_status"] == "mapping_complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
