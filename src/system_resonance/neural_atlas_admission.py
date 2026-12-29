"""Validate the non-executing G5 reducibility-atlas admission-readiness slice."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
from typing import Any, Mapping, Sequence

from system_resonance.neural_g4_execution import (
    load_json,
    sha256_file,
    validate_execution_package,
)


SCHEMA_VERSION = "neural-reducibility-atlas-admission.v0.1"
PROTOCOL_ID = "pythia410m-g5-atlas-admission-readiness.v0.1"
ATLAS_SCHEMA_ID = (
    "https://structural-observability.local/schema/"
    "reducibility-atlas-entry.v0.1.json"
)
ATLAS_ENTRY_KEYS = {
    "entry_id",
    "trial_id",
    "system_id",
    "frame_id",
    "query_id",
    "region_spec",
    "horizon",
    "tolerance",
    "error_metric",
    "cost_unit",
    "shortcut_gain_log",
    "coverage",
    "claim_status",
    "validity_scope",
    "evidence_artifact",
}
TOP_LEVEL_KEYS = {
    "schema_version",
    "protocol_id",
    "contract_status",
    "evidence_stage",
    "evidence_stage_ceiling",
    "boundary",
    "source_bindings",
    "candidate_entry_proposal",
    "localization_design",
    "finding_policy",
    "authorization",
    "promotion_gate",
    "claims_not_supported",
    "stop_condition",
}
SYSTEM_ARTIFACT_ROLES = {
    "g4_reference",
    "g4_execution_protocol",
    "g4_package_manifest",
    "g4_primary_result",
    "g4_cost_ledger",
    "g4_group_records",
    "g4_split_lock",
}
UPSTREAM_SOURCE_ROLES = {
    "canonical_atlas_entry_schema",
    "formal_reducibility_specification",
    "typed_reducibility_implementation",
}
AUTHORIZATION_KEYS = {
    "model_load_authorized",
    "record_generation_authorized",
    "shortcut_refit_authorized",
    "localization_calibration_authorized",
    "boundary_primary_authorized",
    "replication_authorized",
    "upstream_repository_mutation_authorized",
    "atlas_admission_authorized",
    "resonance_episode_evaluation_authorized",
    "product_promotion_authorized",
}
FINDING_POLICY_KEYS = {
    "promotion_gate_controls_claim_strength_only",
    "exploratory_maps_retained_after_gate_failure",
    "partial_null_negative_and_uncertain_findings_retained",
    "continuous_effect_and_cost_reporting_required",
    "candidate_exact_scope_not_erased_by_localization_failure",
    "posthoc_confirmatory_relabeling_forbidden",
}
REGION_SPEC_KEYS = {
    "model_revision",
    "source_layer_index",
    "target_layer_index",
    "token_position",
    "hook_point",
    "aggregation",
    "metric_family_order",
    "roster_sha256",
    "assignment_sha256",
    "primary_group_count",
    "replication_opened",
    "resource_profile_id",
}
BOUNDARY_KEYS = {
    "system_id",
    "model_id",
    "model_revision",
    "candidate_frame_id",
    "query_id",
    "candidate_region",
    "resource_profile_id",
    "scope_statement",
}
CANDIDATE_REGION_KEYS = {
    "source_layer_index",
    "target_layer_index",
    "token_position",
    "hook_point",
    "metric_family_order",
}
ADMISSION_RULE_KEYS = {
    "exact_g4_candidate_retained_on_localization_failure",
    "continuous_cell_results_required",
    "negative_and_uncertain_boundaries_required",
    "candidate_scope_expansion_requires_passed_cells",
    "supported_status_requires_separately_authorized_replication",
    "single_cell_candidate_allowed",
    "global_irreducibility_from_neighbor_failure_forbidden",
}
PROMOTION_GATE_KEYS = {
    "g5_scientific_gate_status",
    "claim_disposition",
    "candidate_entry_is_proposal_only",
    "upstream_admission_required",
    "localization_boundary_report_required",
    "new_source_binding_version_required_before_g6",
}
STOP_CONDITION_KEYS = {
    "current_slice_complete_when",
    "next_authorized_action",
    "new_execution_protocol_required",
    "explicit_authorization_required",
    "replication_remains_unopened",
}
METRIC_FAMILY_ORDER = [
    "projection_shadow",
    "structural_observability",
    "local_geometry_distortion",
    "observer_metric_error",
]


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


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    return value


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be non-empty text")
    return value


def _integer(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} must be an integer")
    return value


def _number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{label} must be finite")
    return result


def _text_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{label} must be a non-empty list")
    result = [_text(item, f"{label}[{index}]") for index, item in enumerate(value)]
    if len(result) != len(set(result)):
        raise ValueError(f"{label} must not contain duplicates")
    return result


def _sha256(value: Any, label: str) -> str:
    result = _text(value, label)
    if len(result) != 64 or any(character not in "0123456789abcdef" for character in result):
        raise ValueError(f"{label} must be a lowercase SHA-256 digest")
    return result


def _commit(value: Any, label: str) -> str:
    result = _text(value, label)
    if len(result) != 40 or any(character not in "0123456789abcdef" for character in result):
        raise ValueError(f"{label} must be a full lowercase Git commit")
    return result


def _inside(root: Path, relative: Any, label: str) -> Path:
    value = Path(_text(relative, f"{label}.path"))
    if value.is_absolute() or ".." in value.parts:
        raise ValueError(f"{label} path must be repository-relative")
    resolved = (root / value).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label} path escapes repository root") from error
    return resolved


def _git_bytes(repo_root: Path, revision: str, relative: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"{revision}:{relative}"],
        cwd=repo_root,
        check=True,
        capture_output=True,
    ).stdout


def _git_text(repo_root: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", *arguments],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _sha256_bytes(value: bytes) -> str:
    import hashlib

    return hashlib.sha256(value).hexdigest()


def _verify_commit_reachable(
    repo_root: Path, revision: str, reference: str, label: str
) -> None:
    completed = subprocess.run(
        ["git", "merge-base", "--is-ancestor", revision, reference],
        cwd=repo_root,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise ValueError(f"{label} revision is not reachable from {reference}")


def _artifact_map(
    binding: Mapping[str, Any], expected_roles: set[str], label: str
) -> dict[str, Mapping[str, Any]]:
    artifacts = binding.get("artifacts", binding.get("source_files"))
    if not isinstance(artifacts, list):
        raise ValueError(f"{label} artifacts must be a list")
    result: dict[str, Mapping[str, Any]] = {}
    for index, value in enumerate(artifacts):
        artifact = _mapping(value, f"{label}[{index}]")
        _require_exact_keys(artifact, {"role", "path", "sha256"}, label)
        role = _text(artifact["role"], f"{label}.role")
        if role in result:
            raise ValueError(f"{label} contains duplicate role {role}")
        _text(artifact["path"], f"{label}.path")
        _sha256(artifact["sha256"], f"{label}.sha256")
        result[role] = artifact
    if set(result) != expected_roles:
        raise ValueError(
            f"{label} role set drifted; expected={sorted(expected_roles)}, "
            f"observed={sorted(result)}"
        )
    return result


def _verify_repository_artifacts(
    *,
    repo_root: Path,
    revision: str,
    artifacts: Mapping[str, Mapping[str, Any]],
    require_worktree_match: bool,
) -> None:
    for role, artifact in artifacts.items():
        relative = _text(artifact["path"], f"{role}.path")
        expected = _sha256(artifact["sha256"], f"{role}.sha256")
        if _sha256_bytes(_git_bytes(repo_root, revision, relative)) != expected:
            raise ValueError(f"committed artifact hash drifted: {role}")
        if require_worktree_match:
            path = _inside(repo_root, relative, role)
            if not path.is_file() or sha256_file(path) != expected:
                raise ValueError(f"worktree artifact hash drifted: {role}")


def _validate_upstream_schema(schema: Mapping[str, Any]) -> None:
    if (
        schema.get("$id") != ATLAS_SCHEMA_ID
        or schema.get("type") != "object"
        or schema.get("additionalProperties") is not False
        or set(schema.get("required", [])) != ATLAS_ENTRY_KEYS
    ):
        raise ValueError("upstream ReducibilityAtlasEntry schema drifted")
    properties = _mapping(schema.get("properties"), "upstream schema properties")
    if set(properties) != ATLAS_ENTRY_KEYS:
        raise ValueError("upstream atlas property set drifted")
    claim_status = _mapping(properties["claim_status"], "claim_status schema")
    if claim_status.get("enum") != [
        "candidate_reducibility",
        "supported_reducibility",
    ]:
        raise ValueError("upstream atlas claim-status semantics drifted")


def _validate_atlas_entry(entry: Mapping[str, Any]) -> None:
    _require_exact_keys(entry, ATLAS_ENTRY_KEYS, "candidate atlas entry")
    for field in (
        "entry_id",
        "trial_id",
        "system_id",
        "frame_id",
        "query_id",
        "error_metric",
        "cost_unit",
        "validity_scope",
        "evidence_artifact",
    ):
        _text(entry[field], f"entry.{field}")
    _mapping(entry["region_spec"], "entry.region_spec")
    if _integer(entry["horizon"], "entry.horizon") < 1:
        raise ValueError("entry.horizon must be positive")
    if _number(entry["tolerance"], "entry.tolerance") < 0:
        raise ValueError("entry.tolerance must be nonnegative")
    _number(entry["shortcut_gain_log"], "entry.shortcut_gain_log")
    coverage = _number(entry["coverage"], "entry.coverage")
    if not 0 <= coverage <= 1:
        raise ValueError("entry.coverage must be in [0, 1]")
    if entry["claim_status"] != "candidate_reducibility":
        raise ValueError("G5 v0.1 proposal must remain candidate reducibility")


def _validate_localization_design(design: Mapping[str, Any]) -> None:
    expected_keys = {
        "status",
        "objective",
        "ordered_axes",
        "observer_frame_ablation",
        "prompt_scope_strata",
        "split_roles",
        "execution_protocol_requirements",
        "admission_rules",
        "result_fields_present",
    }
    _require_exact_keys(design, expected_keys, "localization_design")
    if (
        design["status"]
        != "readiness_design_not_execution_preregistration"
        or design["result_fields_present"] is not False
    ):
        raise ValueError("localization readiness status or result boundary drifted")
    _text(design["objective"], "localization_design.objective")

    axes = design["ordered_axes"]
    if not isinstance(axes, list) or len(axes) != 2:
        raise ValueError("localization design must declare exactly two ordered axes")
    by_id: dict[str, Mapping[str, Any]] = {}
    for axis_value in axes:
        axis = _mapping(axis_value, "localization axis")
        _require_exact_keys(
            axis,
            {"axis_id", "axis_kind", "cells", "candidate_cell", "purpose"},
            "localization axis",
        )
        axis_id = _text(axis["axis_id"], "axis_id")
        by_id[axis_id] = axis
        candidate = _mapping(axis["candidate_cell"], "candidate_cell")
        if candidate != {"source_layer_index": 12, "target_layer_index": 24}:
            raise ValueError("every localization axis must contain the G4 cell")
        cells = axis["cells"]
        if not isinstance(cells, list) or len(cells) != 5:
            raise ValueError("each localization axis must contain five frozen cells")
        observed_cells: set[tuple[int, int]] = set()
        for cell_value in cells:
            cell = _mapping(cell_value, "localization cell")
            _require_exact_keys(
                cell,
                {"source_layer_index", "target_layer_index", "horizon"},
                "localization cell",
            )
            source = _integer(cell["source_layer_index"], "source_layer_index")
            target = _integer(cell["target_layer_index"], "target_layer_index")
            horizon = _integer(cell["horizon"], "horizon")
            if target - source != horizon or horizon < 1:
                raise ValueError("localization cell horizon must equal layer gap")
            observed_cells.add((source, target))
        if len(observed_cells) != len(cells) or (12, 24) not in observed_cells:
            raise ValueError("localization cells must be unique and include G4")
    if set(by_id) != {
        "layer_position_fixed_gap_12",
        "horizon_fixed_target_layer_24",
    }:
        raise ValueError("localization axis identifiers drifted")
    if any(
        cell["horizon"] != 12
        for cell in by_id["layer_position_fixed_gap_12"]["cells"]
    ):
        raise ValueError("fixed-gap axis does not hold the gap at 12")
    if any(
        cell["target_layer_index"] != 24
        for cell in by_id["horizon_fixed_target_layer_24"]["cells"]
    ):
        raise ValueError("fixed-target axis does not hold target layer 24")

    ablation = _mapping(design["observer_frame_ablation"], "observer ablation")
    if ablation != {
        "primary_token_position": "final_token",
        "ablation_token_position": "penultimate_token",
        "target_token_position": "final_token",
        "same_query_target_required": True,
        "claim_role": "observer_dependence_ablation_not_neighbor_admission",
    }:
        raise ValueError("observer-frame ablation drifted")
    prompt_strata = _text_list(design["prompt_scope_strata"], "prompt strata")
    if len(prompt_strata) != 4 or set(prompt_strata) != {
        "base_task_prompt_sets",
        "shuffled_label_controls",
        "multitemplate_variants",
        "identity_controls",
    }:
        raise ValueError("prompt-scope strata drifted")
    split_roles = design["split_roles"]
    if not isinstance(split_roles, list) or len(split_roles) != 4:
        raise ValueError("split_roles must contain exactly four roles")
    roles: set[str] = set()
    for value in split_roles:
        split_role = _mapping(value, "split role")
        _require_exact_keys(split_role, {"role", "allowed_use"}, "split role")
        roles.add(_text(split_role["role"], "split role"))
        _text(split_role["allowed_use"], "split role allowed_use")
    if roles != {
        "localization_discovery",
        "localization_calibration",
        "boundary_primary_evaluation",
        "same_system_replication",
    }:
        raise ValueError("localization split-role set drifted")
    requirements = _text_list(
        design["execution_protocol_requirements"], "execution requirements"
    )
    if len(requirements) < 8:
        raise ValueError("future execution requirements are incomplete")
    rules = _mapping(design["admission_rules"], "admission_rules")
    _require_exact_keys(rules, ADMISSION_RULE_KEYS, "admission_rules")
    if any(value is not True for value in rules.values()):
        raise ValueError("every admission and finding-retention rule must be true")


def validate_protocol_structure(
    protocol: Mapping[str, Any],
    *,
    primary_result: Mapping[str, Any],
    cost_ledger: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate the result-free G5 contract against retained G4 evidence."""

    _require_exact_keys(protocol, TOP_LEVEL_KEYS, "G5 protocol")
    if (
        protocol["schema_version"] != SCHEMA_VERSION
        or protocol["protocol_id"] != PROTOCOL_ID
        or protocol["contract_status"]
        != "admission_readiness_instrument_not_execution_authority"
        or protocol["evidence_stage"] != "E1"
        or protocol["evidence_stage_ceiling"] != "E2"
    ):
        raise ValueError("G5 protocol identity or evidence boundary drifted")

    boundary = _mapping(protocol["boundary"], "boundary")
    _require_exact_keys(boundary, BOUNDARY_KEYS, "boundary")
    candidate_region = _mapping(boundary["candidate_region"], "candidate_region")
    _require_exact_keys(candidate_region, CANDIDATE_REGION_KEYS, "candidate_region")
    _text(boundary["scope_statement"], "boundary.scope_statement")
    source_bindings = _mapping(protocol["source_bindings"], "source_bindings")
    _require_exact_keys(
        source_bindings,
        {"systems_resonance", "structural_observability"},
        "source_bindings",
    )
    system_binding = _mapping(
        source_bindings["systems_resonance"], "systems_resonance binding"
    )
    _require_exact_keys(
        system_binding,
        {"repository", "evidence_commit", "artifacts"},
        "systems_resonance binding",
    )
    upstream_binding = _mapping(
        source_bindings["structural_observability"],
        "structural_observability binding",
    )
    _require_exact_keys(
        upstream_binding,
        {"repository", "source_revision", "binding_status", "source_files"},
        "structural_observability binding",
    )
    _artifact_map(system_binding, SYSTEM_ARTIFACT_ROLES, "systems artifacts")
    _artifact_map(upstream_binding, UPSTREAM_SOURCE_ROLES, "upstream sources")
    _commit(system_binding["evidence_commit"], "evidence_commit")
    _commit(upstream_binding["source_revision"], "source_revision")
    if (
        system_binding["repository"]
        != "git@github.com:InvariantDynamics/systems-resonance.git"
        or upstream_binding["repository"]
        != "https://github.com/InvariantDynamics/structural-observability-mitnc.git"
        or upstream_binding["binding_status"]
        != "compatibility_binding_not_canonicalization"
    ):
        raise ValueError("repository or compatibility boundary drifted")

    proposal = _mapping(protocol["candidate_entry_proposal"], "candidate proposal")
    _require_exact_keys(
        proposal,
        {
            "proposal_status",
            "entry",
            "evidence_stage_attestation",
            "localization_status",
            "upstream_admission_record_present",
        },
        "candidate proposal",
    )
    if (
        proposal["proposal_status"] != "schema_compatible_not_admitted"
        or proposal["evidence_stage_attestation"]
        != "E2_exact_roster_primary_candidate"
        or proposal["localization_status"] != "not_run"
        or proposal["upstream_admission_record_present"] is not False
    ):
        raise ValueError("candidate proposal overstates admission or localization")
    entry = _mapping(proposal["entry"], "candidate entry")
    _validate_atlas_entry(entry)

    region = _mapping(entry["region_spec"], "entry.region_spec")
    _require_exact_keys(region, REGION_SPEC_KEYS, "entry.region_spec")
    if (
        boundary["system_id"] != entry["system_id"]
        or boundary["candidate_frame_id"] != entry["frame_id"]
        or boundary["query_id"] != entry["query_id"]
        or boundary["model_revision"] != region["model_revision"]
        or boundary["resource_profile_id"] != region["resource_profile_id"]
        or candidate_region["source_layer_index"]
        != region["source_layer_index"]
        or candidate_region["target_layer_index"]
        != region["target_layer_index"]
    ):
        raise ValueError("candidate boundary and proposed entry disagree")
    if (
        boundary["system_id"] != "pythia410m-deduped-c4fc8d5-layer12-to24"
        or boundary["model_id"] != "EleutherAI/pythia-410m-deduped"
        or boundary["model_revision"]
        != "c4fc8d586d62df497f1f9b69d66d3ca419992d3e"
        or boundary["candidate_frame_id"]
        != "pythia410m-layer12-final-token-cluster-frame.v0.1"
        or boundary["query_id"]
        != "predict-layer24-cluster-metric-vector-from-layer12-frame.v0.1"
        or candidate_region
        != {
            "source_layer_index": 12,
            "target_layer_index": 24,
            "token_position": "final_token",
            "hook_point": "residual_stream",
            "metric_family_order": METRIC_FAMILY_ORDER,
        }
        or boundary["resource_profile_id"]
        != "cold_start_fully_burdened_recurring_60"
        or entry["trial_id"]
        != "pythia410m-g4-affine-ridge-shortcut-trial.v0.3"
        or entry["horizon"] != 12
        or entry["tolerance"] != 0.5
        or entry["error_metric"] != "training_iqr_normalized_rmse.v0.1"
        or entry["cost_unit"] != "flop_estimate"
        or region["primary_group_count"] != 6
        or region["replication_opened"] is not False
        or region["model_revision"]
        != "c4fc8d586d62df497f1f9b69d66d3ca419992d3e"
        or region["source_layer_index"] != 12
        or region["target_layer_index"] != 24
        or region["token_position"] != "final_token"
        or region["hook_point"] != "residual_stream"
        or region["aggregation"] != "mean_final_token_state"
        or region["metric_family_order"] != METRIC_FAMILY_ORDER
        or region["roster_sha256"]
        != "24aa358a64c3ecc93b122f8fc835e49dd290ace5bde6931d3a8d831b1eff5c86"
        or region["assignment_sha256"]
        != "c51a704d4938b93cb4a51b9c24ead37aab84dc4007f41ddfb4d9c47bc15062d7"
        or region["resource_profile_id"]
        != "cold_start_fully_burdened_recurring_60"
    ):
        raise ValueError("proposed entry changed the frozen G4 query or split")

    if (
        primary_result.get("finding")
        != "candidate_reducibility_cold_start_recurring_60"
        or primary_result.get("evidence_stage") != "E2"
        or primary_result.get("replication_opened") is not False
    ):
        raise ValueError("retained G4 result is not the bounded E2 candidate")
    primary_gate = _mapping(primary_result.get("primary_gate"), "primary gate")
    expected_coverage = _number(
        primary_gate.get("groups_within_tolerance"),
        "groups_within_tolerance",
    ) / 6.0
    profiles = cost_ledger.get("resource_profiles")
    if not isinstance(profiles, list) or len(profiles) != 2:
        raise ValueError("G4 cost ledger must retain both resource profiles")
    cold_profile = _mapping(profiles[0], "cold-start profile")
    if (
        cold_profile.get("profile_id")
        != "cold_start_fully_burdened_recurring_60"
        or cold_profile.get("profile_gate_passed") is not True
        or cost_ledger.get("byproduct_profile_available") is not False
        or cost_ledger.get("profiles_blended") is not False
    ):
        raise ValueError("G4 resource-profile boundary drifted")
    if not math.isclose(
        _number(entry["shortcut_gain_log"], "entry.shortcut_gain_log"),
        _number(cold_profile.get("shortcut_gain"), "shortcut_gain"),
        rel_tol=0.0,
        abs_tol=0.0,
    ) or not math.isclose(
        _number(entry["coverage"], "entry.coverage"),
        expected_coverage,
        rel_tol=0.0,
        abs_tol=0.0,
    ):
        raise ValueError("proposed entry gain or coverage disagrees with G4")

    _validate_localization_design(
        _mapping(protocol["localization_design"], "localization_design")
    )
    finding_policy = _mapping(protocol["finding_policy"], "finding_policy")
    _require_exact_keys(finding_policy, FINDING_POLICY_KEYS, "finding_policy")
    if any(value is not True for value in finding_policy.values()):
        raise ValueError("every G5 finding-retention safeguard must be true")
    authorization = _mapping(protocol["authorization"], "authorization")
    _require_exact_keys(authorization, AUTHORIZATION_KEYS, "authorization")
    if any(value is not False for value in authorization.values()):
        raise ValueError("G5 readiness contract cannot authorize execution or mutation")
    promotion = _mapping(protocol["promotion_gate"], "promotion_gate")
    _require_exact_keys(promotion, PROMOTION_GATE_KEYS, "promotion_gate")
    if (
        promotion.get("g5_scientific_gate_status") != "not_run"
        or promotion.get("claim_disposition") != "blocked"
        or any(
            promotion.get(key) is not True
            for key in (
                "candidate_entry_is_proposal_only",
                "upstream_admission_required",
                "localization_boundary_report_required",
                "new_source_binding_version_required_before_g6",
            )
        )
    ):
        raise ValueError("G5 promotion gate is not fail-closed")
    claims = protocol["claims_not_supported"]
    claims = _text_list(claims, "claims_not_supported")
    if len(claims) < 7:
        raise ValueError("G5 claim exclusions are incomplete")
    stop = _mapping(protocol["stop_condition"], "stop_condition")
    _require_exact_keys(stop, STOP_CONDITION_KEYS, "stop_condition")
    _text(stop["current_slice_complete_when"], "current_slice_complete_when")
    if (
        stop.get("next_authorized_action")
        != "review_contract_and_decide_whether_to_fund_g5_execution_preregistration"
        or stop.get("new_execution_protocol_required") is not True
        or stop.get("explicit_authorization_required") is not True
        or stop.get("replication_remains_unopened") is not True
    ):
        raise ValueError("G5 stop condition drifted")

    unique_cells = {
        (cell["source_layer_index"], cell["target_layer_index"])
        for axis in protocol["localization_design"]["ordered_axes"]
        for cell in axis["cells"]
    }
    return {
        "valid": True,
        "protocol_id": PROTOCOL_ID,
        "evidence_stage": "E1",
        "evidence_stage_ceiling": "E2",
        "candidate_entry_id": entry["entry_id"],
        "candidate_claim_status": "candidate_reducibility",
        "candidate_shortcut_gain_log": entry["shortcut_gain_log"],
        "candidate_coverage": entry["coverage"],
        "localization_axis_count": 2,
        "localization_cell_count": len(unique_cells),
        "localization_status": "not_run",
        "upstream_admitted": False,
        "replication_opened": False,
        "model_access_authorized": False,
        "next_boundary": stop["next_authorized_action"],
    }


def validate_admission_readiness(
    *,
    protocol_path: Path,
    repo_root: Path,
    source_repo_root: Path,
) -> dict[str, Any]:
    """Validate local G4 lineage and the exact upstream source contract."""

    protocol_path = protocol_path.resolve()
    repo_root = repo_root.resolve()
    source_repo_root = source_repo_root.resolve()
    protocol = load_json(protocol_path)
    sources = _mapping(protocol.get("source_bindings"), "source_bindings")
    system_binding = _mapping(sources.get("systems_resonance"), "systems binding")
    upstream_binding = _mapping(
        sources.get("structural_observability"), "upstream binding"
    )
    system_artifacts = _artifact_map(
        system_binding, SYSTEM_ARTIFACT_ROLES, "systems artifacts"
    )
    upstream_artifacts = _artifact_map(
        upstream_binding, UPSTREAM_SOURCE_ROLES, "upstream sources"
    )
    evidence_commit = _commit(system_binding.get("evidence_commit"), "evidence_commit")
    source_revision = _commit(upstream_binding.get("source_revision"), "source_revision")
    _verify_commit_reachable(repo_root, evidence_commit, "origin/main", "G4 evidence")
    _verify_commit_reachable(
        source_repo_root,
        source_revision,
        "origin/main",
        "Structural Observability source",
    )
    _verify_repository_artifacts(
        repo_root=repo_root,
        revision=evidence_commit,
        artifacts=system_artifacts,
        require_worktree_match=True,
    )
    _verify_repository_artifacts(
        repo_root=source_repo_root,
        revision=source_revision,
        artifacts=upstream_artifacts,
        require_worktree_match=False,
    )

    source_schema_artifact = upstream_artifacts["canonical_atlas_entry_schema"]
    source_schema = json.loads(
        _git_bytes(
            source_repo_root,
            source_revision,
            _text(source_schema_artifact["path"], "source schema path"),
        )
    )
    _validate_upstream_schema(_mapping(source_schema, "upstream atlas schema"))

    result_path = _inside(
        repo_root,
        system_artifacts["g4_primary_result"]["path"],
        "g4_primary_result",
    )
    cost_path = _inside(
        repo_root,
        system_artifacts["g4_cost_ledger"]["path"],
        "g4_cost_ledger",
    )
    summary = validate_protocol_structure(
        protocol,
        primary_result=load_json(result_path),
        cost_ledger=load_json(cost_path),
    )

    protocol_artifact = system_artifacts["g4_execution_protocol"]
    execution_protocol_path = _inside(
        repo_root,
        protocol_artifact["path"],
        "g4_execution_protocol",
    )
    manifest_path = _inside(
        repo_root,
        system_artifacts["g4_package_manifest"]["path"],
        "g4_package_manifest",
    )
    g4_validation = validate_execution_package(
        package_dir=manifest_path.parent,
        protocol_path=execution_protocol_path,
        require_manifest_mtime=False,
    )
    if (
        not g4_validation["valid"]
        or g4_validation["finding"]
        != "candidate_reducibility_cold_start_recurring_60"
        or g4_validation["replication_opened"] is not False
    ):
        raise ValueError("independent G4 package replay no longer supports proposal")

    return {
        "schema_version": "system-resonance-g5-atlas-admission-validation.v0.1",
        **summary,
        "protocol_sha256": sha256_file(protocol_path),
        "systems_resonance_evidence_commit": evidence_commit,
        "structural_observability_source_revision": source_revision,
        "upstream_schema_id": ATLAS_SCHEMA_ID,
        "upstream_schema_sha256": source_schema_artifact["sha256"],
        "g4_package_replay_valid": True,
        "g4_manifest_mtime_policy": "not_recoverable_from_git_checkout",
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate G5 atlas-admission readiness without model access."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--source-repo-root", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    result = validate_admission_readiness(
        protocol_path=args.protocol,
        repo_root=args.repo_root,
        source_repo_root=args.source_repo_root,
    )
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
