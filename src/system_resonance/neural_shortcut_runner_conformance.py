"""Independently validate the Neural Geometry G4 runner conformance package.

The consumer replays the deterministic synthetic affine-ridge calculation and
cost formulas without importing producer code. It never loads a model, reads
the neural lab, generates G4 records, or opens a scientific split.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from system_resonance.neural_shortcut_cost_policy import (
    validate_protocol as validate_cost_policy,
)
from system_resonance.neural_shortcut_trial import load_json, sha256_file

CONTRACT_SCHEMA_VERSION = "neural-shortcut-runner-conformance.v0.1"
EXPECTED_CONTRACT_SHA256 = (
    "f4d70935d53781316073a3c4921f16d0c174a699fb5c9eb223db1a2b213bacff"
)
VALIDATION_SCHEMA_VERSION = (
    "system-resonance-neural-shortcut-runner-conformance-validation.v0.1"
)
MANIFEST_SCHEMA_VERSION = "sno.system_resonance_g4_runner_conformance_manifest.v0.1"
PACKAGE_SCHEMA_VERSION = "sno.system_resonance_g4_runner_conformance_package.v0.1"
FIXTURE_SCHEMA_VERSION = "sno.system_resonance_g4_runner_synthetic_fixture.v0.1"
RESULT_SCHEMA_VERSION = "sno.system_resonance_g4_runner_synthetic_result.v0.1"
CHECKS_SCHEMA_VERSION = "sno.system_resonance_g4_runner_conformance_checks.v0.1"
TELEMETRY_SCHEMA_VERSION = "sno.system_resonance_g4_runner_conformance_telemetry.v0.1"
PENALTY_GRID = [0.000001, 0.0001, 0.01, 1.0, 100.0]
EXPECTED_ROLES = {
    "synthetic_conformance_training": 15,
    "synthetic_conformance_calibration": 9,
    "synthetic_conformance_evaluation_not_g4_primary": 6,
}
PACKAGE_PATHS = {
    "fixture": "synthetic/fixture.json",
    "runner_result": "results/runner_result.json",
    "cost_ledger": "cost/cost_ledger.json",
    "checks": "conformance/checks.json",
    "telemetry": "operations/telemetry.json",
}
REQUIRED_CHECK_IDS = [
    "protocol-bindings",
    "synthetic-only-boundary",
    "exact-complete-package",
    "deterministic-fixture",
    "split-counts-and-namespaces",
    "finite-and-dimensional-inputs",
    "ridge-selection-and-no-refit",
    "direct-replay-fidelity",
    "all-controls-reported",
    "affine-recovery-expectation",
    "dual-profile-cost-emission",
    "adversarial-self-tests",
    "telemetry-redaction",
]
ADVERSARIAL_TEST_IDS = [
    "non_finite_input_rejected",
    "wrong_input_dimension_rejected",
    "wrong_role_count_rejected",
    "post_selection_evaluation_refit_rejected_by_absence",
]
FORBIDDEN_FIXTURE_KEYS = {
    "prompt",
    "prompt_text",
    "logit",
    "logits",
    "hidden_state",
    "hidden_states",
    "model_output",
    "model_outputs",
    "artifact_uri",
    "lab_path",
    "model_cache_path",
}


def canonical_json_sha256(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _safe_relative_path(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{label} must be a trimmed non-empty string")
    path = Path(value)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError(f"{label} must be a safe repository-relative path")
    return path.as_posix()


def _inside(root: Path, relative: str, label: str) -> Path:
    resolved = (root / relative).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label} escapes repository root") from error
    return resolved


def package_symlinks(package_dir: Path) -> list[str]:
    symlinks: list[str] = []
    for root, directory_names, file_names in os.walk(package_dir, followlinks=False):
        root_path = Path(root)
        for name in (*directory_names, *file_names):
            candidate = root_path / name
            if candidate.is_symlink():
                symlinks.append(candidate.relative_to(package_dir).as_posix())
    return sorted(symlinks)


def _walk_keys(value: Any) -> list[str]:
    keys: list[str] = []
    if isinstance(value, Mapping):
        for key, child in value.items():
            keys.append(str(key))
            keys.extend(_walk_keys(child))
    elif isinstance(value, list):
        for child in value:
            keys.extend(_walk_keys(child))
    return keys


def validate_contract(
    contract: Mapping[str, Any],
    *,
    contract_path: Path,
    repo_root: Path,
    producer_repo_root: Path,
) -> dict[str, Any]:
    if sha256_file(contract_path) != EXPECTED_CONTRACT_SHA256:
        raise ValueError("runner conformance contract hash drifted")
    if (
        contract.get("schema_version"),
        contract.get("contract_id"),
        contract.get("contract_status"),
        contract.get("evidence_stage"),
        contract.get("evidence_stage_ceiling"),
        contract.get("claim_classification"),
    ) != (
        CONTRACT_SCHEMA_VERSION,
        "pythia410m-g4-affine-ridge-runner-conformance.v0.1",
        "synthetic_runner_conformance_authorized",
        "E1",
        "E1",
        "synthetic_software_conformance_only_not_shortcut_or_reducibility_evidence",
    ):
        raise ValueError("runner conformance identity or claim boundary drifted")
    expected_top_keys = {
        "schema_version",
        "contract_id",
        "contract_status",
        "evidence_stage",
        "evidence_stage_ceiling",
        "claim_classification",
        "protocol_bindings",
        "conformance_boundary",
        "algorithm_contract",
        "synthetic_fixture_contract",
        "cost_emission_contract",
        "package_contract",
        "gate_policy",
        "execution_readiness",
        "claims_not_supported",
        "stop_conditions",
    }
    if set(contract) != expected_top_keys:
        raise ValueError("runner conformance top-level keys drifted")

    bindings = contract.get("protocol_bindings")
    if not isinstance(bindings, Mapping) or set(bindings) != {
        "base_trial",
        "cost_policy",
    }:
        raise ValueError("runner conformance protocol bindings are incomplete")
    base = bindings["base_trial"]
    cost = bindings["cost_policy"]
    if not isinstance(base, Mapping) or not isinstance(cost, Mapping):
        raise TypeError("protocol bindings must be objects")
    base_path = _inside(
        repo_root,
        _safe_relative_path(base.get("path"), "base protocol path"),
        "base protocol",
    )
    cost_path = _inside(
        repo_root,
        _safe_relative_path(cost.get("path"), "cost protocol path"),
        "cost protocol",
    )
    if (
        base.get("protocol_id") != "pythia410m-g4-affine-ridge-shortcut-trial.v0.1"
        or base.get("sha256")
        != "70d6c86fa7a418b7cabd9c66f8405b89b026164f6a19d794ab5a18495faf90bb"
        or sha256_file(base_path) != base.get("sha256")
        or cost.get("protocol_id") != "pythia410m-g4-affine-ridge-shortcut-trial.v0.2"
        or cost.get("sha256")
        != "5c9520d3935b94dda7f980a1dfe2cbfe8bc4e55ab379c3fee05d8de5bb9215f5"
        or sha256_file(cost_path) != cost.get("sha256")
    ):
        raise ValueError("runner conformance protocol binding failed")
    cost_validation = validate_cost_policy(
        load_json(cost_path),
        protocol_path=cost_path,
        repo_root=repo_root,
        producer_repo_root=producer_repo_root,
        source_cost_ledger_path=None,
    )
    if not cost_validation["valid"] or cost_validation["execution_authorized"]:
        raise ValueError("bound cost policy is invalid or execution-authorized")

    boundary = contract.get("conformance_boundary")
    if not isinstance(boundary, Mapping):
        raise TypeError("conformance boundary must be an object")
    if boundary.get("synthetic_fixture_execution_authorized") is not True:
        raise ValueError("synthetic conformance is not authorized")
    for flag in (
        "model_load_authorized",
        "model_cache_or_weight_access_authorized",
        "neural_geometry_lab_access_authorized",
        "g4_record_generation_authorized",
        "g4_shortcut_training_authorized",
        "primary_evaluation_authorized",
        "replication_authorized",
    ):
        if boundary.get(flag) is not False:
            raise ValueError("runner contract crossed the synthetic-only boundary")
    if any(
        boundary.get(flag) is not True
        for flag in ("outside_git_output_required", "synthetic_namespace_required")
    ):
        raise ValueError("output or namespace safeguard drifted")

    algorithm = contract.get("algorithm_contract")
    if not isinstance(algorithm, Mapping):
        raise TypeError("algorithm contract must be an object")
    if (
        algorithm.get("family_id"),
        algorithm.get("solver"),
        algorithm.get("input_dimension"),
        algorithm.get("design_dimension_with_intercept"),
        algorithm.get("output_dimension"),
        algorithm.get("penalty_grid"),
        algorithm.get("intercept_penalized"),
        algorithm.get("direct_replay_max_absolute_error_tolerance"),
        algorithm.get("finite_values_required"),
    ) != (
        "multi-output-affine-ridge-4x4.v0.1",
        "numpy.linalg.solve",
        4,
        5,
        4,
        PENALTY_GRID,
        False,
        0.0001,
        True,
    ):
        raise ValueError("affine-ridge runner algorithm drifted")
    normalization = algorithm.get("normalization")
    selection = algorithm.get("selection")
    evaluation = algorithm.get("evaluation")
    controls = algorithm.get("controls")
    if not all(
        isinstance(item, Mapping)
        for item in (normalization, selection, evaluation, controls)
    ):
        raise ValueError("runner algorithm subcontracts must be objects")
    if (
        normalization.get("quartile_method"),
        normalization.get("scale_floor"),
        selection.get("evaluation_selection_forbidden"),
        selection.get("post_evaluation_refit_forbidden"),
    ) != ("numpy.quantile_method_linear", 0.000001, True, True):
        raise ValueError("normalization or selection boundary drifted")
    if (
        evaluation.get("role"),
        evaluation.get("group_count"),
        evaluation.get("tolerance"),
        evaluation.get("minimum_groups_within_tolerance"),
        evaluation.get("population_inference_authorized"),
        controls.get("target_permutation_seed"),
    ) != (
        "synthetic_conformance_evaluation_not_g4_primary",
        6,
        0.5,
        5,
        False,
        73021,
    ):
        raise ValueError("evaluation or control contract drifted")

    fixture = contract.get("synthetic_fixture_contract")
    if not isinstance(fixture, Mapping) or (
        fixture.get("seed"),
        fixture.get("namespace_prefix"),
        fixture.get("training_group_count"),
        fixture.get("calibration_group_count"),
        fixture.get("evaluation_group_count"),
        fixture.get("required_adversarial_self_tests"),
    ) != (
        20260801,
        "g4_runner_conformance_synthetic__",
        15,
        9,
        6,
        ADVERSARIAL_TEST_IDS,
    ):
        raise ValueError("synthetic fixture contract drifted")
    if (
        fixture.get("raw_neural_prompts_logits_hidden_states_or_model_outputs_present")
        is not False
    ):
        raise ValueError("synthetic fixture contract contains neural data")

    cost_emission = contract.get("cost_emission_contract")
    profiles = (
        cost_emission.get("resource_profile_templates")
        if isinstance(cost_emission, Mapping)
        else None
    )
    if profiles != [
        {
            "profile_id": "cold_start_fully_burdened_recurring_60",
            "query_count": 60,
            "source_acquisition_allocation_fraction": 1.0,
        },
        {
            "profile_id": "independent_upstream_byproduct_incremental_6",
            "query_count": 6,
            "source_acquisition_allocation_fraction": 0.0,
        },
    ]:
        raise ValueError("resource-profile templates drifted")
    for flag in (
        "both_profiles_required",
        "profile_blending_forbidden",
        "component_rows_required",
        "source_acquisition_cost_must_remain_unresolved_in_conformance",
        "wall_time_memory_io_and_storage_separate_from_flops",
    ):
        if cost_emission.get(flag) is not True:
            raise ValueError(f"cost safeguard drifted: {flag}")
    if cost_emission.get("synthetic_costs_claim_bearing") is not False:
        raise ValueError("synthetic costs cannot be claim-bearing")

    package = contract.get("package_contract")
    gate = contract.get("gate_policy")
    readiness = contract.get("execution_readiness")
    if not all(isinstance(item, Mapping) for item in (package, gate, readiness)):
        raise ValueError("package, gate, and readiness contracts must be objects")
    if package.get("required_artifact_paths") != list(PACKAGE_PATHS.values()):
        raise ValueError("conformance artifact path contract drifted")
    if gate.get("required_checks") != REQUIRED_CHECK_IDS:
        raise ValueError("conformance required checks drifted")
    if readiness.get("g4_execution_authorized") is not False:
        raise ValueError("conformance contract cannot authorize G4")
    blockers = readiness.get("remaining_blockers_after_conformance")
    if not isinstance(blockers, list) or len(blockers) != 6:
        raise ValueError("remaining execution blockers drifted")

    return {
        "valid": True,
        "contract_id": contract["contract_id"],
        "contract_sha256": EXPECTED_CONTRACT_SHA256,
        "bound_cost_policy_valid": True,
        "g4_execution_authorized": False,
    }


def _role_matrix(
    fixture: Mapping[str, Any], role: str, field: str, expected_count: int
) -> np.ndarray:
    rows = fixture.get("rows")
    if not isinstance(rows, list):
        raise TypeError("fixture rows must be an array")
    selected = [
        row for row in rows if isinstance(row, Mapping) and row.get("role") == role
    ]
    if len(selected) != expected_count:
        raise ValueError(f"wrong role count for {role}")
    matrix = np.asarray([row.get(field) for row in selected], dtype=np.float64)
    if matrix.shape != (expected_count, 4):
        raise ValueError(f"wrong {field} dimension for {role}")
    if not np.isfinite(matrix).all():
        raise ValueError(f"non-finite {field} for {role}")
    return matrix


def _normalizer(values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    location = np.median(values, axis=0)
    quartiles = np.quantile(values, [0.25, 0.75], axis=0, method="linear")
    scale = np.maximum(quartiles[1] - quartiles[0], 1e-6)
    return location, scale


def _normalized(
    values: np.ndarray, location: np.ndarray, scale: np.ndarray
) -> np.ndarray:
    result = (values - location) / scale
    if not np.isfinite(result).all():
        raise ValueError("normalization produced non-finite values")
    return result


def _fit(inputs: np.ndarray, targets: np.ndarray, penalty: float) -> np.ndarray:
    design = np.column_stack([np.ones(inputs.shape[0]), inputs])
    regularizer = np.diag([0.0, 1.0, 1.0, 1.0, 1.0])
    coefficient = np.linalg.solve(
        design.T @ design + penalty * regularizer,
        design.T @ targets,
    )
    if coefficient.shape != (5, 4) or not np.isfinite(coefficient).all():
        raise ValueError("independent ridge solution is invalid")
    return coefficient


def _prediction(inputs: np.ndarray, coefficient: np.ndarray) -> np.ndarray:
    value = np.column_stack([np.ones(inputs.shape[0]), inputs]) @ coefficient
    if value.ndim != 2 or value.shape[1] != 4 or not np.isfinite(value).all():
        raise ValueError("independent prediction is invalid")
    return value


def _errors(prediction: np.ndarray, target: np.ndarray) -> dict[str, Any]:
    component_absolute = np.abs(prediction - target)
    group_rmse = np.sqrt(np.mean(np.square(prediction - target), axis=1))
    return {
        "macro_error": float(np.mean(group_rmse)),
        "group_rmse": group_rmse.tolist(),
        "component_absolute_errors": component_absolute.tolist(),
    }


def _fit_select(
    train_x: np.ndarray,
    train_y: np.ndarray,
    calibration_x: np.ndarray,
    calibration_y: np.ndarray,
    evaluation_x: np.ndarray,
    evaluation_y: np.ndarray,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    coefficients: dict[float, np.ndarray] = {}
    for penalty in PENALTY_GRID:
        coefficient = _fit(train_x, train_y, penalty)
        coefficients[penalty] = coefficient
        error = _errors(_prediction(calibration_x, coefficient), calibration_y)
        rows.append({"penalty": penalty, "macro_error": error["macro_error"]})
    selected = min(rows, key=lambda item: (item["macro_error"], item["penalty"]))
    coefficient = coefficients[float(selected["penalty"])]
    return {
        "penalty_calibration": rows,
        "selected_penalty": selected["penalty"],
        "selected_coefficients": coefficient.tolist(),
        "evaluation": _errors(_prediction(evaluation_x, coefficient), evaluation_y),
    }


def independently_recompute_result(
    fixture: Mapping[str, Any], contract: Mapping[str, Any]
) -> dict[str, Any]:
    train_role, calibration_role, evaluation_role = EXPECTED_ROLES
    train_count, calibration_count, evaluation_count = EXPECTED_ROLES.values()
    train_x = _role_matrix(fixture, train_role, "input_vector", train_count)
    train_y = _role_matrix(fixture, train_role, "target_vector", train_count)
    calibration_x = _role_matrix(
        fixture, calibration_role, "input_vector", calibration_count
    )
    calibration_y = _role_matrix(
        fixture, calibration_role, "target_vector", calibration_count
    )
    evaluation_x = _role_matrix(
        fixture, evaluation_role, "input_vector", evaluation_count
    )
    evaluation_y = _role_matrix(
        fixture, evaluation_role, "target_vector", evaluation_count
    )

    input_location, input_scale = _normalizer(train_x)
    target_location, target_scale = _normalizer(train_y)
    ntx = _normalized(train_x, input_location, input_scale)
    ncx = _normalized(calibration_x, input_location, input_scale)
    nex = _normalized(evaluation_x, input_location, input_scale)
    nty = _normalized(train_y, target_location, target_scale)
    ncy = _normalized(calibration_y, target_location, target_scale)
    ney = _normalized(evaluation_y, target_location, target_scale)

    candidate = _fit_select(ntx, nty, ncx, ncy, nex, ney)
    candidate_error = candidate["evaluation"]["macro_error"]
    training_mean = _errors(
        np.repeat(np.mean(nty, axis=0, keepdims=True), evaluation_count, axis=0), ney
    )
    persistence = _errors(nex, ney)
    permutation_rng = np.random.default_rng(73021)
    train_permutation = permutation_rng.permutation(train_count)
    calibration_permutation = permutation_rng.permutation(calibration_count)
    permutation = _fit_select(
        ntx,
        nty[train_permutation],
        ncx,
        ncy[calibration_permutation],
        nex,
        ney,
    )
    flat_train = _role_matrix(fixture, train_role, "flat_feature_vector", train_count)
    flat_calibration = _role_matrix(
        fixture, calibration_role, "flat_feature_vector", calibration_count
    )
    flat_evaluation = _role_matrix(
        fixture, evaluation_role, "flat_feature_vector", evaluation_count
    )
    flat_location, flat_scale = _normalizer(flat_train)
    flat = _fit_select(
        _normalized(flat_train, flat_location, flat_scale),
        nty,
        _normalized(flat_calibration, flat_location, flat_scale),
        ncy,
        _normalized(flat_evaluation, flat_location, flat_scale),
        ney,
    )
    targets = np.vstack([train_y, calibration_y, evaluation_y])
    replay = np.vstack(
        [
            _role_matrix(fixture, train_role, "direct_replay_vector", train_count),
            _role_matrix(
                fixture, calibration_role, "direct_replay_vector", calibration_count
            ),
            _role_matrix(
                fixture, evaluation_role, "direct_replay_vector", evaluation_count
            ),
        ]
    )
    replay_error = float(np.max(np.abs(targets - replay)))
    group_errors = candidate["evaluation"]["group_rmse"]
    within = sum(error <= 0.5 for error in group_errors)
    predictive = bool(
        replay_error <= 0.0001
        and candidate_error <= 0.5
        and within >= 5
        and candidate_error < training_mean["macro_error"]
        and candidate_error < permutation["evaluation"]["macro_error"]
    )
    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "fixture_id": fixture["fixture_id"],
        "normalization": {
            "quartile_method": "numpy.quantile_method_linear",
            "input_location": input_location.tolist(),
            "input_scale": input_scale.tolist(),
            "target_location": target_location.tolist(),
            "target_scale": target_scale.tolist(),
            "flat_feature_location": flat_location.tolist(),
            "flat_feature_scale": flat_scale.tolist(),
            "fit_role": train_role,
        },
        "candidate": candidate,
        "controls": {
            "training_mean": training_mean,
            "layer12_persistence": persistence,
            "target_permutation": {
                **permutation,
                "seed": 73021,
                "training_permutation_sha256": canonical_json_sha256(
                    train_permutation.tolist()
                ),
                "calibration_permutation_sha256": canonical_json_sha256(
                    calibration_permutation.tolist()
                ),
            },
            "flat_feature_ablation": flat,
        },
        "direct_replay": {
            "max_absolute_error": replay_error,
            "tolerance": 0.0001,
            "passed": replay_error <= 0.0001,
        },
        "synthetic_gate": {
            "outcome": (
                "synthetic_affine_recovery_path_passed"
                if predictive
                else "synthetic_no_affine_recovery"
            ),
            "groups_within_tolerance": within,
            "required_groups_within_tolerance": 5,
            "predictive_path_expectation_passed": predictive,
            "learned_affine_attribution_expectation_passed": candidate_error
            < persistence["macro_error"],
            "geometry_specific_interpretation_expectation_passed": candidate_error
            < flat["evaluation"]["macro_error"],
            "g4_scientific_gate_evaluated": False,
        },
        "selection_audit": {
            "selection_role": calibration_role,
            "evaluation_role": evaluation_role,
            "evaluation_used_for_selection": False,
            "post_selection_refit_performed": False,
            "all_penalties_reported": True,
        },
        "claim_classification": "synthetic_affine_recovery_path_only_not_neural_shortcut_evidence",
    }


def independently_recompute_cost(contract: Mapping[str, Any]) -> dict[str, Any]:
    cost = contract["cost_emission_contract"]
    dimensions = cost["dimensions"]
    n_train = dimensions["training_groups"]
    n_calibration = dimensions["calibration_groups"]
    n_evaluation = dimensions["evaluation_groups"]
    design = dimensions["design_dimension"]
    output = dimensions["output_dimension"]
    count = dimensions["penalty_count"]
    fit_each = (
        2 * n_train * design * design
        + (2 / 3) * design**3
        + 2 * n_train * design * output
        + 2 * design * design * output
    )
    calibration = 2 * count * n_calibration * design * output
    evaluation = 2 * n_evaluation * design * output
    profiles = []
    for profile in cost["resource_profile_templates"]:
        profiles.append(
            {
                **profile,
                "eligibility_status": (
                    "not_applicable_cold_start"
                    if profile["profile_id"].startswith("cold_start")
                    else "unavailable_not_adjudicated"
                ),
                "source_acquisition_flop_estimate": None,
                "total_flop_estimate": None,
                "shortcut_gain": None,
                "claim_status": "not_evaluated_conformance_only",
            }
        )
    return {
        "schema_version": cost["schema_version"],
        "estimator_version": cost["estimator_version"],
        "primary_unit": "flop_estimate",
        "component_rows": [
            {
                "component": "ridge_fit_per_penalty",
                "formula": cost["ridge_fit_formula_per_penalty"],
                "multiplicity": count,
                "flop_estimate_each": fit_each,
                "flop_estimate_total": count * fit_each,
                "executed_on_synthetic_fixture": True,
            },
            {
                "component": "calibration_inference_all_penalties",
                "formula": cost["calibration_inference_formula"],
                "multiplicity": 1,
                "flop_estimate_each": calibration,
                "flop_estimate_total": calibration,
                "executed_on_synthetic_fixture": True,
            },
            {
                "component": "evaluation_inference_selected_penalty",
                "formula": cost["evaluation_inference_formula"],
                "multiplicity": 1,
                "flop_estimate_each": evaluation,
                "flop_estimate_total": evaluation,
                "executed_on_synthetic_fixture": True,
            },
            {
                "component": "source_acquisition_and_target_generation",
                "formula": "resolved only from a future byte-bound G4 execution ledger",
                "multiplicity": 1,
                "flop_estimate_each": None,
                "flop_estimate_total": None,
                "executed_on_synthetic_fixture": False,
            },
        ],
        "resource_profiles": profiles,
        "both_profiles_reported": True,
        "profiles_blended": False,
        "source_acquisition_cost_unresolved": True,
        "synthetic_costs_claim_bearing": False,
        "wall_time_memory_io_storage_combined_with_flops": False,
        "claim_classification": "cost_formula_conformance_only_not_shortcut_gain",
    }


def validate_package(
    *,
    package_dir: Path,
    contract: Mapping[str, Any],
    contract_path: Path,
    repo_root: Path,
    producer_repo_root: Path,
    require_manifest_mtime: bool = True,
) -> dict[str, Any]:
    package_dir = package_dir.resolve()
    symlinks = package_symlinks(package_dir)
    if symlinks:
        raise ValueError(
            "runner conformance package contains symlinks and was rejected before content read: "
            + ", ".join(symlinks)
        )
    contract_validation = validate_contract(
        contract,
        contract_path=contract_path,
        repo_root=repo_root,
        producer_repo_root=producer_repo_root,
    )
    manifest_path = package_dir / "package_manifest.json"
    if not manifest_path.is_file():
        raise ValueError("runner conformance package manifest is missing")
    expected_files = set(PACKAGE_PATHS.values()) | {"package_manifest.json"}
    observed_files = {
        path.relative_to(package_dir).as_posix()
        for path in package_dir.rglob("*")
        if path.is_file()
    }
    if observed_files != expected_files:
        raise ValueError("runner conformance package file set is not exact")
    manifest = load_json(manifest_path)
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, Mapping) or set(artifacts) != set(PACKAGE_PATHS):
        raise ValueError("runner conformance artifact map is incomplete")
    for role, relative in PACKAGE_PATHS.items():
        item = artifacts.get(role)
        path = package_dir / relative
        if (
            not isinstance(item, Mapping)
            or item.get("path") != relative
            or not path.is_file()
            or item.get("sha256") != sha256_file(path)
            or item.get("size_bytes") != path.stat().st_size
        ):
            raise ValueError(f"runner conformance artifact binding failed: {role}")
    if (
        manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION
        or manifest.get("package_schema_version") != PACKAGE_SCHEMA_VERSION
        or manifest.get("contract_id") != contract["contract_id"]
        or manifest.get("contract_sha256") != contract_validation["contract_sha256"]
        or manifest.get("complete") is not True
        or manifest.get("atomic_publish") is not True
        or manifest.get("manifest_written_last") is not True
        or manifest.get("synthetic_only") is not True
        or manifest.get("model_or_g4_data_accessed") is not False
        or manifest.get("g4_execution_authorized") is not False
    ):
        raise ValueError("runner conformance manifest boundary drifted")
    if require_manifest_mtime:
        if not all(
            manifest_path.stat().st_mtime_ns
            >= (package_dir / relative).stat().st_mtime_ns
            for relative in PACKAGE_PATHS.values()
        ):
            raise ValueError("runner conformance manifest was not written last")

    fixture = load_json(package_dir / PACKAGE_PATHS["fixture"])
    if (
        fixture.get("schema_version") != FIXTURE_SCHEMA_VERSION
        or fixture.get("fixture_id")
        != contract["synthetic_fixture_contract"]["fixture_id"]
        or fixture.get("seed") != 20260801
        or fixture.get("namespace_prefix") != "g4_runner_conformance_synthetic__"
        or fixture.get("raw_neural_data_present") is not False
    ):
        raise ValueError("synthetic fixture identity or boundary drifted")
    rows = fixture.get("rows")
    if not isinstance(rows, list) or len(rows) != 30:
        raise ValueError("synthetic fixture must contain exactly 30 rows")
    role_counts = Counter(row.get("role") for row in rows if isinstance(row, Mapping))
    if dict(role_counts) != EXPECTED_ROLES:
        raise ValueError("synthetic fixture role counts drifted")
    if any(
        not isinstance(row, Mapping)
        or not str(row.get("group_id", "")).startswith(
            "g4_runner_conformance_synthetic__"
        )
        or set(_walk_keys(row)) & FORBIDDEN_FIXTURE_KEYS
        for row in rows
    ):
        raise ValueError("fixture crossed the synthetic namespace or payload boundary")

    result = load_json(package_dir / PACKAGE_PATHS["runner_result"])
    independently_replayed = independently_recompute_result(fixture, contract)
    if canonical_json_sha256(result) != canonical_json_sha256(independently_replayed):
        raise ValueError("independent synthetic runner replay mismatch")
    if (
        result.get("schema_version") != RESULT_SCHEMA_VERSION
        or result["synthetic_gate"]["predictive_path_expectation_passed"] is not True
        or result["synthetic_gate"]["g4_scientific_gate_evaluated"] is not False
        or result["selection_audit"]["evaluation_used_for_selection"] is not False
        or result["selection_audit"]["post_selection_refit_performed"] is not False
    ):
        raise ValueError("synthetic runner result failed its bounded expectation")

    cost = load_json(package_dir / PACKAGE_PATHS["cost_ledger"])
    expected_cost = independently_recompute_cost(contract)
    if canonical_json_sha256(cost) != canonical_json_sha256(expected_cost):
        raise ValueError("independent cost-formula replay mismatch")
    if (
        cost.get("both_profiles_reported") is not True
        or cost.get("profiles_blended") is not False
        or cost.get("source_acquisition_cost_unresolved") is not True
        or cost.get("synthetic_costs_claim_bearing") is not False
        or cost["resource_profiles"][1]["eligibility_status"]
        != "unavailable_not_adjudicated"
        or any(
            profile.get("total_flop_estimate") is not None
            for profile in cost["resource_profiles"]
        )
    ):
        raise ValueError("cost profile claim or eligibility boundary drifted")

    checks = load_json(package_dir / PACKAGE_PATHS["checks"])
    check_rows = checks.get("checks")
    if (
        checks.get("schema_version") != CHECKS_SCHEMA_VERSION
        or checks.get("required_check_ids") != REQUIRED_CHECK_IDS
        or not isinstance(check_rows, list)
        or [row.get("check_id") for row in check_rows] != REQUIRED_CHECK_IDS
        or any(row.get("status") != "pass" for row in check_rows)
        or checks.get("all_required_checks_passed") is not True
        or checks.get("g4_execution_authorized") is not False
        or [row.get("test_id") for row in checks.get("adversarial_self_tests", [])]
        != ADVERSARIAL_TEST_IDS
        or any(
            row.get("status") != "pass"
            for row in checks.get("adversarial_self_tests", [])
        )
    ):
        raise ValueError("producer checks are incomplete or inconsistent")

    telemetry = load_json(package_dir / PACKAGE_PATHS["telemetry"])
    if (
        telemetry.get("schema_version") != TELEMETRY_SCHEMA_VERSION
        or telemetry.get("model_loaded") is not False
        or telemetry.get("model_cache_or_weights_accessed") is not False
        or telemetry.get("neural_geometry_lab_accessed") is not False
        or telemetry.get("g4_records_accessed_or_generated") is not False
        or telemetry.get("raw_prompts_logits_hidden_states_or_model_outputs_present")
        is not False
        or telemetry.get("wall_time_memory_io_storage_combined_with_flops") is not False
    ):
        raise ValueError("operational telemetry crossed the conformance boundary")

    return {
        "schema_version": VALIDATION_SCHEMA_VERSION,
        "valid": True,
        "package_id": manifest["package_id"],
        "contract_id": contract["contract_id"],
        "contract_sha256": contract_validation["contract_sha256"],
        "producer_required_checks_passed": len(REQUIRED_CHECK_IDS),
        "independent_numeric_replay_passed": True,
        "dual_profile_cost_emission_passed": True,
        "synthetic_affine_recovery_path_passed": True,
        "g4_execution_authorized": False,
        "manifest_mtime_policy": (
            "required_live_package"
            if require_manifest_mtime
            else "not_recoverable_from_git_checkout"
        ),
        "remaining_readiness_blockers": contract["execution_readiness"][
            "remaining_blockers_after_conformance"
        ],
        "inspection_scope": {
            "model_loaded": False,
            "model_weights_read": False,
            "neural_lab_read": False,
            "g4_records_read_or_generated": False,
            "primary_or_replication_opened": False,
        },
        "claim_boundary": "E1 producer and independent-consumer synthetic runner conformance only; no neural shortcut, reducibility, resonance, transfer, scaling, or allometry evidence",
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Independently validate a synthetic-only G4 runner conformance package."
    )
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--producer-repo-root", type=Path, required=True)
    parser.add_argument("--package-dir", type=Path, required=True)
    parser.add_argument(
        "--git-reference",
        action="store_true",
        help=(
            "Validate a committed reference package without relying on "
            "filesystem mtimes that Git does not preserve."
        ),
    )
    args = parser.parse_args(argv)
    try:
        contract_path = args.contract.resolve()
        repo_root = contract_path.parents[1]
        result = validate_package(
            package_dir=args.package_dir,
            contract=load_json(contract_path),
            contract_path=contract_path,
            repo_root=repo_root,
            producer_repo_root=args.producer_repo_root.resolve(),
            require_manifest_mtime=not args.git_reference,
        )
    except (
        OSError,
        TypeError,
        ValueError,
        np.linalg.LinAlgError,
        json.JSONDecodeError,
    ) as error:
        print(
            json.dumps(
                {
                    "schema_version": VALIDATION_SCHEMA_VERSION,
                    "valid": False,
                    "g4_execution_authorized": False,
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
