"""Validate the System Resonance evidence ladder and claim boundaries."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any, Mapping, Sequence


_TOP_LEVEL_KEYS = {
    "schema_version",
    "ladder_id",
    "contract_status",
    "claim_classification",
    "current_evidence_summary",
    "next_recommended_stage_id",
    "finding_policy",
    "scaling_policy",
    "stage_order",
    "stages",
}
_REALIZED_RESULTS = {
    "instrument_validated",
    "calibration_complete",
    "confirmatory_pass",
    "confirmatory_fail",
    "partial_support",
    "inconclusive_no_hazard",
    "mapping_complete",
    "negative_result",
}
_LIFECYCLE_STATES = {"completed", "planned", "blocked", "retired"}
_RESULT_STATUSES = _REALIZED_RESULTS | {"not_run"}
_EVIDENCE_STAGES = {"E0", "E1", "E2", "E3", "E4", "E5"}
_STUDY_ROLES = {
    "instrumentation",
    "calibration",
    "falsification",
    "operationalization",
    "closed_loop_validation",
    "similarity_scaling",
    "computational_scaling",
    "allometry_test",
    "system_family_transfer",
    "external_replication",
}
_CONTROL_KINDS = {
    "positive",
    "negative",
    "destructive",
    "ablation",
    "baseline",
    "sensitivity",
    "leakage",
    "holdout",
    "simulation",
}
_GATE_CLASSES = {"instrument", "exploratory", "confirmatory"}
_GATE_STATUSES = {"passed", "failed", "not_applicable", "not_run"}
_CLAIM_DISPOSITIONS = {"bounded_support", "blocked", "not_applicable"}
_SCALING_KEYS = {
    "computational_scaling_status",
    "physical_similarity_status",
    "allometry_status",
    "current_runner_work_model",
    "dimensionless_variables",
    "allometric_claim_requirements",
}


def load_experiment_ladder(path: Path) -> dict[str, Any]:
    """Load and validate a versioned experiment-ladder contract."""

    record = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record, dict):
        raise ValueError("experiment ladder must be a JSON object")
    return validate_experiment_ladder(
        record,
        repo_root=path.resolve().parents[1],
    )


def validate_experiment_ladder(
    record: Mapping[str, Any],
    *,
    repo_root: Path,
) -> dict[str, Any]:
    """Validate dependency, evidence, finding, and artifact invariants."""

    _require_exact_keys(record, _TOP_LEVEL_KEYS, "experiment ladder")
    if record["schema_version"] != "experiment-ladder.v0.1":
        raise ValueError("unsupported experiment-ladder schema")
    if record["contract_status"] != "validation_trajectory_contract":
        raise ValueError("invalid experiment-ladder contract_status")
    if (
        record["claim_classification"]
        != "research_governance_not_scientific_evidence"
    ):
        raise ValueError("experiment ladder cannot classify itself as evidence")
    _nonempty_string(record["ladder_id"], "ladder_id")
    _nonempty_string(
        record["current_evidence_summary"],
        "current_evidence_summary",
    )

    finding_policy = _mapping(record["finding_policy"], "finding_policy")
    required_finding_controls = {
        "promotion_gates_control_claim_strength_only",
        "preserve_confirmatory_partial_exploratory_null_and_negative_results",
        "allow_exploratory_followups_after_gate_failure",
        "require_failure_taxonomy",
        "require_event_and_effect_reporting",
        "forbid_retrospective_confirmatory_relabeling",
    }
    _require_exact_keys(
        finding_policy,
        required_finding_controls,
        "finding_policy",
    )
    if not all(value is True for value in finding_policy.values()):
        raise ValueError("every finding-policy safeguard must be true")

    stage_order = _string_list(record["stage_order"], "stage_order")
    if len(stage_order) != len(set(stage_order)):
        raise ValueError("stage_order contains duplicate stage IDs")
    stages = record["stages"]
    if not isinstance(stages, list) or not stages:
        raise ValueError("stages must be a non-empty list")
    if len(stages) != len(stage_order):
        raise ValueError("stage_order and stages must have equal length")

    by_id: dict[str, Mapping[str, Any]] = {}
    for expected_order, stage_value in enumerate(stages):
        stage = _mapping(stage_value, f"stages[{expected_order}]")
        stage_id = _nonempty_string(stage.get("stage_id"), "stage_id")
        if stage_id in by_id:
            raise ValueError(f"duplicate stage_id: {stage_id}")
        if stage_id != stage_order[expected_order]:
            raise ValueError(
                f"stage order mismatch at {expected_order}: {stage_id}"
            )
        if stage.get("order") != expected_order:
            raise ValueError(f"{stage_id} order must be {expected_order}")
        by_id[stage_id] = stage

    repo_root = repo_root.resolve()
    for stage_id, stage in by_id.items():
        _validate_stage(stage_id, stage, by_id, repo_root)

    next_stage_id = _nonempty_string(
        record["next_recommended_stage_id"],
        "next_recommended_stage_id",
    )
    if next_stage_id not in by_id:
        raise ValueError("next_recommended_stage_id is not in the ladder")
    next_stage = by_id[next_stage_id]
    if next_stage["lifecycle_state"] != "planned":
        raise ValueError("next recommended stage must be planned")
    unmet_dependencies = [
        dependency
        for dependency in next_stage["depends_on"]
        if by_id[dependency]["result_status"] not in _REALIZED_RESULTS
    ]
    if unmet_dependencies:
        raise ValueError(
            "next recommended stage has unmet dependencies: "
            f"{unmet_dependencies}"
        )

    scaling = _mapping(record["scaling_policy"], "scaling_policy")
    _require_exact_keys(scaling, _SCALING_KEYS, "scaling_policy")
    if scaling.get("computational_scaling_status") not in {
        "not_tested",
        "current_runner_only",
        "multi_system_validated",
    }:
        raise ValueError("invalid computational_scaling_status")
    if scaling.get("allometry_status") != "not_tested":
        raise ValueError(
            "v0.1 ladder must preserve the current not-tested allometry status"
        )
    if scaling.get("physical_similarity_status") != "not_tested":
        raise ValueError(
            "v0.1 ladder must preserve the current not-tested similarity status"
        )
    _nonempty_string(
        scaling.get("current_runner_work_model"),
        "current_runner_work_model",
    )
    _string_list(
        scaling.get("allometric_claim_requirements"),
        "allometric_claim_requirements",
    )
    dimensionless = _mapping(
        scaling.get("dimensionless_variables"),
        "dimensionless_variables",
    )
    required_dimensionless = {
        "position",
        "velocity",
        "time",
        "sensor_clip",
        "viable_phase_space_area",
    }
    missing_dimensionless = required_dimensionless - set(dimensionless)
    if missing_dimensionless:
        raise ValueError(
            "scaling policy is missing dimensionless variables: "
            f"{sorted(missing_dimensionless)}"
        )
    allometry_stages = [
        stage_id
        for stage_id, stage in by_id.items()
        if stage["study_role"] == "allometry_test"
    ]
    if len(allometry_stages) != 1:
        raise ValueError("ladder must declare exactly one allometry test stage")

    lifecycle_counts = Counter(
        str(stage["lifecycle_state"]) for stage in stages
    )
    result_counts = Counter(str(stage["result_status"]) for stage in stages)
    supported_claims = [
        str(stage["promotion_gate"]["supported_claim"])
        for stage in stages
        if stage["promotion_gate"]["claim_disposition"]
        == "bounded_support"
    ]
    return {
        "record_type": "experiment-ladder-validation.v0.1",
        "ladder_id": record["ladder_id"],
        "valid": True,
        "stage_count": len(stages),
        "lifecycle_counts": dict(sorted(lifecycle_counts.items())),
        "result_counts": dict(sorted(result_counts.items())),
        "bounded_supported_claim_count": len(supported_claims),
        "bounded_supported_claims": supported_claims,
        "next_recommended_stage_id": next_stage_id,
        "next_recommended_stage_title": next_stage["title"],
        "scale_status": {
            "computational": scaling["computational_scaling_status"],
            "physical_similarity": scaling["physical_similarity_status"],
            "allometry": scaling["allometry_status"],
        },
        "finding_policy_valid": True,
    }


def _validate_stage(
    stage_id: str,
    stage: Mapping[str, Any],
    by_id: Mapping[str, Mapping[str, Any]],
    repo_root: Path,
) -> None:
    required = {
        "stage_id",
        "title",
        "program_slice",
        "order",
        "lifecycle_state",
        "result_status",
        "evidence_stage_ceiling",
        "study_role",
        "question",
        "depends_on",
        "artifact_refs",
        "validation_commands",
        "split_roles",
        "controls",
        "falsifiers",
        "retained_findings",
        "promotion_gate",
        "claims_not_supported",
        "stop_or_revise",
    }
    _require_exact_keys(stage, required, stage_id)
    for field in (
        "title",
        "program_slice",
        "evidence_stage_ceiling",
        "study_role",
        "question",
    ):
        _nonempty_string(stage[field], f"{stage_id}.{field}")

    lifecycle = _allowed_value(
        stage["lifecycle_state"],
        _LIFECYCLE_STATES,
        f"{stage_id}.lifecycle_state",
    )
    result_status = _allowed_value(
        stage["result_status"],
        _RESULT_STATUSES,
        f"{stage_id}.result_status",
    )
    _allowed_value(
        stage["evidence_stage_ceiling"],
        _EVIDENCE_STAGES,
        f"{stage_id}.evidence_stage_ceiling",
    )
    _allowed_value(
        stage["study_role"],
        _STUDY_ROLES,
        f"{stage_id}.study_role",
    )
    if lifecycle == "planned" and result_status != "not_run":
        raise ValueError(f"{stage_id} planned stage must be not_run")
    if lifecycle == "completed" and result_status == "not_run":
        raise ValueError(f"{stage_id} completed stage cannot be not_run")

    dependencies = _string_list(
        stage["depends_on"],
        f"{stage_id}.depends_on",
        allow_empty=True,
    )
    for dependency in dependencies:
        if dependency not in by_id:
            raise ValueError(f"{stage_id} has unknown dependency {dependency}")
        if int(by_id[dependency]["order"]) >= int(stage["order"]):
            raise ValueError(
                f"{stage_id} dependency {dependency} must be earlier"
            )

    artifact_refs = _string_list(
        stage["artifact_refs"],
        f"{stage_id}.artifact_refs",
        allow_empty=True,
    )
    validation_commands = _string_list(
        stage["validation_commands"],
        f"{stage_id}.validation_commands",
        allow_empty=True,
    )
    if lifecycle == "completed" and not artifact_refs:
        raise ValueError(f"{stage_id} completed stage needs artifact refs")
    if lifecycle == "completed" and not validation_commands:
        raise ValueError(
            f"{stage_id} completed stage needs validation commands"
        )
    for relative_path in artifact_refs:
        artifact_path = (repo_root / relative_path).resolve()
        try:
            artifact_path.relative_to(repo_root)
        except ValueError as error:
            raise ValueError(
                f"{stage_id} artifact escapes repository: {relative_path}"
            ) from error
        if lifecycle == "completed":
            if not artifact_path.exists():
                raise ValueError(
                    f"{stage_id} artifact does not exist: {relative_path}"
                )

    for list_field in (
        "split_roles",
        "falsifiers",
        "retained_findings",
        "claims_not_supported",
        "stop_or_revise",
    ):
        _string_list(stage[list_field], f"{stage_id}.{list_field}")

    controls = stage["controls"]
    if not isinstance(controls, list) or not controls:
        raise ValueError(f"{stage_id}.controls must be non-empty")
    control_ids = []
    for index, control_value in enumerate(controls):
        control = _mapping(
            control_value,
            f"{stage_id}.controls[{index}]",
        )
        _require_exact_keys(
            control,
            {"control_id", "kind", "description"},
            f"{stage_id}.controls[{index}]",
        )
        control_ids.append(
            _nonempty_string(
                control["control_id"],
                f"{stage_id}.control_id",
            )
        )
        _nonempty_string(
            control["description"],
            f"{stage_id}.control.description",
        )
        _allowed_value(
            control["kind"],
            _CONTROL_KINDS,
            f"{stage_id}.control.kind",
        )
    if len(control_ids) != len(set(control_ids)):
        raise ValueError(f"{stage_id} contains duplicate control IDs")

    gate = _mapping(stage["promotion_gate"], f"{stage_id}.promotion_gate")
    _require_exact_keys(
        gate,
        {
            "gate_class",
            "status",
            "claim_disposition",
            "supported_claim",
            "pass_conditions",
        },
        f"{stage_id}.promotion_gate",
    )
    _string_list(
        gate["pass_conditions"],
        f"{stage_id}.promotion_gate.pass_conditions",
    )
    claim_disposition = gate["claim_disposition"]
    gate_status = gate["status"]
    supported_claim = gate["supported_claim"]
    _allowed_value(
        gate["gate_class"],
        _GATE_CLASSES,
        f"{stage_id}.promotion_gate.gate_class",
    )
    _allowed_value(
        gate_status,
        _GATE_STATUSES,
        f"{stage_id}.promotion_gate.status",
    )
    _allowed_value(
        claim_disposition,
        _CLAIM_DISPOSITIONS,
        f"{stage_id}.promotion_gate.claim_disposition",
    )
    if not isinstance(supported_claim, str):
        raise ValueError(
            f"{stage_id}.promotion_gate.supported_claim must be a string"
        )
    if claim_disposition == "bounded_support":
        _nonempty_string(
            supported_claim,
            f"{stage_id}.promotion_gate.supported_claim",
        )
        if gate_status != "passed":
            raise ValueError(
                f"{stage_id} bounded support requires a passed gate"
            )
    elif supported_claim:
        raise ValueError(
            f"{stage_id} cannot name a supported claim when claim is blocked"
        )
    if gate_status in {"failed", "not_run"} and (
        claim_disposition != "blocked"
    ):
        raise ValueError(
            f"{stage_id} failed or unrun gate must block its claim"
        )
    if result_status == "confirmatory_pass" and (
        gate["gate_class"] != "confirmatory"
        or gate_status != "passed"
        or claim_disposition != "bounded_support"
    ):
        raise ValueError(
            f"{stage_id} confirmatory_pass lacks a passed confirmatory gate"
        )


def _require_exact_keys(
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


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    return value


def _nonempty_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")
    return value


def _allowed_value(value: Any, allowed: set[str], label: str) -> str:
    result = _nonempty_string(value, label)
    if result not in allowed:
        raise ValueError(
            f"{label} must be one of {sorted(allowed)}, got {result!r}"
        )
    return result


def _string_list(
    value: Any,
    label: str,
    *,
    allow_empty: bool = False,
) -> list[str]:
    if not isinstance(value, list):
        raise ValueError(f"{label} must be a list")
    if not value and not allow_empty:
        raise ValueError(f"{label} must be non-empty")
    result = []
    for index, item in enumerate(value):
        result.append(_nonempty_string(item, f"{label}[{index}]"))
    if len(result) != len(set(result)):
        raise ValueError(f"{label} contains duplicates")
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the System Resonance experiment ladder.",
    )
    parser.add_argument("--ladder", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    summary = load_experiment_ladder(args.ladder)
    rendered = json.dumps(summary, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
