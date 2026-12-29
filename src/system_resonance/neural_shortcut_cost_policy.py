"""Validate the versioned G4 dual-profile cost-policy correction.

The validator reads contracts, a small tracked planning reference, public
prompt-set metadata through the v0.1 validator, and optionally the G3R cost
ledger. It cannot load a model, generate G4 data, train a shortcut, or open a
held-out result.
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from system_resonance.neural_shortcut_trial import (
    load_json,
    require_exact_keys,
    require_mapping,
    require_text,
    safe_relative_path,
    sha256_file,
)
from system_resonance.neural_shortcut_trial import (
    validate_protocol as validate_base_protocol,
)

PROTOCOL_SCHEMA_VERSION = "neural-shortcut-trial-cost-profile.v0.2"
VALIDATION_SCHEMA_VERSION = (
    "system-resonance-neural-shortcut-cost-policy-validation.v0.2"
)
TOP_LEVEL_KEYS = {
    "schema_version",
    "protocol_id",
    "contract_status",
    "evidence_stage",
    "evidence_stage_ceiling",
    "claim_classification",
    "base_protocol_binding",
    "cost_planning_binding",
    "amendment_scope",
    "resource_profiles",
    "recurring_workload_contract",
    "byproduct_eligibility_contract",
    "profile_specific_gates",
    "cost_vector_policy",
    "execution_boundary",
    "finding_policy",
    "claims_not_supported",
    "stop_conditions",
}
PLANNING_TOP_LEVEL_KEYS = {
    "schema_version",
    "reference_id",
    "claim_classification",
    "source",
    "observed_planning_values",
    "analytic_cost_boundary",
    "pre_outcome_horizon_selection",
    "claims_not_supported",
}
EXPECTED_PROFILE_IDS = [
    "cold_start_fully_burdened_recurring_60",
    "independent_upstream_byproduct_incremental_6",
]
EXPECTED_OUTCOMES = {
    "candidate_reducibility_cold_start_recurring_60",
    "candidate_reducibility_byproduct_incremental_6",
    "predictive_shortcut_only",
    "finite_break_even_above_60",
    "cold_start_cost_limited",
    "byproduct_profile_ineligible",
    "byproduct_profile_cost_limited",
    "no_observed_shortcut",
    "accuracy_limited",
    "coverage_limited",
    "control_equivalent",
    "persistence_equivalent",
    "baseline_invalid",
    "execution_invalid",
}


def _resolve_inside(root: Path, relative: str, label: str) -> Path:
    path = (root / relative).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label} escapes repository root") from error
    return path


def _bound_file(
    binding: Mapping[str, Any],
    *,
    repo_root: Path,
    id_field: str,
    expected_id: str,
    expected_keys: set[str],
    label: str,
) -> tuple[Path, dict[str, Any]]:
    require_exact_keys(binding, expected_keys, label)
    relative = safe_relative_path(binding.get("path"), f"{label} path")
    path = _resolve_inside(repo_root, relative, label)
    if not path.is_file():
        raise ValueError(f"{label} file is missing: {relative}")
    if sha256_file(path) != binding.get("sha256"):
        raise ValueError(f"{label} hash drift")
    record = load_json(path)
    if record.get(id_field) != expected_id:
        raise ValueError(f"{label} ID mismatch")
    return path, record


def _validate_planning_reference(
    planning: Mapping[str, Any],
    *,
    repo_root: Path,
    source_cost_ledger_path: Path | None,
) -> dict[str, Any]:
    require_exact_keys(planning, PLANNING_TOP_LEVEL_KEYS, "cost planning reference")
    if (
        planning.get("schema_version")
        != "system-resonance-g4-cost-planning-reference.v0.1"
    ):
        raise ValueError("unsupported cost planning reference schema")
    if (
        planning.get("claim_classification")
        != "e1_cost_policy_planning_only_not_shortcut_or_reducibility_evidence"
    ):
        raise ValueError("cost planning reference claim boundary drifted")

    source = require_mapping(planning["source"], "planning source")
    require_exact_keys(
        source,
        {
            "g3r_reference_receipt_path",
            "g3r_reference_receipt_sha256",
            "g3r_package_id",
            "g3r_cost_ledger_relative_path",
            "g3r_cost_ledger_sha256",
            "g3r_estimator_version",
            "g3r_values_claim_bearing",
        },
        "planning source",
    )
    receipt_relative = safe_relative_path(
        source.get("g3r_reference_receipt_path"),
        "G3R reference receipt path",
    )
    receipt_path = _resolve_inside(repo_root, receipt_relative, "G3R receipt")
    if sha256_file(receipt_path) != source.get("g3r_reference_receipt_sha256"):
        raise ValueError("G3R reference receipt hash drift")
    receipt = load_json(receipt_path)
    if receipt.get("package", {}).get("id") != source.get("g3r_package_id"):
        raise ValueError("G3R package ID mismatch")
    if source.get("g3r_values_claim_bearing") is not False:
        raise ValueError("G3R planning costs must remain non-claim-bearing")

    observed = require_mapping(
        planning["observed_planning_values"],
        "observed planning values",
    )
    require_exact_keys(
        observed,
        {
            "dry_run_group_count",
            "baseline_execution_flops_per_group",
            "baseline_verification_flops_per_group",
            "baseline_total_flops_per_group",
            "shortcut_frame_construction_flops_per_group",
            "values_equal_across_both_g3r_groups",
        },
        "observed planning values",
    )
    baseline_total = (
        observed.get("baseline_execution_flops_per_group")
        + observed.get("baseline_verification_flops_per_group")
        if isinstance(observed.get("baseline_execution_flops_per_group"), int)
        and isinstance(observed.get("baseline_verification_flops_per_group"), int)
        else None
    )
    if (
        observed.get("dry_run_group_count") != 2
        or baseline_total != 19046006784
        or observed.get("baseline_total_flops_per_group") != baseline_total
        or observed.get("shortcut_frame_construction_flops_per_group") != 7168
        or observed.get("values_equal_across_both_g3r_groups") is not True
    ):
        raise ValueError("G3R planning values or arithmetic drifted")

    boundary = require_mapping(
        planning["analytic_cost_boundary"],
        "analytic cost boundary",
    )
    require_exact_keys(
        boundary,
        {
            "training_group_count",
            "calibration_group_count",
            "training_plus_calibration_target_count",
            "primary_group_count",
            "minimum_cold_start_target_generation_flops",
            "six_query_baseline_flops",
            "minimum_target_generation_to_six_query_baseline_ratio",
            "lower_bound_excludes_blocks_1_through_12_metric_extraction_ridge_fit_inference_and_io",
            "six_query_fully_burdened_positive_gain_feasible",
        },
        "analytic cost boundary",
    )
    target_count = boundary.get("training_group_count") + boundary.get(
        "calibration_group_count"
    )
    expected_target_flops = target_count * baseline_total
    expected_primary_flops = boundary.get("primary_group_count") * baseline_total
    if (
        (
            boundary.get("training_group_count"),
            boundary.get("calibration_group_count"),
            target_count,
        )
        != (15, 9, 24)
        or boundary.get("primary_group_count") != 6
        or boundary.get("training_plus_calibration_target_count") != target_count
        or boundary.get("minimum_cold_start_target_generation_flops")
        != expected_target_flops
        or boundary.get("six_query_baseline_flops") != expected_primary_flops
        or boundary.get("minimum_target_generation_to_six_query_baseline_ratio") != 4.0
        or boundary.get(
            "lower_bound_excludes_blocks_1_through_12_metric_extraction_ridge_fit_inference_and_io"
        )
        is not True
        or boundary.get("six_query_fully_burdened_positive_gain_feasible") is not False
    ):
        raise ValueError("analytic six-query cost boundary drifted")

    horizon = require_mapping(
        planning["pre_outcome_horizon_selection"],
        "pre-outcome horizon selection",
    )
    require_exact_keys(
        horizon,
        {
            "existing_g2_sensitivity_multipliers",
            "candidate_query_counts",
            "selected_recurring_query_count",
            "selection_rule",
            "selected_before_model_load_or_g4_data_generation",
            "selection_uses_shortcut_outcomes",
            "performance_generalization_to_60_queries_authorized",
        },
        "pre-outcome horizon selection",
    )
    if (
        horizon.get("existing_g2_sensitivity_multipliers") != [1, 10, 100]
        or horizon.get("candidate_query_counts") != [6, 60, 600]
        or horizon.get("selected_recurring_query_count") != 60
        or horizon.get("selected_before_model_load_or_g4_data_generation") is not True
        or horizon.get("selection_uses_shortcut_outcomes") is not False
        or horizon.get("performance_generalization_to_60_queries_authorized")
        is not False
    ):
        raise ValueError("pre-outcome recurring horizon selection drifted")

    source_ledger_verified = False
    if source_cost_ledger_path is not None:
        ledger_path = source_cost_ledger_path.resolve()
        if not ledger_path.is_file():
            raise ValueError(f"G3R source cost ledger is missing: {ledger_path}")
        if sha256_file(ledger_path) != source.get("g3r_cost_ledger_sha256"):
            raise ValueError("G3R source cost ledger hash drift")
        _validate_source_ledger(
            load_json(ledger_path),
            expected_estimator=source.get("g3r_estimator_version"),
            expected_observed=observed,
        )
        source_ledger_verified = True

    return {
        "baseline_flops_per_query_lower_bound": baseline_total,
        "training_calibration_target_count": target_count,
        "six_query_cost_ratio_lower_bound": 4.0,
        "selected_recurring_query_count": 60,
        "source_cost_ledger_verified": source_ledger_verified,
    }


def _validate_source_ledger(
    ledger: Mapping[str, Any],
    *,
    expected_estimator: Any,
    expected_observed: Mapping[str, Any],
) -> None:
    if ledger.get("schema_version") != "sno.system_resonance_cost_ledger.v0.1":
        raise ValueError("unexpected G3R source cost ledger schema")
    if ledger.get("estimator_version") != expected_estimator:
        raise ValueError("G3R source cost estimator drift")
    if ledger.get("dry_run_cost_values_claim_bearing") is not False:
        raise ValueError("G3R source cost values must remain non-claim-bearing")
    entries = ledger.get("entries")
    if not isinstance(entries, list):
        raise TypeError("G3R source cost entries must be an array")
    grouped: dict[str, dict[str, int]] = defaultdict(dict)
    for value in entries:
        if not isinstance(value, Mapping) or value.get("executed") is not True:
            continue
        group_id = require_text(value.get("group_id"), "source ledger group_id")
        component = require_text(value.get("component"), "source ledger component")
        flops = value.get("flop_estimate")
        if isinstance(flops, bool) or not isinstance(flops, int) or flops < 0:
            raise ValueError(
                "source ledger FLOP estimate must be a non-negative integer"
            )
        grouped[group_id][component] = flops
    if len(grouped) != expected_observed.get("dry_run_group_count"):
        raise ValueError("source ledger group count drift")
    for components in grouped.values():
        if components.get("baseline_execution") != expected_observed.get(
            "baseline_execution_flops_per_group"
        ):
            raise ValueError("source ledger baseline execution cost drift")
        if components.get("baseline_verification") != expected_observed.get(
            "baseline_verification_flops_per_group"
        ):
            raise ValueError("source ledger baseline verification cost drift")
        if components.get("shortcut_frame_construction") != expected_observed.get(
            "shortcut_frame_construction_flops_per_group"
        ):
            raise ValueError("source ledger shortcut frame cost drift")


def validate_protocol(
    protocol: Mapping[str, Any],
    *,
    protocol_path: Path,
    repo_root: Path,
    producer_repo_root: Path,
    source_cost_ledger_path: Path | None = None,
) -> dict[str, Any]:
    require_exact_keys(protocol, TOP_LEVEL_KEYS, "G4 v0.2 cost protocol")
    if protocol.get("schema_version") != PROTOCOL_SCHEMA_VERSION:
        raise ValueError("unsupported G4 v0.2 cost protocol schema")
    if protocol.get("contract_status") != "preregistered_execution_blocked":
        raise ValueError("G4 v0.2 must remain execution-blocked")
    if (protocol.get("evidence_stage"), protocol.get("evidence_stage_ceiling")) != (
        "E1",
        "E2",
    ):
        raise ValueError("G4 v0.2 must remain E1 with an E2 ceiling")
    if (
        protocol.get("claim_classification")
        != "versioned_cost_profile_correction_not_shortcut_or_reducibility_evidence"
    ):
        raise ValueError("G4 v0.2 claim boundary drifted")

    base_path, base = _bound_file(
        require_mapping(protocol["base_protocol_binding"], "base protocol binding"),
        repo_root=repo_root,
        id_field="protocol_id",
        expected_id="pythia410m-g4-affine-ridge-shortcut-trial.v0.1",
        expected_keys={"path", "sha256", "protocol_id", "schema_version"},
        label="base protocol",
    )
    if protocol["base_protocol_binding"].get("schema_version") != base.get(
        "schema_version"
    ):
        raise ValueError("base protocol schema binding mismatch")
    base_validation = validate_base_protocol(
        base,
        protocol_path=base_path,
        repo_root=repo_root,
        producer_repo_root=producer_repo_root,
    )

    _, planning = _bound_file(
        require_mapping(protocol["cost_planning_binding"], "cost planning binding"),
        repo_root=repo_root,
        id_field="reference_id",
        expected_id="neural-geometry-pythia410m-g4-cost-planning.v0.1",
        expected_keys={"path", "sha256", "reference_id", "source_cost_ledger_sha256"},
        label="cost planning reference",
    )
    if protocol["cost_planning_binding"].get(
        "source_cost_ledger_sha256"
    ) != planning.get("source", {}).get("g3r_cost_ledger_sha256"):
        raise ValueError("cost planning source-ledger binding mismatch")
    planning_validation = _validate_planning_reference(
        planning,
        repo_root=repo_root,
        source_cost_ledger_path=source_cost_ledger_path,
    )

    scope = require_mapping(protocol["amendment_scope"], "amendment_scope")
    if scope.get("base_v0_1_preserved_as_immutable_predecessor") is not True:
        raise ValueError("G4 v0.1 must remain an immutable predecessor")
    if (
        scope.get("shortcut_outcomes_observed_before_revision") is not False
        or scope.get("model_or_activation_data_read_for_revision") is not False
    ):
        raise ValueError("cost revision must remain pre-outcome and metadata-only")
    superseded = scope.get("superseded_base_fields")
    if not isinstance(superseded, list) or len(superseded) != 4:
        raise ValueError("cost amendment scope must remain narrow and complete")

    profiles = protocol["resource_profiles"]
    if not isinstance(profiles, list) or len(profiles) != 2:
        raise ValueError("exactly two resource profiles are required")
    profile_ids = [
        item.get("profile_id") for item in profiles if isinstance(item, Mapping)
    ]
    if profile_ids != EXPECTED_PROFILE_IDS:
        raise ValueError("resource profile identities or order drifted")
    cold = require_mapping(profiles[0], "cold-start profile")
    byproduct = require_mapping(profiles[1], "byproduct profile")
    if (
        cold.get("query_count"),
        cold.get("eligibility_required"),
        cold.get("excluded_components"),
    ) != (60, False, []):
        raise ValueError("cold-start recurring profile drifted")
    if (
        byproduct.get("query_count"),
        byproduct.get("eligibility_required"),
    ) != (6, True):
        raise ValueError("byproduct incremental profile drifted")
    if (
        not isinstance(byproduct.get("excluded_components"), list)
        or len(byproduct["excluded_components"]) != 1
    ):
        raise ValueError("byproduct profile must expose its one source-cost exclusion")

    workload = require_mapping(
        protocol["recurring_workload_contract"],
        "recurring_workload_contract",
    )
    if (
        workload.get("primary_evaluation_group_count"),
        workload.get("batch_count"),
        workload.get("query_count"),
    ) != (6, 10, 60):
        raise ValueError("recurring workload arithmetic drifted")
    for flag in (
        "query_instances_must_be_distinct",
        "identical_response_cache_reuse_forbidden",
        "selected_before_model_load_or_data_generation",
        "error_and_coverage_evidence_remains_exact_six_group_primary",
        "performance_extrapolation_to_60_queries_forbidden",
        "scaling_or_allometry_claim_forbidden",
    ):
        if workload.get(flag) is not True:
            raise ValueError(f"recurring workload safeguard must remain true: {flag}")

    eligibility = require_mapping(
        protocol["byproduct_eligibility_contract"],
        "byproduct_eligibility_contract",
    )
    evidence = eligibility.get("required_evidence")
    if not isinstance(evidence, list) or len(evidence) != 7:
        raise ValueError("byproduct eligibility requires all seven evidence classes")
    if (
        eligibility.get("eligible_training_and_calibration_group_count"),
        eligibility.get("marginal_source_acquisition_allocation_fraction"),
        eligibility.get("cold_start_reference_allocation_fraction"),
    ) != (24, 0.0, 1.0):
        raise ValueError("byproduct cost allocation drifted")
    for flag in (
        "all_groups_must_be_eligible",
        "g4_requested_generation_or_regeneration_disqualifies_profile",
        "eligibility_decision_must_precede_shortcut_training",
    ):
        if eligibility.get(flag) is not True:
            raise ValueError(f"byproduct safeguard must remain true: {flag}")
    if eligibility.get("groupwise_partial_eligibility_authorized") is not False:
        raise ValueError("partial byproduct eligibility cannot be authorized")
    if (
        eligibility.get("eligibility_failure_disposition")
        != "profile_unavailable_fail_closed_not_zero_cost"
    ):
        raise ValueError("byproduct eligibility must fail closed")

    gates = require_mapping(
        protocol["profile_specific_gates"], "profile_specific_gates"
    )
    if (
        gates.get("candidate_language_must_name_resource_profile") is not True
        or gates.get("unqualified_reducibility_claim_forbidden") is not True
    ):
        raise ValueError("resource profile must remain part of every candidate claim")

    vector = require_mapping(protocol["cost_vector_policy"], "cost_vector_policy")
    if vector.get("primary_unit") != "flop_estimate":
        raise ValueError("G4 v0.2 primary cost unit drifted")
    for name, value in vector.items():
        if name != "primary_unit" and value is not True:
            raise ValueError(f"cost-vector safeguard must remain true: {name}")

    execution = require_mapping(protocol["execution_boundary"], "execution_boundary")
    for flag in (
        "execution_authorized",
        "model_load_authorized",
        "data_generation_authorized",
        "shortcut_training_authorized",
        "primary_evaluation_authorized",
        "replication_authorized",
    ):
        if execution.get(flag) is not False:
            raise ValueError("G4 v0.2 cannot authorize execution")
    blockers = execution.get("remaining_readiness_blockers")
    if not isinstance(blockers, list) or len(blockers) != 6:
        raise ValueError("all six remaining readiness blockers must stay explicit")
    if execution.get("next_execution_protocol_version_required") is not True:
        raise ValueError("G4 execution requires a new protocol version")

    findings = require_mapping(protocol["finding_policy"], "finding_policy")
    outcomes = findings.get("outcome_taxonomy")
    if (
        not isinstance(outcomes, list)
        or set(outcomes) != EXPECTED_OUTCOMES
        or len(outcomes) != len(EXPECTED_OUTCOMES)
    ):
        raise ValueError("dual-profile finding taxonomy drifted")
    for name, value in findings.items():
        if name != "outcome_taxonomy" and value is not True:
            raise ValueError(f"finding-retention safeguard must remain true: {name}")

    return {
        "schema_version": VALIDATION_SCHEMA_VERSION,
        "valid": True,
        "protocol_id": protocol["protocol_id"],
        "protocol_sha256": sha256_file(protocol_path),
        "evidence_stage": "E1",
        "base_protocol": {
            "protocol_id": base_validation["protocol_id"],
            "protocol_sha256": base_validation["protocol_sha256"],
            "roster_group_count": base_validation["roster"]["group_count"],
            "primary_and_replication_opened": base_validation["inspection_scope"][
                "primary_or_replication_opened"
            ],
        },
        "cost_planning": planning_validation,
        "resource_profiles": [
            {"profile_id": cold["profile_id"], "query_count": 60},
            {"profile_id": byproduct["profile_id"], "query_count": 6},
        ],
        "execution_authorized": False,
        "execution_readiness": "blocked_pending_new_execution_binding_version",
        "remaining_readiness_blockers": list(blockers),
        "inspection_scope": {
            "model_loaded": False,
            "model_weights_read": False,
            "activations_read": False,
            "g4_data_generated": False,
            "shortcut_trained": False,
            "primary_or_replication_opened": False,
            "cost_contracts_and_metadata_only": True,
        },
        "claim_boundary": "valid E1 profile correction only; no predictive shortcut, reducibility, resonance, transfer, scaling, or allometry result",
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the execution-blocked G4 v0.2 dual-profile cost correction."
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--producer-repo-root", type=Path, required=True)
    parser.add_argument("--g3r-cost-ledger", type=Path)
    args = parser.parse_args(argv)

    try:
        protocol_path = args.protocol.resolve()
        result = validate_protocol(
            load_json(protocol_path),
            protocol_path=protocol_path,
            repo_root=protocol_path.parents[1],
            producer_repo_root=args.producer_repo_root.resolve(),
            source_cost_ledger_path=(
                args.g3r_cost_ledger.resolve()
                if args.g3r_cost_ledger is not None
                else None
            ),
        )
    except (OSError, TypeError, ValueError, json.JSONDecodeError) as error:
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
