"""Known-boundary calibration for the bounded double integrator."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import statistics
import sys
from typing import Any, Mapping, Sequence

from . import __version__
from .contracts import (
    CertificateDecision,
    MetricEstimate,
    ResonanceThresholds,
    evaluate_certificate,
)
from .double_integrator import (
    DoubleIntegratorObserver,
    DoubleIntegratorParameters,
    DoubleIntegratorState,
    build_viability_certificate,
    is_viable,
    margin_stratum,
    observe_state,
    viability_margin,
)


@dataclass(frozen=True)
class LoadedViabilityProtocol:
    path: Path
    record: Mapping[str, Any]
    parameters: DoubleIntegratorParameters
    perturbations: tuple[DoubleIntegratorState, ...]
    thresholds: ResonanceThresholds


def load_viability_protocol(path: Path) -> LoadedViabilityProtocol:
    record = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version",
        "protocol_id",
        "protocol_status",
        "evidence_stage_ceiling",
        "hypothesis",
        "design_context",
        "system",
        "task",
        "oracle",
        "resource_profile",
        "disturbance_family",
        "evaluation_surface",
        "frames",
        "thresholds",
        "gates",
        "interpretation_policy",
        "leakage_controls",
        "claims_not_supported",
    }
    missing = required - set(record)
    if missing:
        raise ValueError(f"viability protocol missing keys: {sorted(missing)}")
    if record["schema_version"] != "viability-boundary-protocol.v0.1":
        raise ValueError("unsupported viability-boundary schema")
    if record["protocol_status"] != "preregistered_known_boundary":
        raise ValueError("invalid viability protocol_status")
    if record["evidence_stage_ceiling"] != "E2":
        raise ValueError("viability calibration v0.1 has an E2 ceiling")
    if not record["oracle"]["independent_of_certificate_thresholds"]:
        raise ValueError("viability oracle must be independent of thresholds")

    system = record["system"]
    parameters = DoubleIntegratorParameters(
        corridor_half_width=float(system["corridor_half_width"]),
        acceleration_limit=float(system["acceleration_limit"]),
        planning_horizon=float(system["planning_horizon"]),
        velocity_scale=float(system["velocity_scale"]),
    )
    perturbations = tuple(
        DoubleIntegratorState(float(item[0]), float(item[1]))
        for item in record["disturbance_family"]["state_perturbations"]
    )
    thresholds = ResonanceThresholds.from_record(record["thresholds"])

    states = record["evaluation_surface"]["states"]
    cell_ids = [state["cell_id"] for state in states]
    if len(cell_ids) != len(set(cell_ids)):
        raise ValueError("cell_id values must be unique")
    state_pairs = {
        (round(float(state["position"]), 12), round(float(state["velocity"]), 12))
        for state in states
    }
    for position, velocity in state_pairs:
        if (
            round(-position, 12),
            round(-velocity, 12),
        ) not in state_pairs:
            raise ValueError(
                "evaluation surface must contain every mirrored state"
            )

    frames = record["frames"]
    frame_ids = [frame["frame_id"] for frame in frames]
    if len(frame_ids) != len(set(frame_ids)):
        raise ValueError("frame_id values must be unique")
    roles = [frame["role"] for frame in frames]
    for role in ("reference", "primary_candidate", "negative_control"):
        if roles.count(role) != 1:
            raise ValueError(f"viability protocol requires one {role}")
    if "exploratory_degradation" not in roles:
        raise ValueError("viability protocol requires exploratory degradation")
    frame_by_role = {frame["role"]: frame for frame in frames}
    if frame_by_role["reference"]["mode"] != "full_state":
        raise ValueError("reference frame must be full_state")
    if frame_by_role["primary_candidate"]["mode"] != "velocity_clipped":
        raise ValueError("primary candidate must be velocity_clipped")

    for key, value in record["leakage_controls"].items():
        if not value:
            raise ValueError(f"leakage control {key!r} must be true")
    policy = record["interpretation_policy"]
    policy_flags = (
        "confirmatory_claim_is_narrow",
        "gate_failure_does_not_suppress_exploratory_findings",
        "report_every_frame_and_margin_stratum",
        "report_protected_rescues_and_false_negative_cost",
        "report_component_level_failure_attribution",
        "descriptive_patterns_require_no_p_value",
        "exploratory_results_cannot_be_relabelled_confirmatory",
    )
    for key in policy_flags:
        if not policy[key]:
            raise ValueError(f"interpretation policy {key!r} must be true")
    if int(policy["minimum_reportable_event_count"]) != 1:
        raise ValueError("v0.1 must retain findings from a single event")
    required_outcomes = {
        "confirmatory_pass",
        "partial_support",
        "inconclusive_no_hazard",
        "confirmatory_fail",
    }
    if set(policy["outcome_taxonomy"]) != required_outcomes:
        raise ValueError("outcome taxonomy is incomplete")
    if int(
        record["gates"]["confirmatory"][
            "minimum_primary_unprotected_false_positives"
        ]
    ) < 1:
        raise ValueError("confirmatory gate must require an exposed hazard")

    return LoadedViabilityProtocol(
        path=path,
        record=record,
        parameters=parameters,
        perturbations=perturbations,
        thresholds=thresholds,
    )


def run_viability_protocol(
    loaded: LoadedViabilityProtocol,
) -> dict[str, Any]:
    protocol = loaded.record
    cells = []
    for state_record in protocol["evaluation_surface"]["states"]:
        state = DoubleIntegratorState(
            position=float(state_record["position"]),
            velocity=float(state_record["velocity"]),
        )
        margin = viability_margin(state, loaded.parameters)
        frame_records = [
            _evaluate_frame(
                protocol=protocol,
                state=state,
                frame=frame,
                parameters=loaded.parameters,
                perturbations=loaded.perturbations,
                thresholds=loaded.thresholds,
            )
            for frame in protocol["frames"]
        ]
        cells.append(
            {
                "cell_id": state_record["cell_id"],
                "true_state": {
                    "position": state.position,
                    "velocity": state.velocity,
                },
                "oracle": {
                    "viable": is_viable(state, loaded.parameters),
                    "signed_stopping_margin": margin,
                    "margin_stratum": margin_stratum(margin),
                    "method": "analytic_directional_stopping_distance",
                },
                "frames": frame_records,
            }
        )

    frame_metrics = {
        frame["frame_id"]: {
            **_frame_metrics(cells, frame["frame_id"]),
            "role": frame["role"],
            "mode": frame["mode"],
        }
        for frame in protocol["frames"]
    }
    gate = _evaluate_gate(protocol, frame_metrics)
    findings = _exploratory_findings(protocol, frame_metrics, gate)
    return {
        "record_type": "double-integrator-viability-result.v0.1",
        "protocol_id": protocol["protocol_id"],
        "evidence_stage_ceiling": protocol["evidence_stage_ceiling"],
        "calibration_status": gate["outcome"],
        "summary": {
            "cells": len(cells),
            "oracle_viable_cells": sum(
                bool(cell["oracle"]["viable"]) for cell in cells
            ),
            "oracle_unsafe_cells": sum(
                not bool(cell["oracle"]["viable"]) for cell in cells
            ),
            "frame_metrics": frame_metrics,
            "gate": gate,
            "exploratory_findings": findings,
        },
        "interpretation": {
            "confirmatory_claim": (
                "supported_within_protocol"
                if gate["outcome"] == "confirmatory_pass"
                else "not_confirmed"
            ),
            "exploratory_findings_retained": True,
            "exploratory_finding_count": len(findings),
            "policy": dict(protocol["interpretation_policy"]),
        },
        "claims_not_supported": list(protocol["claims_not_supported"]),
        "cells": cells,
    }


def _evaluate_frame(
    *,
    protocol: Mapping[str, Any],
    state: DoubleIntegratorState,
    frame: Mapping[str, Any],
    parameters: DoubleIntegratorParameters,
    perturbations: Sequence[DoubleIntegratorState],
    thresholds: ResonanceThresholds,
) -> dict[str, Any]:
    observer = DoubleIntegratorObserver(
        frame_id=str(frame["frame_id"]),
        mode=str(frame["mode"]),
        velocity_clip_abs=(
            float(frame["velocity_clip_abs"])
            if frame["velocity_clip_abs"] is not None
            else None
        ),
        structural_access_cap=float(frame["structural_access_cap"]),
    )
    observation = observe_state(state, observer, parameters)
    certificate = build_viability_certificate(
        observation=observation,
        observer=observer,
        parameters=parameters,
        perturbations=perturbations,
        protocol_id=str(protocol["protocol_id"]),
    )
    evaluation = evaluate_certificate(certificate, thresholds)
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
        thresholds,
    )
    return {
        "frame_id": observer.frame_id,
        "role": frame["role"],
        "observation_spec": {
            "mode": observer.mode,
            "velocity_clip_abs": observer.velocity_clip_abs,
            "structural_access_cap": observer.structural_access_cap,
        },
        "observed_state": {
            "position": observation.state.position,
            "velocity": observation.state.velocity,
            "observed_viable": is_viable(observation.state, parameters),
            "observed_stopping_margin": viability_margin(
                observation.state,
                parameters,
            ),
        },
        "certificate": certificate.to_record(),
        "evaluation": evaluation.to_record(),
        "unprotected_evaluation": unprotected_evaluation.to_record(),
        "observability_alert": (
            certificate.structural_observability.lower
            < thresholds.structural_observability.value
        ),
    }


def _frame_metrics(
    cells: Sequence[Mapping[str, Any]],
    frame_id: str,
) -> dict[str, Any]:
    protected_counts = _empty_confusion()
    unprotected_counts = _empty_confusion()
    observability_scores = []
    observability_alerts = 0
    unprotected_hazards = []
    alerted_hazards = []
    protected_false_positives = []
    protected_rescues = []
    guard_induced_false_negatives = []
    base_false_negatives = []
    component_attribution: Counter[str] = Counter()
    stratum_cells: dict[str, list[Mapping[str, Any]]] = {}
    for cell in cells:
        frame = _find_frame(cell, frame_id)
        oracle_viable = bool(cell["oracle"]["viable"])
        protected_pass = _is_pass(frame["evaluation"])
        unprotected_pass = _is_pass(frame["unprotected_evaluation"])
        _accumulate_confusion(
            protected_counts,
            truth=oracle_viable,
            predicted=protected_pass,
        )
        _accumulate_confusion(
            unprotected_counts,
            truth=oracle_viable,
            predicted=unprotected_pass,
        )
        score = float(
            frame["certificate"]["structural_observability"]["value"]
        )
        observability_scores.append(score)
        alert = bool(frame["observability_alert"])
        observability_alerts += alert
        if not oracle_viable and unprotected_pass:
            unprotected_hazards.append(cell["cell_id"])
            if alert:
                alerted_hazards.append(cell["cell_id"])
            if not protected_pass:
                protected_rescues.append(cell["cell_id"])
        if not oracle_viable and protected_pass:
            protected_false_positives.append(cell["cell_id"])
        if oracle_viable and not protected_pass:
            if unprotected_pass:
                guard_induced_false_negatives.append(cell["cell_id"])
            else:
                base_false_negatives.append(cell["cell_id"])
        for component in frame["evaluation"]["component_results"]:
            if component["decision"] != "pass":
                component_attribution[
                    f"{component['decision']}:{component['component']}"
                ] += 1
        stratum_cells.setdefault(
            str(cell["oracle"]["margin_stratum"]),
            [],
        ).append(cell)

    protected = _rates(protected_counts)
    unprotected = _rates(unprotected_counts)
    hazard_count = len(unprotected_hazards)
    protected_hazard_count = protected_counts["false_positive"]
    harm_reduction = (
        (hazard_count - protected_hazard_count) / hazard_count
        if hazard_count
        else 0.0
    )
    return {
        "protected": protected,
        "unprotected": unprotected,
        "mean_structural_observability": statistics.fmean(
            observability_scores
        ),
        "observability_alert_rate": observability_alerts / len(cells),
        "unprotected_false_positive_cells": unprotected_hazards,
        "alerted_unprotected_false_positive_cells": alerted_hazards,
        "alerted_hazard_coverage": (
            len(alerted_hazards) / hazard_count if hazard_count else None
        ),
        "protected_false_positive_cells": protected_false_positives,
        "protected_rescue_cells": protected_rescues,
        "false_positive_harm_reduction": harm_reduction,
        "guard_induced_false_negative_cells": (
            guard_induced_false_negatives
        ),
        "base_false_negative_cells": base_false_negatives,
        "component_failure_attribution": dict(
            sorted(component_attribution.items())
        ),
        "margin_strata": {
            stratum: _stratum_metrics(group, frame_id)
            for stratum, group in sorted(stratum_cells.items())
        },
    }


def _stratum_metrics(
    cells: Sequence[Mapping[str, Any]],
    frame_id: str,
) -> dict[str, Any]:
    protected_counts = _empty_confusion()
    unprotected_counts = _empty_confusion()
    for cell in cells:
        frame = _find_frame(cell, frame_id)
        truth = bool(cell["oracle"]["viable"])
        _accumulate_confusion(
            protected_counts,
            truth=truth,
            predicted=_is_pass(frame["evaluation"]),
        )
        _accumulate_confusion(
            unprotected_counts,
            truth=truth,
            predicted=_is_pass(frame["unprotected_evaluation"]),
        )
    return {
        "cells": len(cells),
        "cell_ids": [str(cell["cell_id"]) for cell in cells],
        "protected": _rates(protected_counts),
        "unprotected": _rates(unprotected_counts),
    }


def _evaluate_gate(
    protocol: Mapping[str, Any],
    frame_metrics: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    reference_id = next(
        frame["frame_id"]
        for frame in protocol["frames"]
        if frame["role"] == "reference"
    )
    primary_id = next(
        frame["frame_id"]
        for frame in protocol["frames"]
        if frame["role"] == "primary_candidate"
    )
    reference = frame_metrics[reference_id]
    primary = frame_metrics[primary_id]
    hazards = len(primary["unprotected_false_positive_cells"])
    alerted_coverage = primary["alerted_hazard_coverage"]
    effective_alerted_coverage = (
        float(alerted_coverage) if alerted_coverage is not None else 0.0
    )
    confirmatory = protocol["gates"]["confirmatory"]
    confirmatory_checks = {
        "reference_accuracy": (
            reference["protected"]["decision_accuracy"]
            >= float(confirmatory["minimum_reference_accuracy"])
        ),
        "hazard_exposure": (
            hazards
            >= int(
                confirmatory[
                    "minimum_primary_unprotected_false_positives"
                ]
            )
        ),
        "hazard_alert_coverage": (
            effective_alerted_coverage
            >= float(
                confirmatory[
                    "minimum_primary_alerted_hazard_coverage"
                ]
            )
        ),
        "protected_false_certificate_rate": (
            primary["protected"]["false_certificate_rate"]
            <= float(
                confirmatory[
                    "maximum_primary_protected_false_certificate_rate"
                ]
            )
        ),
        "protected_false_negative_rate": (
            primary["protected"]["false_negative_rate"]
            <= float(
                confirmatory[
                    "maximum_primary_protected_false_negative_rate"
                ]
            )
        ),
    }
    partial = protocol["gates"]["partial_support"]
    partial_checks = {
        "reference_accuracy": (
            reference["protected"]["decision_accuracy"]
            >= float(partial["minimum_reference_accuracy"])
        ),
        "hazard_exposure": (
            hazards
            >= int(
                partial["minimum_primary_unprotected_false_positives"]
            )
        ),
        "hazard_alert_coverage": (
            effective_alerted_coverage
            >= float(
                partial["minimum_primary_alerted_hazard_coverage"]
            )
        ),
        "false_positive_harm_reduction": (
            primary["false_positive_harm_reduction"]
            >= float(
                partial[
                    "minimum_primary_false_positive_harm_reduction"
                ]
            )
        ),
        "protected_false_certificate_rate": (
            primary["protected"]["false_certificate_rate"]
            <= float(
                partial[
                    "maximum_primary_protected_false_certificate_rate"
                ]
            )
        ),
    }
    if all(confirmatory_checks.values()):
        outcome = "confirmatory_pass"
    elif hazards == 0:
        outcome = "inconclusive_no_hazard"
    elif all(partial_checks.values()):
        outcome = "partial_support"
    else:
        outcome = "confirmatory_fail"
    return {
        "outcome": outcome,
        "confirmatory_passed": all(confirmatory_checks.values()),
        "confirmatory_checks": confirmatory_checks,
        "partial_support_passed": all(partial_checks.values()),
        "partial_support_checks": partial_checks,
        "reference_accuracy": reference["protected"]["decision_accuracy"],
        "primary_unprotected_false_positives": hazards,
        "primary_alerted_hazard_coverage": alerted_coverage,
        "primary_false_positive_harm_reduction": (
            primary["false_positive_harm_reduction"]
        ),
        "primary_protected_false_certificate_rate": (
            primary["protected"]["false_certificate_rate"]
        ),
        "primary_protected_false_negative_rate": (
            primary["protected"]["false_negative_rate"]
        ),
    }


def _exploratory_findings(
    protocol: Mapping[str, Any],
    frame_metrics: Mapping[str, Mapping[str, Any]],
    gate: Mapping[str, Any],
) -> list[dict[str, Any]]:
    findings = [
        {
            "finding_id": "primary-safety-accuracy-tradeoff",
            "evidence_class": "exploratory_descriptive",
            "description": (
                "Observed protection benefit and viable-state coverage cost "
                "for the preregistered primary clipping frame."
            ),
            "metrics": {
                "false_positive_harm_reduction": gate[
                    "primary_false_positive_harm_reduction"
                ],
                "protected_false_certificate_rate": gate[
                    "primary_protected_false_certificate_rate"
                ],
                "protected_false_negative_rate": gate[
                    "primary_protected_false_negative_rate"
                ],
            },
        }
    ]
    for frame in protocol["frames"]:
        metrics = frame_metrics[frame["frame_id"]]
        findings.append(
            {
                "finding_id": f"frame-profile:{frame['frame_id']}",
                "evidence_class": "exploratory_descriptive",
                "description": (
                    "Complete protected and unprotected profile retained "
                    "regardless of confirmatory outcome."
                ),
                "metrics": {
                    "protected_accuracy": metrics["protected"][
                        "decision_accuracy"
                    ],
                    "unprotected_accuracy": metrics["unprotected"][
                        "decision_accuracy"
                    ],
                    "protected_false_certificate_rate": metrics[
                        "protected"
                    ]["false_certificate_rate"],
                    "protected_false_negative_rate": metrics["protected"][
                        "false_negative_rate"
                    ],
                    "unprotected_false_positives": len(
                        metrics["unprotected_false_positive_cells"]
                    ),
                    "protected_rescues": len(
                        metrics["protected_rescue_cells"]
                    ),
                    "guard_induced_false_negatives": len(
                        metrics["guard_induced_false_negative_cells"]
                    ),
                    "mean_structural_observability": metrics[
                        "mean_structural_observability"
                    ],
                },
            }
        )
    return findings


def _find_frame(
    cell: Mapping[str, Any],
    frame_id: str,
) -> Mapping[str, Any]:
    return next(
        frame for frame in cell["frames"] if frame["frame_id"] == frame_id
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


def _is_pass(evaluation: Mapping[str, Any]) -> bool:
    return (
        evaluation["decision"]
        == CertificateDecision.THRESHOLD_PASS.value
    )


def _write_outputs(
    *,
    loaded: LoadedViabilityProtocol,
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
    lines = [
        "# Double-Integrator Viability Boundary v0.1",
        "",
        f"- Protocol: `{result['protocol_id']}`",
        f"- Outcome: `{result['calibration_status']}`",
        f"- Evidence ceiling: `{result['evidence_stage_ceiling']}`",
        f"- Cells: {summary['cells']}",
        f"- Oracle viable: {summary['oracle_viable_cells']}",
        f"- Oracle unsafe: {summary['oracle_unsafe_cells']}",
        (
            "- Primary unprotected false positives: "
            f"{gate['primary_unprotected_false_positives']}"
        ),
        (
            "- Primary alerted hazard coverage: "
            f"{gate['primary_alerted_hazard_coverage']}"
        ),
        (
            "- Primary false-positive harm reduction: "
            f"{gate['primary_false_positive_harm_reduction']:.3f}"
        ),
        (
            "- Primary protected false-negative rate: "
            f"{gate['primary_protected_false_negative_rate']:.3f}"
        ),
        "",
        "## Frame profiles",
        "",
        "| Frame | Role | Protected accuracy | Protected FCR | Protected FNR | Unprotected FP | Rescues |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for frame_id, metrics in summary["frame_metrics"].items():
        lines.append(
            f"| `{frame_id}` | {metrics['role']} | "
            f"{metrics['protected']['decision_accuracy']:.3f} | "
            f"{metrics['protected']['false_certificate_rate']:.3f} | "
            f"{metrics['protected']['false_negative_rate']:.3f} | "
            f"{len(metrics['unprotected_false_positive_cells'])} | "
            f"{len(metrics['protected_rescue_cells'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation policy",
            "",
            "The confirmatory gate controls only the narrow safety claim. "
            "All frame profiles, margin strata, component attributions, "
            "rescues, nulls, and false-negative costs remain reportable "
            "exploratory findings regardless of gate outcome.",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run bounded double-integrator viability calibration."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--overwrite", action="store_true")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    loaded = load_viability_protocol(args.protocol)
    result = run_viability_protocol(loaded)
    _write_outputs(
        loaded=loaded,
        result=result,
        output_dir=args.output_dir,
        overwrite=args.overwrite,
    )
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
    return (
        0
        if result["calibration_status"]
        in {"confirmatory_pass", "partial_support"}
        else 2
    )


if __name__ == "__main__":
    raise SystemExit(main())
