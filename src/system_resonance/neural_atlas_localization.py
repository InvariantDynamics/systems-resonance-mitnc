"""Validate the non-executing G5 fixed-map localization preregistration."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
from typing import Any, Mapping, Sequence

from system_resonance.neural_g4_execution import (
    canonical_sha256,
    load_json,
    sha256_file,
)


SCHEMA_VERSION = "neural-reducibility-localization-preregistration.v0.2"
PROTOCOL_ID = "pythia410m-g5-fixed-map-localization-preregistration.v0.2"
TOP_LEVEL_KEYS = {
    "schema_version",
    "protocol_id",
    "contract_status",
    "evidence_stage",
    "evidence_stage_ceiling",
    "research_question",
    "prerequisite_bindings",
    "frozen_shortcut",
    "measurement_design",
    "evaluation_policy",
    "cost_policy",
    "producer_capability_audit",
    "finding_policy",
    "authorization",
    "promotion_gate",
    "claims_not_supported",
    "stop_condition",
}
AUTHORIZATION_KEYS = {
    "model_load_authorized",
    "record_generation_authorized",
    "shortcut_refit_authorized",
    "localization_measurement_authorized",
    "boundary_primary_authorized",
    "replication_authorized",
    "upstream_repository_mutation_authorized",
    "atlas_admission_authorized",
    "resonance_episode_evaluation_authorized",
    "product_promotion_authorized",
}
EXPECTED_FINAL_TOKEN_CELLS = [
    {
        "cell_id": "fixed-gap-12__layer04-to16",
        "axis_id": "layer_position_fixed_gap_12",
        "source_layer_index": 4,
        "target_layer_index": 16,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
        "horizon": 12,
    },
    {
        "cell_id": "fixed-gap-12__layer06-to18",
        "axis_id": "layer_position_fixed_gap_12",
        "source_layer_index": 6,
        "target_layer_index": 18,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
        "horizon": 12,
    },
    {
        "cell_id": "fixed-gap-12__layer08-to20",
        "axis_id": "layer_position_fixed_gap_12",
        "source_layer_index": 8,
        "target_layer_index": 20,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
        "horizon": 12,
    },
    {
        "cell_id": "fixed-gap-12__layer10-to22",
        "axis_id": "layer_position_fixed_gap_12",
        "source_layer_index": 10,
        "target_layer_index": 22,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
        "horizon": 12,
    },
    {
        "cell_id": "fixed-target-24__layer08-to24",
        "axis_id": "horizon_fixed_target_layer_24",
        "source_layer_index": 8,
        "target_layer_index": 24,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
        "horizon": 16,
    },
    {
        "cell_id": "fixed-target-24__layer10-to24",
        "axis_id": "horizon_fixed_target_layer_24",
        "source_layer_index": 10,
        "target_layer_index": 24,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
        "horizon": 14,
    },
    {
        "cell_id": "fixed-target-24__layer14-to24",
        "axis_id": "horizon_fixed_target_layer_24",
        "source_layer_index": 14,
        "target_layer_index": 24,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
        "horizon": 10,
    },
    {
        "cell_id": "fixed-target-24__layer16-to24",
        "axis_id": "horizon_fixed_target_layer_24",
        "source_layer_index": 16,
        "target_layer_index": 24,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
        "horizon": 8,
    },
]
EXPECTED_OBSERVER_ABLATION = {
    "cell_id": "observer-ablation__layer12-penultimate-to24-final",
    "axis_id": "observer_frame_ablation",
    "source_layer_index": 12,
    "target_layer_index": 24,
    "source_token_position": "penultimate_token",
    "target_token_position": "final_token",
    "horizon": 12,
    "atlas_scope_expansion_eligible": False,
}
EXPECTED_PRODUCER_CAPABILITIES = {
    "all_hidden_layers_available_in_forward_pass": "present_not_persisted",
    "frozen_prompt_loader_and_metric_vector": "present",
    "generic_layer_pair_record_generation": "missing",
    "generic_direct_replay_with_terminal_norm_rule": "missing",
    "penultimate_source_token_frame": "missing",
    "cell_specific_cost_accounting": "missing",
    "g5_atomic_package_and_independent_replay": "missing",
}


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be non-empty text")
    return value


def _require_exact_keys(
    value: Mapping[str, Any], expected: set[str], label: str
) -> None:
    missing = expected - set(value)
    extra = set(value) - expected
    if missing or extra:
        raise ValueError(
            f"{label} keys mismatch; missing={sorted(missing)}, "
            f"extra={sorted(extra)}"
        )


def _sha256(value: Any, label: str) -> str:
    result = _text(value, label)
    if len(result) != 64 or any(
        character not in "0123456789abcdef" for character in result
    ):
        raise ValueError(f"{label} must be a lowercase SHA-256 digest")
    return result


def _commit(value: Any, label: str) -> str:
    result = _text(value, label)
    if len(result) != 40 or any(
        character not in "0123456789abcdef" for character in result
    ):
        raise ValueError(f"{label} must be a full lowercase Git commit")
    return result


def _verify_local_binding(root: Path, binding: Mapping[str, Any], label: str) -> None:
    _require_exact_keys(binding, {"path", "sha256"}, label)
    relative = Path(_text(binding["path"], f"{label}.path"))
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"{label}.path must be repository-relative")
    path = (root / relative).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label}.path escapes repository root") from error
    if not path.is_file() or sha256_file(path) != _sha256(
        binding["sha256"], f"{label}.sha256"
    ):
        raise ValueError(f"{label} hash drifted")


def _git_bytes(repo_root: Path, revision: str, relative: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"{revision}:{relative}"],
        cwd=repo_root,
        check=True,
        capture_output=True,
    ).stdout


def validate_protocol_structure(
    protocol: Mapping[str, Any],
    *,
    primary_result: Mapping[str, Any],
    assignment_lock: Mapping[str, Any],
) -> dict[str, Any]:
    _require_exact_keys(protocol, TOP_LEVEL_KEYS, "protocol")
    if (
        protocol.get("schema_version") != SCHEMA_VERSION
        or protocol.get("protocol_id") != PROTOCOL_ID
        or protocol.get("contract_status")
        != "design_frozen_execution_blocked_pending_producer_and_authorization"
        or protocol.get("evidence_stage") != "E1"
        or protocol.get("evidence_stage_ceiling") != "E2"
    ):
        raise ValueError("unsupported G5 localization preregistration identity")
    _text(protocol.get("research_question"), "research_question")

    bindings = _mapping(protocol.get("prerequisite_bindings"), "bindings")
    _require_exact_keys(
        bindings,
        {
            "g5_readiness",
            "g4_primary_result",
            "g4_assignment_lock",
            "producer",
            "model_snapshot",
        },
        "bindings",
    )
    producer = _mapping(bindings["producer"], "producer binding")
    _require_exact_keys(
        producer,
        {"repository", "source_revision", "required_reference", "artifacts"},
        "producer binding",
    )
    _commit(producer["source_revision"], "producer.source_revision")
    artifacts = producer["artifacts"]
    if not isinstance(artifacts, list) or len(artifacts) != 3:
        raise ValueError("producer binding must contain exactly three artifacts")
    roles: set[str] = set()
    for artifact in artifacts:
        item = _mapping(artifact, "producer artifact")
        _require_exact_keys(item, {"role", "path", "sha256"}, "producer artifact")
        roles.add(_text(item["role"], "producer artifact role"))
        _text(item["path"], "producer artifact path")
        _sha256(item["sha256"], "producer artifact sha256")
    if roles != {"g4_runner", "generic_metric_source", "prompt_loader"}:
        raise ValueError("producer artifact roles drifted")

    shortcut = _mapping(protocol.get("frozen_shortcut"), "frozen_shortcut")
    _require_exact_keys(
        shortcut,
        {
            "source_trial_id",
            "candidate_cell",
            "metric_family_order",
            "selected_penalty",
            "coefficient_matrix_sha256",
            "normalization_sha256",
            "transfer_mode",
            "refit_or_reselection_permitted",
            "normalizer_refit_permitted",
            "algorithm",
        },
        "frozen_shortcut",
    )
    if shortcut["candidate_cell"] != {
        "source_layer_index": 12,
        "target_layer_index": 24,
        "source_token_position": "final_token",
        "target_token_position": "final_token",
    }:
        raise ValueError("G4 candidate cell drifted")
    expected_metric_order = [
        "projection_shadow",
        "structural_observability",
        "local_geometry_distortion",
        "observer_metric_error",
    ]
    if shortcut["metric_family_order"] != expected_metric_order:
        raise ValueError("metric-family order drifted")
    candidate = _mapping(primary_result.get("candidate"), "G4 candidate")
    if (
        shortcut["selected_penalty"] != candidate.get("selected_penalty")
        or shortcut["coefficient_matrix_sha256"]
        != canonical_sha256(candidate.get("selected_coefficients"))
        or shortcut["normalization_sha256"]
        != canonical_sha256(primary_result.get("normalization"))
    ):
        raise ValueError("frozen G4 map or normalizer drifted")
    if (
        shortcut["transfer_mode"] != "frozen_g4_map_without_refit"
        or shortcut["refit_or_reselection_permitted"] is not False
        or shortcut["normalizer_refit_permitted"] is not False
    ):
        raise ValueError("G5 must remain a fixed-map transfer question")

    design = _mapping(protocol.get("measurement_design"), "measurement_design")
    _require_exact_keys(
        design,
        {
            "candidate_anchor",
            "final_token_neighbor_cells",
            "observer_ablation_cell",
            "measurement_cell_count",
            "prompt_roster",
            "prompt_strata",
            "observation_count",
            "raw_state_persistence",
            "new_prompt_generalization_claim",
        },
        "measurement_design",
    )
    if design["candidate_anchor"] != {
        "source": "retained_g4_result_not_regenerated",
        "source_layer_index": 12,
        "target_layer_index": 24,
    }:
        raise ValueError("candidate anchor must reuse, not regenerate, G4")
    if design["final_token_neighbor_cells"] != EXPECTED_FINAL_TOKEN_CELLS:
        raise ValueError("the eight final-token localization cells drifted")
    if design["observer_ablation_cell"] != EXPECTED_OBSERVER_ABLATION:
        raise ValueError("observer ablation cell drifted")
    if design["measurement_cell_count"] != 9 or design["observation_count"] != 270:
        raise ValueError("G5 measurement count drifted")
    if design["raw_state_persistence"] is not False:
        raise ValueError("raw hidden-state persistence must remain forbidden")
    if design["new_prompt_generalization_claim"] is not False:
        raise ValueError("the reused prompt roster cannot support a fresh prompt claim")

    assignments = assignment_lock.get("assignments")
    if not isinstance(assignments, list):
        raise ValueError("G4 assignment lock is invalid")
    opened = [row for row in assignments if row.get("role") != "replication"]
    sealed = [row for row in assignments if row.get("role") == "replication"]
    roster = _mapping(design["prompt_roster"], "prompt_roster")
    _require_exact_keys(
        roster,
        {
            "source",
            "opened_group_count",
            "inherited_role_counts",
            "opened_assignments_sha256",
            "sealed_replication_group_count",
            "sealed_replication_assignments_sha256",
            "replication_opened",
            "claim_scope",
        },
        "prompt_roster",
    )
    expected_counts = dict(Counter(row.get("role") for row in opened))
    if (
        roster["opened_group_count"] != 30
        or roster["inherited_role_counts"] != expected_counts
        or roster["opened_assignments_sha256"] != canonical_sha256(opened)
        or roster["sealed_replication_group_count"] != 4
        or roster["sealed_replication_assignments_sha256"]
        != canonical_sha256(sealed)
        or roster["replication_opened"] is not False
    ):
        raise ValueError("G4 opened or sealed roster boundary drifted")

    policy = _mapping(protocol.get("evaluation_policy"), "evaluation_policy")
    _require_exact_keys(
        policy,
        {
            "claim_bearing_role",
            "claim_bearing_group_count_per_cell",
            "normalized_error_metric",
            "macro_error_tolerance",
            "minimum_groups_within_tolerance",
            "direct_replay_fidelity_tolerance",
            "required_controls",
            "cell_classification",
            "multiple_cell_rule",
            "sampling_inference",
        },
        "evaluation_policy",
    )
    if (
        policy["claim_bearing_role"] != "inherited_g4_primary_evaluation"
        or policy["claim_bearing_group_count_per_cell"] != 6
        or policy["normalized_error_metric"]
        != "g4_training_iqr_normalized_rmse.v0.1"
        or policy["macro_error_tolerance"] != 0.5
        or policy["minimum_groups_within_tolerance"] != 5
        or policy["direct_replay_fidelity_tolerance"] != 0.0001
        or policy["sampling_inference"] != "none_exact_finite_roster_claim_only"
    ):
        raise ValueError("G5 cell gate drifted from the frozen finite-roster design")
    controls = policy["required_controls"]
    if controls != [
        "same_cell_source_persistence",
        "frozen_g4_training_mean",
        "deterministic_target_permutation_seed_73021",
        "frozen_g4_flat_feature_ablation",
    ]:
        raise ValueError("G5 control family drifted")
    if policy["multiple_cell_rule"] != {
        "all_cells_must_pass": False,
        "each_cell_classified_independently": True,
        "scope_expands_only_to_individually_passing_final_token_cells": True,
        "observer_ablation_never_expands_atlas_scope": True,
        "familywise_null_required": False,
    }:
        raise ValueError("multiple-cell finding rule drifted")

    cost = _mapping(protocol.get("cost_policy"), "cost_policy")
    if (
        cost.get("primary_unit") != "flop_estimate"
        or cost.get("profile_id")
        != "cell_specific_fully_burdened_recurring_60"
        or cost.get("query_count") != 60
        or cost.get("cell_specific_replay_block_count_required") is not True
        or cost.get("terminal_layer_norm_counted_only_for_target_24") is not True
        or cost.get("wall_time_memory_io_energy_financial_reported_separately")
        is not True
        or cost.get("profile_blending_forbidden") is not True
    ):
        raise ValueError("G5 cost policy drifted")

    audit = _mapping(
        protocol.get("producer_capability_audit"), "producer_capability_audit"
    )
    if (
        audit.get("audited_revision") != producer["source_revision"]
        or audit.get("capabilities") != EXPECTED_PRODUCER_CAPABILITIES
        or audit.get("execution_ready") is not False
        or audit.get("producer_change_required") is not True
    ):
        raise ValueError("producer capability audit drifted")
    missing = audit.get("required_before_execution")
    if not isinstance(missing, list) or len(missing) != 5:
        raise ValueError("producer repair list must contain five frozen requirements")

    finding_policy = _mapping(protocol.get("finding_policy"), "finding_policy")
    if not finding_policy or any(value is not True for value in finding_policy.values()):
        raise ValueError("every G5 finding-retention rule must remain enabled")

    authorization = _mapping(protocol.get("authorization"), "authorization")
    _require_exact_keys(authorization, AUTHORIZATION_KEYS, "authorization")
    if any(value is not False for value in authorization.values()):
        raise ValueError("the v0.2 preregistration cannot authorize execution")

    gate = _mapping(protocol.get("promotion_gate"), "promotion_gate")
    if (
        gate.get("g5_scientific_gate_status") != "not_run"
        or gate.get("claim_disposition") != "blocked"
        or gate.get("execution_ready") is not False
        or gate.get("current_candidate_retained") is not True
        or gate.get("replication_opened") is not False
    ):
        raise ValueError("G5 promotion gate must remain blocked")
    claims = protocol.get("claims_not_supported")
    if not isinstance(claims, list) or len(claims) < 7:
        raise ValueError("G5 claim exclusions are incomplete")
    stop = _mapping(protocol.get("stop_condition"), "stop_condition")
    if (
        stop.get("current_slice_complete_when")
        != "The fixed-map question, exact cells, inherited opened roster, sealed replication roster, cell gate, cost policy, producer gaps, finding policy, and fail-closed validator are reviewable without model access."
        or stop.get("next_authorized_action")
        != "implement_and_review_a_g5_producer_runner_without_loading_the_model"
        or stop.get("new_execution_protocol_version_required") is not True
        or stop.get("explicit_one_shot_authorization_required") is not True
    ):
        raise ValueError("G5 stop boundary drifted")

    return {
        "valid": True,
        "evidence_stage": "E1",
        "execution_ready": False,
        "model_access_authorized": False,
        "fixed_map_only": True,
        "measurement_cell_count": 9,
        "opened_prompt_groups": 30,
        "planned_observations": 270,
        "replication_opened": False,
        "next_action": stop["next_authorized_action"],
    }


def validate_preregistration(
    *, protocol_path: Path, repo_root: Path, producer_repo_root: Path
) -> dict[str, Any]:
    protocol = load_json(protocol_path)
    bindings = _mapping(protocol.get("prerequisite_bindings"), "bindings")
    for key in ("g5_readiness", "g4_primary_result", "g4_assignment_lock"):
        _verify_local_binding(
            repo_root,
            _mapping(bindings.get(key), key),
            key,
        )
    primary = load_json(repo_root / bindings["g4_primary_result"]["path"])
    assignment = load_json(repo_root / bindings["g4_assignment_lock"]["path"])
    summary = validate_protocol_structure(
        protocol,
        primary_result=primary,
        assignment_lock=assignment,
    )

    producer = _mapping(bindings["producer"], "producer")
    revision = _commit(producer["source_revision"], "producer.source_revision")
    observed_commit = subprocess.run(
        ["git", "rev-parse", revision],
        cwd=producer_repo_root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if observed_commit != revision:
        raise ValueError("producer source revision is unavailable")
    reference = _text(producer["required_reference"], "producer.required_reference")
    reachable = subprocess.run(
        ["git", "merge-base", "--is-ancestor", revision, reference],
        cwd=producer_repo_root,
        check=False,
        capture_output=True,
        text=True,
    )
    if reachable.returncode != 0:
        raise ValueError(
            f"producer source revision is not reachable from {reference}"
        )
    for artifact in producer["artifacts"]:
        relative = _text(artifact["path"], "producer artifact path")
        observed = hashlib.sha256(
            _git_bytes(producer_repo_root, revision, relative)
        ).hexdigest()
        if observed != _sha256(artifact["sha256"], "producer artifact sha256"):
            raise ValueError(f"producer source hash drifted: {artifact['role']}")
    summary["producer_source_revision"] = revision
    summary["producer_required_reference"] = reference
    summary["producer_source_verified"] = True
    return summary


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Validate the non-executing G5 fixed-map localization preregistration."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--producer-repo-root", type=Path, required=True)
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    summary = validate_preregistration(
        protocol_path=args.protocol.resolve(),
        repo_root=args.repo_root.resolve(),
        producer_repo_root=args.producer_repo_root.resolve(),
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
