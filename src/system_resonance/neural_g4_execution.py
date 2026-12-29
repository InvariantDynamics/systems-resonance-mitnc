"""Fail-closed preflight and independent validation for the G4 one-shot trial."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
import os
from pathlib import Path
import subprocess
from typing import Any, Mapping, Sequence

import numpy as np

from system_resonance.neural_model_snapshot_attestation import (
    validate_package as validate_attestation_package,
)
from system_resonance.neural_shortcut_runner_conformance import (
    _errors,
    _fit_select as _fit_select_evaluate,
    _normalizer as _fit_normalizer,
    _normalized as _normalize,
    validate_package as validate_runner_conformance_package,
)


PROTOCOL_SCHEMA_VERSION = "neural-shortcut-trial-execution.v0.3"
PREFLIGHT_SCHEMA_VERSION = "system-resonance-neural-g4-execution-preflight.v0.1"
VALIDATION_SCHEMA_VERSION = "system-resonance-neural-g4-execution-validation.v0.1"
MANIFEST_SCHEMA_VERSION = "sno.system_resonance_g4_execution_manifest.v0.1"
RESULT_SCHEMA_VERSION = "sno.system_resonance_g4_primary_result.v0.1"
COST_SCHEMA_VERSION = "sno.system_resonance_g4_cost_ledger.v0.1"
CHECKS_SCHEMA_VERSION = "sno.system_resonance_g4_execution_checks.v0.1"
EXPECTED_ROLE_COUNTS = {
    "shortcut_training": 15,
    "shortcut_calibration": 9,
    "primary_evaluation": 6,
}
PACKAGE_PATHS = {
    "assignment_lock": "split/assignment_lock.json",
    "records": "records/group_records.jsonl",
    "primary_result": "results/primary_result.json",
    "cost_ledger": "cost/cost_ledger.json",
    "checks": "conformance/checks.json",
    "provenance": "provenance/provenance.json",
    "telemetry": "operations/telemetry.json",
}
REQUIRED_CHECK_IDS = [
    "execution-binding-preflight",
    "pre-model-load-split-lock",
    "frozen-roster-and-role-counts",
    "replication-remained-unopened",
    "finite-four-vector-records",
    "direct-replay-fidelity",
    "training-only-normalization",
    "calibration-only-selection-and-no-refit",
    "all-controls-reported",
    "dual-profile-cost-reporting",
    "continuous-complete-primary-reporting",
    "exact-complete-package",
    "telemetry-and-claim-boundary",
]
ANALYSIS_REPLAY_RELATIVE_TOLERANCE = 1e-12
ANALYSIS_REPLAY_ABSOLUTE_TOLERANCE = 1e-12


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object at {path}")
    return value


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        value = json.loads(line)
        if not isinstance(value, dict):
            raise ValueError(f"expected JSON object row at {path}")
        rows.append(value)
    return rows


def sha256_file(path: Path) -> str:
    import hashlib

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: Any) -> str:
    import hashlib

    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def numerically_equivalent_analysis(
    observed: Any,
    expected: Any,
    *,
    relative_tolerance: float = ANALYSIS_REPLAY_RELATIVE_TOLERANCE,
    absolute_tolerance: float = ANALYSIS_REPLAY_ABSOLUTE_TOLERANCE,
) -> bool:
    """Compare a replay across numerical backends without weakening its gates."""

    if isinstance(observed, bool) or isinstance(expected, bool):
        return type(observed) is bool and type(expected) is bool and observed is expected
    if isinstance(observed, int) or isinstance(expected, int):
        return type(observed) is int and type(expected) is int and observed == expected
    if isinstance(observed, float) or isinstance(expected, float):
        if not isinstance(observed, (int, float)) or not isinstance(
            expected, (int, float)
        ):
            return False
        observed_float = float(observed)
        expected_float = float(expected)
        return bool(
            math.isfinite(observed_float)
            and math.isfinite(expected_float)
            and math.isclose(
                observed_float,
                expected_float,
                rel_tol=relative_tolerance,
                abs_tol=absolute_tolerance,
            )
        )
    if isinstance(observed, Mapping) or isinstance(expected, Mapping):
        if not isinstance(observed, Mapping) or not isinstance(expected, Mapping):
            return False
        return set(observed) == set(expected) and all(
            numerically_equivalent_analysis(
                observed[key],
                expected[key],
                relative_tolerance=relative_tolerance,
                absolute_tolerance=absolute_tolerance,
            )
            for key in expected
        )
    if isinstance(observed, list) or isinstance(expected, list):
        if not isinstance(observed, list) or not isinstance(expected, list):
            return False
        return len(observed) == len(expected) and all(
            numerically_equivalent_analysis(
                observed_item,
                expected_item,
                relative_tolerance=relative_tolerance,
                absolute_tolerance=absolute_tolerance,
            )
            for observed_item, expected_item in zip(observed, expected, strict=True)
        )
    return type(observed) is type(expected) and observed == expected


def write_json_atomic_new(path: Path, value: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(value, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
    except Exception:
        try:
            path.unlink()
        except FileNotFoundError:
            pass
        raise


def _git(repo_root: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", *args], cwd=repo_root, check=True, capture_output=True, text=True
    )
    return completed.stdout.strip()


def _require_sha256(value: Any, label: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 64
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise ValueError(f"{label} must be a lowercase SHA-256 digest")
    return value


def _require_commit(value: Any, label: str) -> str:
    if (
        not isinstance(value, str)
        or len(value) != 40
        or any(character not in "0123456789abcdef" for character in value)
    ):
        raise ValueError(f"{label} must be a full lowercase Git commit")
    return value


def _inside(root: Path, relative: Any, label: str) -> Path:
    if not isinstance(relative, str):
        raise ValueError(f"{label} path must be text")
    requested = Path(relative)
    if requested.is_absolute() or ".." in requested.parts:
        raise ValueError(f"{label} path must be repository-relative")
    resolved = (root / requested).resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label} path escapes repository root") from error
    return resolved


def _package_symlinks(package_dir: Path) -> list[str]:
    found: list[str] = []
    for root, directories, files in os.walk(package_dir, followlinks=False):
        base = Path(root)
        for name in (*directories, *files):
            path = base / name
            if path.is_symlink():
                found.append(path.relative_to(package_dir).as_posix())
    return sorted(found)


def _assert_outside(path: Path, repo_root: Path, label: str) -> None:
    resolved = path.resolve()
    try:
        resolved.relative_to(repo_root.resolve())
    except ValueError:
        return
    raise ValueError(f"{label} must remain outside Git: {resolved}")


def validate_protocol_structure(protocol: Mapping[str, Any]) -> None:
    if (
        protocol.get("schema_version") != PROTOCOL_SCHEMA_VERSION
        or protocol.get("protocol_id")
        != "pythia410m-g4-affine-ridge-shortcut-trial.v0.3"
        or protocol.get("contract_status")
        != "one_shot_primary_execution_authorized"
        or protocol.get("evidence_stage") != "E1"
        or protocol.get("evidence_stage_ceiling") != "E2"
    ):
        raise ValueError("unsupported G4 execution protocol identity")
    authorization = protocol.get("authorization")
    if not isinstance(authorization, Mapping):
        raise ValueError("authorization must be an object")
    for flag in (
        "execution_authorized",
        "model_load_authorized",
        "data_generation_authorized",
        "shortcut_training_authorized",
        "primary_evaluation_authorized",
        "explicit_one_shot_primary_authorization",
        "authorization_consumed_on_model_load_attempt",
    ):
        if authorization.get(flag) is not True:
            raise ValueError(f"required execution authorization is false: {flag}")
    for flag in ("replication_authorized", "retry_under_same_protocol_authorized"):
        if authorization.get(flag) is not False:
            raise ValueError(f"forbidden execution authorization is true: {flag}")
    if authorization.get("authorized_by") != "Zac Nickens":
        raise ValueError("one-shot authorization actor drifted")
    if not str(authorization.get("one_shot_run_id", "")).startswith(
        "pythia410m-g4-primary-"
    ):
        raise ValueError("one-shot run ID is invalid")
    design = protocol.get("frozen_design")
    if not isinstance(design, Mapping):
        raise ValueError("frozen_design must be an object")
    if (
        design.get("roster_group_count") != 34
        or design.get("generated_group_count") != 30
        or design.get("primary_group_count") != 6
        or design.get("replication_group_count") != 4
        or design.get("replication_opened") is not False
        or design.get("penalty_grid") != [0.000001, 0.0001, 0.01, 1.0, 100.0]
        or design.get("primary_tolerance") != 0.5
        or design.get("minimum_primary_groups_within_tolerance") != 5
        or design.get("target_permutation_seed") != 73021
    ):
        raise ValueError("frozen trial design drifted")
    profile = protocol.get("resource_profile_binding")
    if not isinstance(profile, Mapping):
        raise ValueError("resource_profile_binding must be an object")
    if (
        profile.get("cold_start_query_count") != 60
        or profile.get("byproduct_profile_status")
        != "unavailable_g4_requested_generation"
        or profile.get("both_profiles_must_be_reported") is not True
        or profile.get("profile_blending_forbidden") is not True
    ):
        raise ValueError("resource-profile binding drifted")


def _verify_repo_binding(
    *, binding: Mapping[str, Any], repo_root: Path, label: str
) -> dict[str, str]:
    commit = _require_commit(binding.get("merged_commit"), f"{label} commit")
    implementation_relative = binding.get("implementation_path")
    implementation = _inside(repo_root, implementation_relative, label)
    expected_sha = _require_sha256(
        binding.get("implementation_sha256"), f"{label} implementation hash"
    )
    if sha256_file(implementation) != expected_sha:
        raise ValueError(f"{label} implementation worktree hash drifted")
    remote_main = _git(repo_root, "rev-parse", "origin/main")
    if subprocess.run(
        ["git", "merge-base", "--is-ancestor", commit, remote_main],
        cwd=repo_root,
        check=False,
    ).returncode != 0:
        raise ValueError(f"{label} commit is not merged into origin/main")
    committed_bytes = subprocess.run(
        ["git", "show", f"{commit}:{implementation_relative}"],
        cwd=repo_root,
        check=True,
        capture_output=True,
    ).stdout
    import hashlib

    if hashlib.sha256(committed_bytes).hexdigest() != expected_sha:
        raise ValueError(f"{label} merged implementation hash drifted")
    if _git(repo_root, "status", "--porcelain"):
        raise ValueError(f"{label} worktree must be clean before execution")
    return {
        "merged_commit": commit,
        "origin_main": remote_main,
        "implementation_path": str(implementation_relative),
        "implementation_sha256": expected_sha,
    }


def _verify_repo_artifact_binding(
    *, binding: Mapping[str, Any], repo_root: Path, label: str
) -> dict[str, str]:
    path = _inside(repo_root, binding.get("path"), label)
    expected = _require_sha256(binding.get("sha256"), f"{label} hash")
    if not path.is_file() or sha256_file(path) != expected:
        raise ValueError(f"{label} repository binding failed")
    return {"path": str(binding["path"]), "sha256": expected}


def build_preflight(
    *,
    protocol_path: Path,
    producer_repo_root: Path,
    consumer_repo_root: Path,
    attestation_package: Path,
    runner_conformance_package: Path,
    cache_root: Path,
    require_reference_package_mtime: bool = True,
) -> dict[str, Any]:
    protocol_path = protocol_path.resolve()
    producer_repo_root = producer_repo_root.resolve()
    consumer_repo_root = consumer_repo_root.resolve()
    protocol = load_json(protocol_path)
    validate_protocol_structure(protocol)
    protocol_sha256 = sha256_file(protocol_path)

    predecessors = protocol.get("predecessor_bindings")
    if not isinstance(predecessors, Mapping):
        raise ValueError("predecessor_bindings must be an object")
    verified_predecessors = {
        label: _verify_repo_artifact_binding(
            binding=binding,
            repo_root=consumer_repo_root,
            label=label,
        )
        for label, binding in predecessors.items()
        if isinstance(binding, Mapping)
    }
    if set(verified_predecessors) != {
        "base_trial",
        "cost_policy",
        "runner_conformance_contract",
        "model_attestation_contract",
        "model_attestation_reference",
    }:
        raise ValueError("predecessor binding set is incomplete")

    sources = protocol.get("source_bindings")
    if not isinstance(sources, Mapping):
        raise ValueError("source_bindings must be an object")
    producer = _verify_repo_binding(
        binding=sources["producer"], repo_root=producer_repo_root, label="producer"
    )
    consumer = _verify_repo_binding(
        binding=sources["consumer"], repo_root=consumer_repo_root, label="consumer"
    )

    model_binding = protocol.get("model_snapshot_binding")
    if not isinstance(model_binding, Mapping):
        raise ValueError("model_snapshot_binding must be an object")
    attestation_manifest = attestation_package / "package_manifest.json"
    if sha256_file(attestation_manifest) != model_binding.get("manifest_sha256"):
        raise ValueError("model attestation manifest hash drifted")
    attestation_contract_path = _inside(
        consumer_repo_root,
        predecessors["model_attestation_contract"]["path"],
        "model attestation contract",
    )
    attestation_validation = validate_attestation_package(
        package_dir=attestation_package,
        cache_root=cache_root,
        contract=load_json(attestation_contract_path),
        contract_path=attestation_contract_path,
        repo_root=consumer_repo_root,
        require_manifest_mtime=require_reference_package_mtime,
    )
    if (
        not attestation_validation["valid"]
        or attestation_validation["package_id"] != model_binding.get("package_id")
    ):
        raise ValueError("model snapshot attestation did not independently validate")

    conformance_binding = protocol.get("runner_conformance_binding")
    if not isinstance(conformance_binding, Mapping):
        raise ValueError("runner_conformance_binding must be an object")
    conformance_manifest = runner_conformance_package / "package_manifest.json"
    if sha256_file(conformance_manifest) != conformance_binding.get("manifest_sha256"):
        raise ValueError("runner conformance manifest hash drifted")
    conformance_contract_path = _inside(
        consumer_repo_root,
        predecessors["runner_conformance_contract"]["path"],
        "runner conformance contract",
    )
    conformance_validation = validate_runner_conformance_package(
        package_dir=runner_conformance_package,
        contract=load_json(conformance_contract_path),
        contract_path=conformance_contract_path,
        repo_root=consumer_repo_root,
        producer_repo_root=producer_repo_root,
        require_manifest_mtime=require_reference_package_mtime,
    )
    if (
        not conformance_validation["valid"]
        or conformance_validation["package_id"]
        != conformance_binding.get("package_id")
    ):
        raise ValueError("runner conformance package did not independently validate")

    receipt_without_hash = {
        "schema_version": PREFLIGHT_SCHEMA_VERSION,
        "valid": True,
        "protocol_id": protocol["protocol_id"],
        "protocol_sha256": protocol_sha256,
        "one_shot_run_id": protocol["authorization"]["one_shot_run_id"],
        "execution_authorized": True,
        "replication_authorized": False,
        "retry_under_same_protocol_authorized": False,
        "source_bindings": {"producer": producer, "consumer": consumer},
        "predecessor_bindings": verified_predecessors,
        "model_attestation": {
            "package_id": attestation_validation["package_id"],
            "manifest_sha256": model_binding["manifest_sha256"],
            "exact_file_count": attestation_validation["exact_file_count"],
            "total_size_bytes": attestation_validation["total_size_bytes"],
            "independent_validation_passed": True,
        },
        "runner_conformance": {
            "package_id": conformance_validation["package_id"],
            "manifest_sha256": conformance_binding["manifest_sha256"],
            "independent_validation_passed": True,
        },
        "byproduct_profile_status": "unavailable_g4_requested_generation",
        "primary_opened": False,
        "replication_opened": False,
        "claim_classification": "execution_preflight_not_scientific_evidence",
    }
    return {
        **receipt_without_hash,
        "receipt_sha256": canonical_sha256(receipt_without_hash),
    }


def _matrix(
    records: Sequence[Mapping[str, Any]], role: str, field: str, count: int
) -> np.ndarray:
    rows = [row for row in records if row.get("role") == role]
    values = np.asarray([row.get(field) for row in rows], dtype=np.float64)
    if len(rows) != count or values.shape != (count, 4) or not np.isfinite(values).all():
        raise ValueError(f"invalid {role} {field} matrix")
    return values


def independently_analyze(records: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    train_x = _matrix(records, "shortcut_training", "input_vector", 15)
    train_y = _matrix(records, "shortcut_training", "target_vector", 15)
    calibration_x = _matrix(records, "shortcut_calibration", "input_vector", 9)
    calibration_y = _matrix(records, "shortcut_calibration", "target_vector", 9)
    primary_x = _matrix(records, "primary_evaluation", "input_vector", 6)
    primary_y = _matrix(records, "primary_evaluation", "target_vector", 6)
    flat_train = _matrix(records, "shortcut_training", "flat_feature_vector", 15)
    flat_calibration = _matrix(records, "shortcut_calibration", "flat_feature_vector", 9)
    flat_primary = _matrix(records, "primary_evaluation", "flat_feature_vector", 6)
    input_location, input_scale = _fit_normalizer(train_x)
    target_location, target_scale = _fit_normalizer(train_y)
    train_xn = _normalize(train_x, input_location, input_scale)
    calibration_xn = _normalize(calibration_x, input_location, input_scale)
    primary_xn = _normalize(primary_x, input_location, input_scale)
    train_yn = _normalize(train_y, target_location, target_scale)
    calibration_yn = _normalize(calibration_y, target_location, target_scale)
    primary_yn = _normalize(primary_y, target_location, target_scale)
    candidate = _fit_select_evaluate(
        train_xn, train_yn, calibration_xn, calibration_yn, primary_xn, primary_yn
    )
    training_mean = _errors(
        np.repeat(np.mean(train_yn, axis=0, keepdims=True), 6, axis=0), primary_yn
    )
    persistence = _errors(primary_xn, primary_yn)
    rng = np.random.default_rng(73021)
    train_permutation = rng.permutation(15)
    calibration_permutation = rng.permutation(9)
    target_permutation = _fit_select_evaluate(
        train_xn,
        train_yn[train_permutation],
        calibration_xn,
        calibration_yn[calibration_permutation],
        primary_xn,
        primary_yn,
    )
    flat_location, flat_scale = _fit_normalizer(flat_train)
    flat_ablation = _fit_select_evaluate(
        _normalize(flat_train, flat_location, flat_scale),
        train_yn,
        _normalize(flat_calibration, flat_location, flat_scale),
        calibration_yn,
        _normalize(flat_primary, flat_location, flat_scale),
        primary_yn,
    )
    replay_max = max(float(row["direct_replay_vector_max_absolute_error"]) for row in records)
    candidate_error = float(candidate["evaluation"]["macro_error"])
    within = sum(float(error) <= 0.5 for error in candidate["evaluation"]["group_rmse"])
    predictive = bool(
        replay_max <= 0.0001
        and candidate_error <= 0.5
        and within >= 5
        and candidate_error < float(training_mean["macro_error"])
        and candidate_error < float(target_permutation["evaluation"]["macro_error"])
    )
    return {
        "schema_version": RESULT_SCHEMA_VERSION,
        "normalization": {
            "quartile_method": "numpy.quantile_method_linear",
            "scale_floor": 0.000001,
            "input_location": input_location.tolist(),
            "input_scale": input_scale.tolist(),
            "target_location": target_location.tolist(),
            "target_scale": target_scale.tolist(),
            "flat_feature_location": flat_location.tolist(),
            "flat_feature_scale": flat_scale.tolist(),
            "fit_role": "shortcut_training",
        },
        "candidate": candidate,
        "controls": {
            "training_mean": training_mean,
            "layer12_persistence": persistence,
            "target_permutation": {
                **target_permutation,
                "seed": 73021,
                "training_permutation_sha256": canonical_sha256(train_permutation.tolist()),
                "calibration_permutation_sha256": canonical_sha256(calibration_permutation.tolist()),
            },
            "flat_feature_ablation": flat_ablation,
        },
        "direct_replay": {
            "max_ordered_vector_absolute_error": replay_max,
            "tolerance": 0.0001,
            "passed": replay_max <= 0.0001,
        },
        "primary_gate": {
            "predictive_shortcut_passed": predictive,
            "candidate_macro_error": candidate_error,
            "groups_within_tolerance": within,
            "required_groups_within_tolerance": 5,
            "tolerance": 0.5,
            "candidate_better_than_training_mean": candidate_error < float(training_mean["macro_error"]),
            "candidate_better_than_target_permutation": candidate_error < float(target_permutation["evaluation"]["macro_error"]),
            "candidate_better_than_layer12_persistence": candidate_error < float(persistence["macro_error"]),
            "candidate_better_than_flat_feature_ablation": candidate_error < float(flat_ablation["evaluation"]["macro_error"]),
        },
        "selection_audit": {
            "selection_role": "shortcut_calibration",
            "evaluation_role": "primary_evaluation",
            "evaluation_used_for_selection": False,
            "post_selection_refit_performed": False,
            "all_penalties_reported": True,
        },
        "replication_opened": False,
        "population_inference_authorized": False,
        "claim_classification": "exact_roster_primary_result_pending_resource_profile_gate",
    }


def independently_build_cost(
    records: Sequence[Mapping[str, Any]], analysis: Mapping[str, Any]
) -> dict[str, Any]:
    by_role = {
        role: [row for row in records if row.get("role") == role]
        for role in EXPECTED_ROLE_COUNTS
    }
    train_calibration = by_role["shortcut_training"] + by_role["shortcut_calibration"]
    primary = by_role["primary_evaluation"]
    source = float(sum(float(row["baseline_total_flops"]) for row in train_calibration))
    training_frame = float(sum(float(row["shortcut_frame_flops"]) for row in train_calibration))
    primary_baseline = float(sum(float(row["baseline_total_flops"]) for row in primary))
    primary_frame = float(sum(float(row["shortcut_frame_flops"]) for row in primary))
    design, output, penalties = 5, 4, 5
    fit_one = 2 * 15 * design * design + (2 / 3) * design**3 + 2 * 15 * design * output + 2 * design * design * output
    fit_all = penalties * fit_one
    calibration_inference = 2 * penalties * 9 * design * output
    primary_inference = 2 * 6 * design * output
    fixed = source + training_frame + fit_all + calibration_inference
    variable_six = primary_frame + primary_inference
    baseline_sixty = primary_baseline * 10.0
    shortcut_sixty = fixed + variable_six * 10.0
    gain = math.log(baseline_sixty / shortcut_sixty)
    denominator = primary_baseline / 6.0 - variable_six / 6.0
    break_even = fixed / denominator if denominator > 0 else None
    predictive = bool(analysis["primary_gate"]["predictive_shortcut_passed"])
    cold_pass = bool(predictive and gain > 0.0)
    return {
        "schema_version": COST_SCHEMA_VERSION,
        "estimator_version": "g4_affine_ridge_and_g3r_transformer_components.v0.1",
        "primary_unit": "flop_estimate",
        "component_rows": [
            {"component": "training_and_calibration_target_generation", "flop_estimate": source},
            {"component": "training_and_calibration_frame_construction", "flop_estimate": training_frame},
            {"component": "five_ridge_fits", "flop_estimate": fit_all},
            {"component": "five_penalty_calibration_inference", "flop_estimate": calibration_inference},
            {"component": "six_primary_frame_constructions", "flop_estimate": primary_frame},
            {"component": "six_selected_ridge_inferences", "flop_estimate": primary_inference},
            {"component": "six_primary_direct_baselines", "flop_estimate": primary_baseline},
        ],
        "resource_profiles": [
            {
                "profile_id": "cold_start_fully_burdened_recurring_60",
                "query_count": 60,
                "eligibility_status": "eligible",
                "baseline_flop_estimate": baseline_sixty,
                "shortcut_flop_estimate": shortcut_sixty,
                "shortcut_gain": gain,
                "break_even_query_count": break_even,
                "predictive_shortcut_required": True,
                "profile_gate_passed": cold_pass,
                "claim_status": "candidate_reducibility_cold_start_recurring_60" if cold_pass else "cold_start_cost_or_prediction_limited",
            },
            {
                "profile_id": "independent_upstream_byproduct_incremental_6",
                "query_count": 6,
                "eligibility_status": "unavailable_g4_requested_generation",
                "baseline_flop_estimate": primary_baseline,
                "shortcut_flop_estimate": None,
                "shortcut_gain": None,
                "break_even_query_count": None,
                "predictive_shortcut_required": True,
                "profile_gate_passed": False,
                "claim_status": "byproduct_profile_ineligible",
            },
        ],
        "both_profiles_reported": True,
        "profiles_blended": False,
        "cold_start_profile_passed": cold_pass,
        "byproduct_profile_available": False,
        "wall_time_memory_io_storage_combined_with_flops": False,
        "claim_classification": "profile_conditioned_exact_roster_cost_result",
    }


def _finding(analysis: Mapping[str, Any], cost: Mapping[str, Any]) -> str:
    if cost["cold_start_profile_passed"]:
        return "candidate_reducibility_cold_start_recurring_60"
    gate = analysis["primary_gate"]
    if gate["predictive_shortcut_passed"]:
        return "predictive_shortcut_only"
    if gate["groups_within_tolerance"] < gate["required_groups_within_tolerance"]:
        return "coverage_limited"
    if gate["candidate_macro_error"] > gate["tolerance"]:
        return "accuracy_limited"
    if not gate["candidate_better_than_target_permutation"]:
        return "control_equivalent"
    return "no_observed_shortcut"


def validate_execution_package(
    *,
    package_dir: Path,
    protocol_path: Path,
    require_manifest_mtime: bool = True,
) -> dict[str, Any]:
    package_dir = package_dir.resolve()
    if _package_symlinks(package_dir):
        raise ValueError("G4 execution package contains symlinks")
    protocol = load_json(protocol_path)
    validate_protocol_structure(protocol)
    manifest_path = package_dir / "package_manifest.json"
    manifest = load_json(manifest_path)
    expected_files = set(PACKAGE_PATHS.values()) | {"package_manifest.json"}
    observed_files = {
        path.relative_to(package_dir).as_posix()
        for path in package_dir.rglob("*")
        if path.is_file()
    }
    if observed_files != expected_files:
        raise ValueError("G4 execution package file set is not exact")
    if (
        manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION
        or manifest.get("protocol_sha256") != sha256_file(protocol_path)
        or manifest.get("one_shot_run_id")
        != protocol["authorization"]["one_shot_run_id"]
        or manifest.get("generated_group_count") != 30
        or manifest.get("primary_group_count") != 6
        or manifest.get("replication_opened") is not False
        or manifest.get("complete") is not True
        or manifest.get("atomic_publish") is not True
        or manifest.get("authorization_consumed") is not True
        or manifest.get("retry_under_same_protocol_authorized") is not False
    ):
        raise ValueError("G4 execution manifest identity or boundary drifted")
    if require_manifest_mtime:
        if not all(
            manifest_path.stat().st_mtime_ns
            >= (package_dir / relative).stat().st_mtime_ns
            for relative in PACKAGE_PATHS.values()
        ):
            raise ValueError("G4 execution manifest was not written last")
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, Mapping) or set(artifacts) != set(PACKAGE_PATHS):
        raise ValueError("G4 execution manifest artifact map is incomplete")
    for role, relative in PACKAGE_PATHS.items():
        item = artifacts.get(role)
        path = package_dir / relative
        if (
            not isinstance(item, Mapping)
            or item.get("path") != relative
            or item.get("sha256") != sha256_file(path)
            or item.get("size_bytes") != path.stat().st_size
        ):
            raise ValueError(f"G4 artifact hash or size drifted: {role}")

    assignment_lock = load_json(package_dir / PACKAGE_PATHS["assignment_lock"])
    assignments = assignment_lock.get("assignments")
    roster = assignment_lock.get("roster")
    if (
        assignment_lock.get("schema_version")
        != "sno.system_resonance_g4_split_assignment_lock.v0.1"
        or assignment_lock.get("protocol_sha256") != sha256_file(protocol_path)
        or assignment_lock.get("one_shot_run_id")
        != protocol["authorization"]["one_shot_run_id"]
        or assignment_lock.get("locked_before_model_load") is not True
        or assignment_lock.get("replication_authorized") is not False
        or not isinstance(assignments, list)
        or not isinstance(roster, list)
        or len(assignments) != 34
        or len(roster) != 34
        or canonical_sha256(assignments) != assignment_lock.get("assignment_sha256")
        or canonical_sha256(roster) != assignment_lock.get("roster_sha256")
        or assignment_lock.get("assignment_sha256")
        != protocol["frozen_design"]["assignment_sha256"]
        or assignment_lock.get("roster_sha256")
        != protocol["frozen_design"]["roster_sha256"]
    ):
        raise ValueError("pre-model-load roster or split lock drifted")
    if dict(Counter(row.get("role") for row in assignments)) != protocol[
        "frozen_design"
    ]["expected_role_counts"]:
        raise ValueError("split-lock role counts drifted")
    replication_ids = {
        row.get("group_id") for row in assignments if row.get("role") == "replication"
    }
    if len(replication_ids) != 4 or set(
        assignment_lock.get("replication_group_ids", [])
    ) != replication_ids:
        raise ValueError("replication split lock drifted")

    records = load_jsonl(package_dir / PACKAGE_PATHS["records"])
    if len(records) != 30 or dict(
        Counter(row.get("role") for row in records)
    ) != EXPECTED_ROLE_COUNTS:
        raise ValueError("G4 record role counts drifted")
    expected_generated_ids = {
        row.get("group_id")
        for row in assignments
        if row.get("role") != "replication"
    }
    observed_record_ids = {row.get("group_id") for row in records}
    if (
        observed_record_ids != expected_generated_ids
        or observed_record_ids & replication_ids
        or len(observed_record_ids) != len(records)
    ):
        raise ValueError("generated record roster opened or omitted a frozen group")
    if any(
        row.get("schema_version") != "sno.system_resonance_g4_group_record.v0.1"
        or row.get("direct_replay_fidelity_passed") is not True
        or row.get("prompt_text_persisted") is not False
        or row.get("raw_hidden_state_persisted") is not False
        or not str(row.get("group_id", "")).startswith("g4_prospective__")
        for row in records
    ):
        raise ValueError("G4 group record boundary or replay fidelity failed")
    for row in records:
        for field in (
            "input_vector",
            "target_vector",
            "direct_replay_vector",
            "flat_feature_vector",
        ):
            vector = np.asarray(row.get(field), dtype=np.float64)
            if vector.shape != (4,) or not np.isfinite(vector).all():
                raise ValueError(f"non-finite or non-four-vector field: {field}")

    observed_result = load_json(package_dir / PACKAGE_PATHS["primary_result"])
    expected_result = independently_analyze(records)
    observed_cost = load_json(package_dir / PACKAGE_PATHS["cost_ledger"])
    expected_cost = independently_build_cost(records, expected_result)
    if canonical_sha256(observed_cost) != canonical_sha256(expected_cost):
        raise ValueError("independent cost replay disagrees")
    expected_finding = _finding(expected_result, expected_cost)
    expected_result["finding"] = expected_finding
    expected_result["evidence_stage"] = "E2"
    expected_result["claim_scope"] = (
        "exact frozen Pythia 410M 34-group roster with six-group primary; "
        "replication unopened; no transfer, scaling, allometry, mechanism, or resonance claim"
    )
    if not numerically_equivalent_analysis(observed_result, expected_result):
        raise ValueError("independent primary analysis replay disagrees")
    if (
        manifest.get("finding") != expected_finding
        or manifest.get("scientific_gate_passed")
        is not expected_cost["cold_start_profile_passed"]
    ):
        raise ValueError("manifest finding or scientific-gate disposition drifted")

    checks = load_json(package_dir / PACKAGE_PATHS["checks"])
    if (
        checks.get("schema_version") != CHECKS_SCHEMA_VERSION
        or checks.get("required_check_ids") != REQUIRED_CHECK_IDS
        or [item.get("check_id") for item in checks.get("checks", [])]
        != REQUIRED_CHECK_IDS
        or any(item.get("status") != "pass" for item in checks.get("checks", []))
        or checks.get("all_required_checks_passed") is not True
        or checks.get("replication_opened") is not False
        or checks.get("one_shot_run_id")
        != protocol["authorization"]["one_shot_run_id"]
    ):
        raise ValueError("G4 execution checks are incomplete")
    provenance = load_json(package_dir / PACKAGE_PATHS["provenance"])
    if (
        provenance.get("schema_version")
        != "sno.system_resonance_g4_provenance.v0.1"
        or provenance.get("one_shot_run_id")
        != protocol["authorization"]["one_shot_run_id"]
        or provenance.get("protocol_sha256") != sha256_file(protocol_path)
        or provenance.get("producer_commit")
        != protocol["source_bindings"]["producer"]["merged_commit"]
        or provenance.get("consumer_commit")
        != protocol["source_bindings"]["consumer"]["merged_commit"]
        or provenance.get("model_attestation_manifest_sha256")
        != protocol["model_snapshot_binding"]["manifest_sha256"]
        or provenance.get("producer_worktree_clean") is not True
        or provenance.get("offline_execution") is not True
    ):
        raise ValueError("G4 provenance binding drifted")
    telemetry = load_json(package_dir / PACKAGE_PATHS["telemetry"])
    resources = telemetry.get("resources")
    if (
        telemetry.get("schema_version")
        != "sno.system_resonance_g4_execution_telemetry.v0.1"
        or telemetry.get("raw_prompts_logits_or_hidden_states_persisted") is not False
        or telemetry.get("wall_time_memory_io_storage_combined_with_flops") is not False
        or not isinstance(resources, Mapping)
        or resources.get("generated_group_count") != 30
        or resources.get("primary_group_count") != 6
        or resources.get("replication_group_count_opened") != 0
        or resources.get("device") != "cpu"
    ):
        raise ValueError("G4 operational telemetry boundary drifted")
    return {
        "schema_version": VALIDATION_SCHEMA_VERSION,
        "valid": True,
        "package_id": manifest["package_id"],
        "one_shot_run_id": manifest["one_shot_run_id"],
        "finding": manifest["finding"],
        "scientific_gate_passed": manifest["scientific_gate_passed"],
        "predictive_shortcut_passed": expected_result["primary_gate"]["predictive_shortcut_passed"],
        "cold_start_profile_passed": expected_cost["cold_start_profile_passed"],
        "byproduct_profile_available": False,
        "replication_opened": False,
        "manifest_mtime_policy": (
            "required_live_package"
            if require_manifest_mtime
            else "not_recoverable_from_git_checkout"
        ),
        "evidence_stage": "E2",
        "claim_boundary": "exact frozen Pythia 410M roster and resource profile only; no transfer, scaling, allometry, mechanism, global reducibility, or resonance claim",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Preflight or independently validate the one-shot G4 trial."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    preflight = subparsers.add_parser("preflight")
    preflight.add_argument("--protocol", type=Path, required=True)
    preflight.add_argument("--producer-repo-root", type=Path, required=True)
    preflight.add_argument("--consumer-repo-root", type=Path, default=Path.cwd())
    preflight.add_argument("--attestation-package", type=Path, required=True)
    preflight.add_argument("--runner-conformance-package", type=Path, required=True)
    preflight.add_argument("--cache-root", type=Path, required=True)
    preflight.add_argument(
        "--git-reference-packages",
        action="store_true",
        help=(
            "Accept Git-checkout mtimes for the attestation and conformance "
            "reference packages while retaining all content validation."
        ),
    )
    preflight.add_argument("--output", type=Path, required=True)
    validate = subparsers.add_parser("validate")
    validate.add_argument("--protocol", type=Path, required=True)
    validate.add_argument("--package-dir", type=Path, required=True)
    validate.add_argument(
        "--git-reference",
        action="store_true",
        help=(
            "Validate a committed reference package whose original mtimes "
            "cannot survive Git checkout; all files, hashes, sizes, and "
            "independent scientific replays remain required."
        ),
    )
    validate.add_argument("--output", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    if args.command == "preflight":
        _assert_outside(args.output, args.consumer_repo_root, "preflight receipt")
        _assert_outside(args.output, args.producer_repo_root, "preflight receipt")
        _assert_outside(
            args.attestation_package,
            args.consumer_repo_root,
            "attestation package",
        )
        _assert_outside(
            args.runner_conformance_package,
            args.consumer_repo_root,
            "runner conformance package",
        )
        receipt = build_preflight(
            protocol_path=args.protocol,
            producer_repo_root=args.producer_repo_root,
            consumer_repo_root=args.consumer_repo_root,
            attestation_package=args.attestation_package,
            runner_conformance_package=args.runner_conformance_package,
            cache_root=args.cache_root,
            require_reference_package_mtime=not args.git_reference_packages,
        )
        write_json_atomic_new(args.output.resolve(), receipt)
        print(json.dumps(receipt, indent=2, sort_keys=True))
        return
    result = validate_execution_package(
        package_dir=args.package_dir,
        protocol_path=args.protocol,
        require_manifest_mtime=not args.git_reference,
    )
    if args.output is not None:
        _assert_outside(args.output, Path.cwd(), "validation receipt")
        write_json_atomic_new(args.output.resolve(), result)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
