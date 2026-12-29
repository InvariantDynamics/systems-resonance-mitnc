"""Validate the execution-blocked G4 Neural Geometry shortcut preregistration.

This module inspects contracts and public prompt-set metadata only. It cannot
load a model, generate prospective records, train a shortcut, or open a held-
out split.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping, Sequence


PROTOCOL_SCHEMA_VERSION = "neural-shortcut-trial-preregistration.v0.1"
VALIDATION_SCHEMA_VERSION = "system-resonance-neural-shortcut-trial-validation.v0.1"
METRIC_ORDER = [
    "projection_shadow",
    "structural_observability",
    "local_geometry_distortion",
    "observer_metric_error",
]
PENALTY_GRID = [0.000001, 0.0001, 0.01, 1.0, 100.0]
EXPECTED_RANGES = [
    ("shortcut_training", 0, 60),
    ("shortcut_calibration", 60, 75),
    ("primary_evaluation", 75, 90),
    ("replication", 90, 100),
]
EXPECTED_ROLE_COUNTS = {
    "shortcut_training": 15,
    "shortcut_calibration": 9,
    "primary_evaluation": 6,
    "replication": 4,
}
ROSTER_FIELDS = [
    "path",
    "prompt_set_id",
    "sha256",
    "evidence_class",
    "control_of",
    "prompt_count",
]
ASSIGNMENT_FIELDS = [
    "group_id",
    "prompt_set_id",
    "assignment_sha256",
    "bucket",
    "role",
]
TOP_LEVEL_KEYS = {
    "schema_version",
    "protocol_id",
    "contract_status",
    "evidence_stage",
    "evidence_stage_ceiling",
    "claim_classification",
    "source_bindings",
    "system_boundary",
    "dataset_roster",
    "split_contract",
    "observer_and_target",
    "shortcut_family",
    "normalization_and_selection",
    "baselines_and_controls",
    "evaluation_contract",
    "cost_contract",
    "execution_boundary",
    "operations_contract",
    "finding_policy",
    "claims_not_supported",
    "stop_conditions",
}
EXECUTION_FLAGS = (
    "execution_authorized",
    "model_load_authorized",
    "split_generation_authorized",
    "shortcut_training_authorized",
    "primary_evaluation_authorized",
    "replication_authorized",
    "explicit_one_shot_primary_authorization",
)
UNRESOLVED_BINDINGS = (
    "required_clean_merged_producer_commit",
    "required_clean_merged_consumer_commit",
    "required_model_snapshot_attestation_path",
    "required_model_snapshot_attestation_sha256",
    "required_g4_runner_validation_receipt",
)


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object at {path}")
    return value


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: Any) -> str:
    encoded = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def require_exact_keys(
    value: Mapping[str, Any], expected: set[str], label: str
) -> None:
    missing = expected - set(value)
    extra = set(value) - expected
    if missing or extra:
        raise ValueError(
            f"{label} keys mismatch: missing={sorted(missing)}, "
            f"extra={sorted(extra)}"
        )


def require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    return value


def require_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{label} must be a trimmed non-empty string")
    return value


def safe_relative_path(value: Any, label: str) -> str:
    text = require_text(value, label)
    path = Path(text)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError(f"{label} must be a safe repository-relative path")
    return path.as_posix()


def _resolve_inside(root: Path, relative: str, label: str) -> Path:
    path = (root / relative).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label} escapes repository root") from error
    return path


def build_prompt_roster(
    producer_repo_root: Path,
    excluded_prompt_set_ids: set[str],
) -> list[dict[str, Any]]:
    """Build the metadata-only canonical roster without reading model data."""

    prompt_root = producer_repo_root / "protocols" / "prompt_sets"
    if not prompt_root.is_dir():
        raise ValueError(f"prompt-set directory is missing: {prompt_root}")

    rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    observed_exclusions: set[str] = set()
    for path in sorted(prompt_root.glob("*.json")):
        prompt_set = load_json(path)
        prompt_set_id = require_text(
            prompt_set.get("prompt_set_id"),
            f"{path.name} prompt_set_id",
        )
        if prompt_set_id in seen_ids:
            raise ValueError(f"duplicate prompt_set_id: {prompt_set_id}")
        seen_ids.add(prompt_set_id)
        if prompt_set_id in excluded_prompt_set_ids:
            observed_exclusions.add(prompt_set_id)
            continue

        evidence_class = require_text(
            prompt_set.get("evidence_class"),
            f"{path.name} evidence_class",
        )
        control_of = prompt_set.get("control_of")
        if control_of is not None:
            control_of = require_text(control_of, f"{path.name} control_of")
        prompts = prompt_set.get("prompts")
        if not isinstance(prompts, list) or not prompts:
            raise ValueError(f"{path.name} prompts must be a non-empty array")
        rows.append(
            {
                "path": path.relative_to(producer_repo_root).as_posix(),
                "prompt_set_id": prompt_set_id,
                "sha256": sha256_file(path),
                "evidence_class": evidence_class,
                "control_of": control_of,
                "prompt_count": len(prompts),
            }
        )

    if observed_exclusions != excluded_prompt_set_ids:
        raise ValueError(
            "G3R reserved prompt-set exclusion mismatch: "
            f"expected={sorted(excluded_prompt_set_ids)}, "
            f"observed={sorted(observed_exclusions)}"
        )
    return sorted(rows, key=lambda row: (row["prompt_set_id"], row["path"]))


def build_split_assignments(
    roster: Sequence[Mapping[str, Any]],
    *,
    split_salt: str,
) -> list[dict[str, Any]]:
    assignments: list[dict[str, Any]] = []
    for row in roster:
        prompt_set_id = require_text(row.get("prompt_set_id"), "prompt_set_id")
        group_id = f"g4_prospective__{prompt_set_id}"
        assignment_sha256 = hashlib.sha256(
            f"{split_salt}:{group_id}".encode("utf-8")
        ).hexdigest()
        bucket = int(assignment_sha256, 16) % 100
        role = next(
            role
            for role, lower, upper in EXPECTED_RANGES
            if lower <= bucket < upper
        )
        assignments.append(
            {
                "group_id": group_id,
                "prompt_set_id": prompt_set_id,
                "assignment_sha256": assignment_sha256,
                "bucket": bucket,
                "role": role,
            }
        )
    return sorted(
        assignments,
        key=lambda row: (row["prompt_set_id"], row["group_id"]),
    )


def _validate_source_bindings(
    source_bindings: Mapping[str, Any], repo_root: Path
) -> None:
    require_exact_keys(
        source_bindings,
        {"g2_query_contract", "g3r_protocol", "g3r_reference_receipt"},
        "source_bindings",
    )
    expected = {
        "g2_query_contract": ("contract_id", "pythia410m-layer12-to24-metric-query.v0.1"),
        "g3r_protocol": ("protocol_id", "pythia410m-g3r-prospective-producer-dry-run.v0.1"),
        "g3r_reference_receipt": ("receipt_id", "neural-geometry-pythia410m-g3r-dry-run.v0.1"),
    }
    for name, (id_field, expected_id) in expected.items():
        binding = require_mapping(source_bindings[name], name)
        require_exact_keys(binding, {"path", "sha256", "id"}, name)
        relative = safe_relative_path(binding["path"], f"{name} path")
        path = _resolve_inside(repo_root, relative, name)
        if not path.is_file():
            raise ValueError(f"bound source is missing: {relative}")
        observed_hash = sha256_file(path)
        if observed_hash != binding["sha256"]:
            raise ValueError(f"{name} hash drift")
        if binding["id"] != expected_id or load_json(path).get(id_field) != expected_id:
            raise ValueError(f"{name} ID mismatch")


def validate_protocol(
    protocol: Mapping[str, Any],
    *,
    protocol_path: Path,
    repo_root: Path,
    producer_repo_root: Path,
) -> dict[str, Any]:
    """Validate a frozen G4 plan while preserving its execution block."""

    require_exact_keys(protocol, TOP_LEVEL_KEYS, "G4 protocol")
    if protocol.get("schema_version") != PROTOCOL_SCHEMA_VERSION:
        raise ValueError("unsupported G4 protocol schema")
    if protocol.get("contract_status") != "preregistered_execution_blocked":
        raise ValueError("G4 contract must remain execution-blocked")
    if protocol.get("evidence_stage") != "E1" or protocol.get("evidence_stage_ceiling") != "E2":
        raise ValueError("G4 preregistration must remain E1 with an E2 ceiling")
    if protocol.get("claim_classification") != "prospective_shortcut_trial_preregistration_not_reducibility_evidence":
        raise ValueError("G4 preregistration claim classification drifted")

    _validate_source_bindings(
        require_mapping(protocol["source_bindings"], "source_bindings"),
        repo_root,
    )

    system = require_mapping(protocol["system_boundary"], "system_boundary")
    identity = (
        system.get("model_key"),
        system.get("model_id"),
        system.get("model_revision"),
        system.get("source_layer_index"),
        system.get("target_layer_index"),
        system.get("token_position"),
        system.get("hook_point"),
    )
    if identity != (
        "pythia410m",
        "EleutherAI/pythia-410m-deduped",
        "c4fc8d586d62df497f1f9b69d66d3ca419992d3e",
        12,
        24,
        "final_token",
        "residual_stream",
    ):
        raise ValueError("G4 system or observer boundary drifted")

    roster_contract = require_mapping(protocol["dataset_roster"], "dataset_roster")
    excluded = roster_contract.get("excluded_prompt_set_ids")
    if not isinstance(excluded, list) or set(excluded) != {
        "weekdays_v0",
        "weekdays_shuffled_labels_v0",
    } or len(excluded) != 2:
        raise ValueError("G3R reserved IDs must be exactly and permanently excluded")
    if roster_contract.get("canonical_row_fields") != ROSTER_FIELDS:
        raise ValueError("canonical roster fields drifted")
    if roster_contract.get("data_generation_status") != "not_started":
        raise ValueError("G4 data generation must remain not started")

    roster = build_prompt_roster(producer_repo_root.resolve(), set(excluded))
    roster_sha256 = canonical_sha256(roster)
    if len(roster) != roster_contract.get("frozen_group_count"):
        raise ValueError("prompt roster group-count drift")
    if roster_sha256 != roster_contract.get("frozen_roster_sha256"):
        raise ValueError("prompt roster content drift")

    split = require_mapping(protocol["split_contract"], "split_contract")
    if split.get("split_salt") != "systems-resonance-pythia410m-g2-v0.1":
        raise ValueError("G2 split salt drifted")
    ranges = split.get("ranges")
    if not isinstance(ranges, list) or [
        (item.get("role"), item.get("lower_inclusive"), item.get("upper_exclusive"))
        for item in ranges
        if isinstance(item, Mapping)
    ] != EXPECTED_RANGES:
        raise ValueError("G2 split ranges drifted")
    if split.get("canonical_assignment_row_fields") != ASSIGNMENT_FIELDS:
        raise ValueError("canonical assignment fields drifted")
    for flag in (
        "assignment_locked_before_model_load",
        "historical_payload_excluded",
        "g3r_groups_excluded_from_every_role",
        "primary_and_replication_unopened",
    ):
        if split.get(flag) is not True:
            raise ValueError(f"split safety flag must remain true: {flag}")

    assignments = build_split_assignments(
        roster,
        split_salt=split["split_salt"],
    )
    assignment_sha256 = canonical_sha256(assignments)
    role_counts = dict(Counter(row["role"] for row in assignments))
    if role_counts != EXPECTED_ROLE_COUNTS or split.get("expected_role_counts") != EXPECTED_ROLE_COUNTS:
        raise ValueError("frozen G4 role counts drifted")
    if assignment_sha256 != split.get("frozen_assignment_sha256"):
        raise ValueError("frozen G4 assignment digest drifted")
    primary_group_ids = [
        row["group_id"] for row in assignments if row["role"] == "primary_evaluation"
    ]
    replication_group_ids = [
        row["group_id"] for row in assignments if row["role"] == "replication"
    ]
    if primary_group_ids != split.get("primary_group_ids"):
        raise ValueError("primary group roster drifted")
    if replication_group_ids != split.get("replication_group_ids"):
        raise ValueError("replication group roster drifted")

    observer = require_mapping(protocol["observer_and_target"], "observer_and_target")
    if observer.get("metric_family_order") != METRIC_ORDER:
        raise ValueError("ordered G2 metric vector drifted")
    if (observer.get("input_dimension"), observer.get("target_dimension")) != (4, 4):
        raise ValueError("G4 input or target dimension drifted")
    if any(
        observer.get(flag) is not False
        for flag in ("hidden_state_reconstruction_claim", "formal_v1_or_domain_validity_claim")
    ) or observer.get("target_layer_or_future_statistics_in_input_forbidden") is not True:
        raise ValueError("observer claim or leakage boundary weakened")

    family = require_mapping(protocol["shortcut_family"], "shortcut_family")
    if (
        family.get("family_kind"),
        family.get("design_dimension_with_intercept"),
        family.get("output_dimension"),
        family.get("penalty_grid"),
        family.get("solver"),
    ) != ("multi_output_affine_ridge", 5, 4, PENALTY_GRID, "numpy.linalg.solve"):
        raise ValueError("frozen affine-ridge family drifted")
    if family.get("intercept_penalized") is not False or family.get("neural_network_or_mfkan_authorized") is not False:
        raise ValueError("G4 shortcut family broadened")

    selection = require_mapping(
        protocol["normalization_and_selection"],
        "normalization_and_selection",
    )
    if (
        selection.get("normalization_fit_role"),
        selection.get("selection_role"),
        selection.get("selection_metric"),
    ) != (
        "shortcut_training",
        "shortcut_calibration",
        "macro_training_iqr_normalized_rmse",
    ):
        raise ValueError("normalization or selection leakage boundary drifted")
    if selection.get("primary_or_replication_selection_forbidden") is not True or selection.get("post_evaluation_refit_forbidden") is not True:
        raise ValueError("held-out selection or refit was authorized")

    controls = require_mapping(protocol["baselines_and_controls"], "baselines_and_controls")
    require_exact_keys(
        controls,
        {"direct_replay", "training_mean", "layer12_persistence", "target_permutation", "flat_feature_ablation"},
        "baselines_and_controls",
    )
    direct = require_mapping(controls["direct_replay"], "direct_replay")
    if direct.get("required_max_absolute_replay_error") != 0.0001 or direct.get("must_pass_before_shortcut_interpretation") is not True:
        raise ValueError("direct replay baseline gate weakened")
    if require_mapping(controls["target_permutation"], "target_permutation").get("seed") != 73021:
        raise ValueError("target-permutation control drifted")
    flat_disposition = require_text(
        require_mapping(controls["flat_feature_ablation"], "flat_feature_ablation").get("required_disposition"),
        "flat-feature disposition",
    )
    if "interpretation only" not in flat_disposition or "does not erase" not in flat_disposition:
        raise ValueError("flat-feature ablation must remain interpretive-only")

    evaluation = require_mapping(protocol["evaluation_contract"], "evaluation_contract")
    if (
        evaluation.get("primary_error_metric"),
        evaluation.get("primary_tolerance"),
        evaluation.get("coverage_floor"),
        evaluation.get("primary_group_count"),
        evaluation.get("minimum_primary_groups_within_tolerance"),
    ) != ("macro_training_iqr_normalized_rmse.v0.1", 0.5, 0.8, 6, 5):
        raise ValueError("G4 metric, tolerance, or coverage gate drifted")
    if evaluation.get("continuous_group_and_component_errors_required") is not True or evaluation.get("every_group_reported") is not True:
        raise ValueError("continuous or complete result reporting was weakened")
    if evaluation.get("p_value_or_population_inference_authorized") is not False:
        raise ValueError("small exact roster cannot authorize population inference")
    primary_gate = evaluation.get("primary_candidate_reducibility_gate")
    if not isinstance(primary_gate, list) or len(primary_gate) != 5:
        raise ValueError("primary candidate gate must retain all five conditions")
    require_text(evaluation.get("predictive_shortcut_gate"), "predictive shortcut gate")
    require_text(evaluation.get("amortizable_shortcut_gate"), "amortizable shortcut gate")

    cost = require_mapping(protocol["cost_contract"], "cost_contract")
    if cost.get("primary_unit") != "flop_estimate" or cost.get("primary_amortization_query_count") != 6:
        raise ValueError("primary cost unit or amortization count drifted")
    if cost.get("training_and_calibration_target_generation_must_be_counted") is not True:
        raise ValueError("training and calibration target generation cost must be counted")
    if (
        cost.get("primary_cost_gate_feasibility")
        != "structurally_unreachable_under_v0.1_fully_burdened_six_query_accounting"
        or cost.get("minimum_training_target_generation_to_primary_baseline_ratio") != 4.0
    ):
        raise ValueError("known six-query cost-gate infeasibility must remain explicit")
    require_text(
        cost.get("required_redesign_before_execution"),
        "required cost redesign",
    )
    fixed_components = cost.get("shortcut_fixed_components")
    if not isinstance(fixed_components, list) or not any("target generation" in str(item) for item in fixed_components):
        raise ValueError("shortcut fixed cost omits target generation")
    if cost.get("dimensions") != {
        "training_groups": 15,
        "calibration_groups": 9,
        "primary_groups": 6,
        "design_dimension": 5,
        "output_dimension": 4,
        "penalty_count": 5,
    }:
        raise ValueError("G4 cost dimensions drifted")
    for flag in (
        "break_even_query_count_required",
        "sensitivity_is_non_promotional",
        "cross_unit_scalar_combination_forbidden",
    ):
        if cost.get(flag) is not True:
            raise ValueError(f"cost safeguard must remain true: {flag}")

    execution = require_mapping(protocol["execution_boundary"], "execution_boundary")
    if any(execution.get(flag) is not False for flag in EXECUTION_FLAGS):
        raise ValueError("G4 preregistration cannot authorize execution")
    if any(execution.get(field) is not None for field in UNRESOLVED_BINDINGS):
        raise ValueError("execution bindings require a new protocol version")
    blockers = execution.get("readiness_blockers")
    if not isinstance(blockers, list) or len(blockers) != 6:
        raise ValueError("all six G4 execution blockers must remain explicit")

    operations = require_mapping(protocol["operations_contract"], "operations_contract")
    for flag in (
        "offline_execution_required",
        "outside_git_output_required",
        "atomic_publish_and_no_overwrite_required",
        "raw_prompts_logits_or_hidden_states_in_telemetry_forbidden",
    ):
        if operations.get(flag) is not True:
            raise ValueError(f"operations safeguard must remain true: {flag}")
    if operations.get("resource_limit_disposition") != "operational_stop_preserve_failure_receipt_not_scientific_falsifier":
        raise ValueError("resource limits must not masquerade as scientific falsifiers")

    findings = require_mapping(protocol["finding_policy"], "finding_policy")
    required_outcomes = {
        "candidate_reducibility",
        "predictive_shortcut_only",
        "amortizable_shortcut_candidate",
        "no_observed_shortcut",
        "accuracy_limited",
        "coverage_limited",
        "cost_limited_at_primary_horizon",
        "control_equivalent",
        "persistence_equivalent",
        "baseline_invalid",
        "execution_invalid",
    }
    outcomes = findings.get("outcome_taxonomy")
    if not isinstance(outcomes, list) or set(outcomes) != required_outcomes or len(outcomes) != len(required_outcomes):
        raise ValueError("G4 finding taxonomy drifted")
    for key, value in findings.items():
        if key != "outcome_taxonomy" and value is not True:
            raise ValueError(f"finding-retention safeguard must remain true: {key}")

    return {
        "schema_version": VALIDATION_SCHEMA_VERSION,
        "valid": True,
        "protocol_id": protocol["protocol_id"],
        "protocol_sha256": sha256_file(protocol_path),
        "evidence_stage": "E1",
        "evidence_stage_ceiling": "E2",
        "roster": {
            "group_count": len(roster),
            "sha256": roster_sha256,
            "excluded_prompt_set_ids": sorted(excluded),
        },
        "split_assignment": {
            "sha256": assignment_sha256,
            "role_counts": EXPECTED_ROLE_COUNTS,
            "primary_group_ids": primary_group_ids,
            "replication_group_ids": replication_group_ids,
        },
        "shortcut_family": family["family_id"],
        "design_findings": {
            "six_query_full_cost_gate_feasibility": cost[
                "primary_cost_gate_feasibility"
            ],
            "minimum_target_generation_to_primary_baseline_ratio": cost[
                "minimum_training_target_generation_to_primary_baseline_ratio"
            ],
            "predictive_and_break_even_findings_retained": True,
        },
        "execution_authorized": False,
        "execution_readiness": "blocked",
        "readiness_blockers": list(blockers),
        "inspection_scope": {
            "prompt_contract_metadata_read": True,
            "prompt_text_used_for_analysis": False,
            "model_loaded": False,
            "model_weights_read": False,
            "activations_read": False,
            "prospective_records_generated": False,
            "shortcut_trained": False,
            "primary_or_replication_opened": False,
        },
        "claim_boundary": "valid E1 preregistration only; not a shortcut, reducibility, resonance, transfer, scaling, or allometry result",
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the execution-blocked G4 affine-ridge shortcut trial preregistration."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--producer-repo-root", type=Path, required=True)
    args = parser.parse_args(argv)

    try:
        protocol_path = args.protocol.resolve()
        repo_root = protocol_path.parents[1]
        result = validate_protocol(
            load_json(protocol_path),
            protocol_path=protocol_path,
            repo_root=repo_root,
            producer_repo_root=args.producer_repo_root.resolve(),
        )
    except (OSError, ValueError, json.JSONDecodeError) as error:
        print(
            json.dumps(
                {
                    "schema_version": VALIDATION_SCHEMA_VERSION,
                    "valid": False,
                    "execution_authorized": False,
                    "error": str(error),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 1

    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
