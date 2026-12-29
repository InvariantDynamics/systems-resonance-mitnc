"""Independently validate the Neural Geometry G5 runner package.

This consumer reconstructs the deterministic 270-record fixture, fixed-map
cell results, controls, classifications, and cell-specific cost ledger without
importing Neural Geometry producer code.  It never loads a model, reads the
neural lab, generates neural records, or opens a scientific split.
"""

from __future__ import annotations

import argparse
from collections import Counter
from collections.abc import Mapping, Sequence
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
from typing import Any

import numpy as np

from system_resonance.neural_atlas_localization import validate_preregistration
from system_resonance.neural_g4_execution import (
    load_json,
    load_jsonl,
    sha256_file,
)


CONTRACT_SCHEMA_VERSION = "neural-localization-runner-conformance.v0.1"
CONTRACT_ID = "pythia410m-g5-fixed-map-localization-runner-conformance.v0.1"
EXPECTED_CONTRACT_SHA256 = (
    "a20cf2431a16f479a9164e6ecac255ef863c78084108d35f589e0486f44f32fc"
)
PROTOCOL_ID = "pythia410m-g5-fixed-map-localization-preregistration.v0.2"
PROTOCOL_SHA256 = "a69a71395bc865876f60e3891117d74e739473443b6a836ffafaec4239e898ff"
PRODUCER_REVISION = "040047afc31911fddb907de8cc4bb1d3844b4e7b"
VALIDATION_SCHEMA_VERSION = (
    "system-resonance-neural-localization-runner-conformance-validation.v0.1"
)
PACKAGE_SCHEMA_VERSION = "sno.system_resonance_g5_runner_conformance_package.v0.1"
MANIFEST_SCHEMA_VERSION = "sno.system_resonance_g5_runner_conformance_manifest.v0.1"
FIXTURE_SCHEMA_VERSION = "sno.system_resonance_g5_runner_synthetic_fixture.v0.1"
RECORD_SCHEMA_VERSION = "sno.system_resonance_g5_runner_synthetic_record.v0.1"
RESULT_SCHEMA_VERSION = "sno.system_resonance_g5_runner_synthetic_result.v0.1"
COST_SCHEMA_VERSION = "sno.system_resonance_g5_runner_synthetic_cost.v0.1"
CHECKS_SCHEMA_VERSION = "sno.system_resonance_g5_runner_conformance_checks.v0.1"
PROVENANCE_SCHEMA_VERSION = "sno.system_resonance_g5_runner_provenance.v0.1"
TELEMETRY_SCHEMA_VERSION = "sno.system_resonance_g5_runner_telemetry.v0.1"

PACKAGE_PATHS = {
    "fixture": "synthetic/fixture.json",
    "cell_results": "results/cell_results.json",
    "cost_ledger": "cost/cell_cost_ledger.json",
    "checks": "conformance/checks.json",
    "provenance": "provenance/provenance.json",
    "telemetry": "operations/telemetry.json",
}
PRODUCER_CHECK_IDS = [
    "g5-design-binding",
    "frozen-map-and-normalizers",
    "exact-nine-cell-roster",
    "opened-thirty-group-roster",
    "replication-remained-sealed",
    "generic-layer-replay-kernel",
    "final-and-penultimate-observer-kernel",
    "cell-specific-cost-accounting",
    "complete-270-record-fixture",
    "all-controls-and-cell-results-reported",
    "no-raw-neural-payload",
    "exact-atomic-package",
    "synthetic-only-claim-boundary",
]
CONSUMER_CHECK_IDS = [
    "contract-and-design-binding",
    "producer-source-binding",
    "exact-package-integrity",
    "deterministic-fixture-reconstruction",
    "cell-and-group-roster-replay",
    "replication-exclusion",
    "generic-replay-self-test-adjudication",
    "observer-self-test-adjudication",
    "fixed-map-result-replay",
    "control-family-replay",
    "cell-classification-replay",
    "cell-cost-replay",
    "producer-check-replay",
    "provenance-and-telemetry-redaction",
    "synthetic-only-authorization-boundary",
]
EXPECTED_ROLE_COUNTS = {
    "shortcut_training": 15,
    "shortcut_calibration": 9,
    "primary_evaluation": 6,
}
REQUIRED_CONTROLS = [
    "frozen_g4_training_mean",
    "same_cell_source_persistence",
    "deterministic_target_permutation_seed_73021",
    "frozen_g4_flat_feature_ablation",
]
EXPECTED_SOURCE_FILES = [
    {
        "role": "g5_localization_runner",
        "path": "src/neural_geometry/system_resonance_g5_localization.py",
        "sha256": "c9b08daafc57a6b77e2eb48a9366c164744ba944b959e51de7ac97847b470d00",
    },
    {
        "role": "g4_affine_error_helper",
        "path": "src/neural_geometry/system_resonance_g4_conformance.py",
        "sha256": "bd55bf1dc47444c4d308f0f8c61969569e155eab0acfbfc64956c361e2d39f1b",
    },
    {
        "role": "g3r_serialization_and_metric_helpers",
        "path": "src/neural_geometry/system_resonance_g3r.py",
        "sha256": "cba1e4f4f15fef512b110e509e0fb780cac050243580c95f743cd7ad1318e70e",
    },
    {
        "role": "outside_git_path_guard",
        "path": "src/neural_geometry/smoke_gpt2.py",
        "sha256": "15e26211ddfc99902edfdf88a70fd44a65a0903c968f0ded417aaa739134f6e1",
    },
    {
        "role": "producer_entrypoint_manifest",
        "path": "pyproject.toml",
        "sha256": "5db26ea3fc160d1e2f3ed17f7df4e95917dd1f3f74c9d0312e516dd4f78aeb65",
    },
    {
        "role": "producer_dependency_lock",
        "path": "uv.lock",
        "sha256": "1ae6b2fd25f78a25176fc5bb799153cd74e2f80f103807ebcea5a3b82d067bd7",
    },
]
FORBIDDEN_RECORD_MARKERS = {
    "activation",
    "activations",
    "hidden_state",
    "hidden_states",
    "logit",
    "logits",
    "model_output",
    "model_outputs",
    "prompt_text",
    "prompt_texts",
}
SYNTHETIC_SEED = 20260802
SYNTHETIC_BLOCK_PARAMETER_COUNT = 12_500_000
SYNTHETIC_FINAL_NORM_PARAMETER_COUNT = 2_048
SYNTHETIC_HIDDEN_WIDTH = 1_024


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    return value


def _exact_keys(value: Mapping[str, Any], expected: set[str], label: str) -> None:
    missing = expected - set(value)
    extra = set(value) - expected
    if missing or extra:
        raise ValueError(
            f"{label} keys mismatch; missing={sorted(missing)}, extra={sorted(extra)}"
        )


def _safe_relative(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError(f"{label} must be trimmed non-empty text")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{label} must be repository-relative")
    return path.as_posix()


def _inside(root: Path, relative: Any, label: str) -> Path:
    path = (root / _safe_relative(relative, label)).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label} escapes repository root") from error
    return path


def _git_bytes(repo_root: Path, revision: str, relative: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"{revision}:{relative}"],
        cwd=repo_root,
        check=True,
        capture_output=True,
    ).stdout


def _walk_keys(value: Any) -> list[str]:
    keys: list[str] = []
    if isinstance(value, Mapping):
        for key, child in value.items():
            keys.append(str(key).lower())
            keys.extend(_walk_keys(child))
    elif isinstance(value, list):
        for child in value:
            keys.extend(_walk_keys(child))
    return keys


def _equivalent(left: Any, right: Any, *, label: str) -> None:
    if isinstance(left, bool) or isinstance(right, bool):
        if left is not right:
            raise ValueError(f"{label} boolean value disagrees")
        return
    if isinstance(left, int) or isinstance(right, int):
        if type(left) is not int or type(right) is not int or left != right:
            raise ValueError(f"{label} integer value disagrees")
        return
    if isinstance(left, Mapping) or isinstance(right, Mapping):
        if not isinstance(left, Mapping) or not isinstance(right, Mapping):
            raise ValueError(f"{label} object type disagrees")
        if set(left) != set(right):
            raise ValueError(f"{label} object keys disagree")
        for key in left:
            _equivalent(left[key], right[key], label=f"{label}.{key}")
        return
    if isinstance(left, list) or isinstance(right, list):
        if not isinstance(left, list) or not isinstance(right, list):
            raise ValueError(f"{label} array type disagrees")
        if len(left) != len(right):
            raise ValueError(f"{label} array length disagrees")
        for index, (left_item, right_item) in enumerate(zip(left, right, strict=True)):
            _equivalent(left_item, right_item, label=f"{label}[{index}]")
        return
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        left_float = float(left)
        right_float = float(right)
        if not math.isfinite(left_float) or not math.isfinite(right_float):
            raise ValueError(f"{label} contains a non-finite value")
        if not math.isclose(left_float, right_float, rel_tol=1e-12, abs_tol=1e-12):
            raise ValueError(f"{label} numeric value disagrees")
        return
    if left != right:
        raise ValueError(f"{label} value disagrees")


def package_symlinks(package_dir: Path) -> list[str]:
    symlinks: list[str] = []
    for root, directory_names, file_names in os.walk(package_dir, followlinks=False):
        root_path = Path(root)
        for name in (*directory_names, *file_names):
            path = root_path / name
            if path.is_symlink():
                symlinks.append(path.relative_to(package_dir).as_posix())
    return sorted(symlinks)


def _readiness_artifact(
    readiness: Mapping[str, Any], repo_root: Path, role: str
) -> Path:
    systems = _mapping(
        _mapping(readiness.get("source_bindings"), "readiness source bindings").get(
            "systems_resonance"
        ),
        "readiness Systems Resonance binding",
    )
    artifacts = systems.get("artifacts")
    if not isinstance(artifacts, list):
        raise ValueError("readiness artifact list is invalid")
    matches = [item for item in artifacts if isinstance(item, Mapping) and item.get("role") == role]
    if len(matches) != 1:
        raise ValueError(f"readiness artifact role is not unique: {role}")
    binding = matches[0]
    path = _inside(repo_root, binding.get("path"), f"{role} path")
    if sha256_file(path) != binding.get("sha256"):
        raise ValueError(f"readiness artifact hash drifted: {role}")
    return path


def validate_contract(
    contract: Mapping[str, Any],
    *,
    contract_path: Path,
    repo_root: Path,
    producer_repo_root: Path,
) -> dict[str, Any]:
    if sha256_file(contract_path) != EXPECTED_CONTRACT_SHA256:
        raise ValueError("G5 runner conformance contract hash drifted")
    _exact_keys(
        contract,
        {
            "schema_version", "contract_id", "contract_status", "evidence_stage",
            "evidence_stage_ceiling", "claim_classification", "design_binding",
            "producer_source_binding", "conformance_boundary",
            "synthetic_fixture_contract", "algorithm_contract", "cost_contract",
            "package_contract", "gate_policy", "execution_readiness",
            "claims_not_supported", "stop_conditions",
        },
        "G5 runner conformance contract",
    )
    identity = (
        contract.get("schema_version"), contract.get("contract_id"),
        contract.get("contract_status"), contract.get("evidence_stage"),
        contract.get("evidence_stage_ceiling"), contract.get("claim_classification"),
    )
    if identity != (
        CONTRACT_SCHEMA_VERSION, CONTRACT_ID, "synthetic_runner_conformance_authorized",
        "E1", "E1",
        "source_bound_synthetic_software_conformance_only_not_localization_or_reducibility_evidence",
    ):
        raise ValueError("G5 runner contract identity or claim boundary drifted")

    design = _mapping(contract.get("design_binding"), "design binding")
    design_path = _inside(repo_root, design.get("path"), "G5 design path")
    if (
        design.get("protocol_id") != PROTOCOL_ID
        or design.get("sha256") != PROTOCOL_SHA256
        or sha256_file(design_path) != PROTOCOL_SHA256
    ):
        raise ValueError("G5 design binding drifted")
    design_validation = validate_preregistration(
        protocol_path=design_path,
        repo_root=repo_root,
        producer_repo_root=producer_repo_root,
    )
    if not design_validation["valid"] or design_validation["execution_ready"]:
        raise ValueError("bound G5 design is invalid or execution-ready")

    source = _mapping(contract.get("producer_source_binding"), "producer source binding")
    if (
        source.get("repository") != "git@github.com:InvariantDynamics/neural-geometry.git"
        or source.get("source_revision") != PRODUCER_REVISION
        or source.get("required_reference") != "origin/main"
        or source.get("source_files") != EXPECTED_SOURCE_FILES
    ):
        raise ValueError("G5 producer source binding drifted")
    observed_revision = subprocess.run(
        ["git", "rev-parse", PRODUCER_REVISION],
        cwd=producer_repo_root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()
    if observed_revision != PRODUCER_REVISION:
        raise ValueError("bound G5 producer revision is unavailable")
    reachable = subprocess.run(
        ["git", "merge-base", "--is-ancestor", PRODUCER_REVISION, "origin/main"],
        cwd=producer_repo_root,
        check=False,
        capture_output=True,
        text=True,
    )
    if reachable.returncode != 0:
        raise ValueError("bound G5 producer revision is not reachable from origin/main")
    for source_file in EXPECTED_SOURCE_FILES:
        observed = hashlib.sha256(
            _git_bytes(producer_repo_root, PRODUCER_REVISION, source_file["path"])
        ).hexdigest()
        if observed != source_file["sha256"]:
            raise ValueError(f"G5 producer source hash drifted: {source_file['role']}")

    boundary = _mapping(contract.get("conformance_boundary"), "conformance boundary")
    if boundary.get("synthetic_fixture_execution_authorized") is not True:
        raise ValueError("synthetic fixture execution is not authorized")
    for flag in (
        "model_load_authorized", "model_cache_or_weight_access_authorized",
        "neural_geometry_lab_access_authorized", "neural_record_generation_authorized",
        "localization_measurement_authorized", "shortcut_refit_or_reselection_authorized",
        "primary_or_replication_access_authorized", "atlas_admission_authorized",
        "resonance_evaluation_authorized", "product_promotion_authorized",
    ):
        if boundary.get(flag) is not False:
            raise ValueError(f"G5 synthetic boundary drifted: {flag}")
    for flag in ("outside_git_producer_output_required", "independent_consumer_replay_required"):
        if boundary.get(flag) is not True:
            raise ValueError(f"G5 conformance safeguard drifted: {flag}")

    fixture_contract = _mapping(
        contract.get("synthetic_fixture_contract"), "synthetic fixture contract"
    )
    expected_fixture_contract = {
        "fixture_id": "g5-fixed-map-localization-synthetic-conformance-v0.1",
        "seed": SYNTHETIC_SEED, "cell_count": 9, "opened_group_count": 30,
        "records_per_cell": 30, "record_count": 270,
        "sealed_replication_group_count": 4, "replication_group_count_opened": 0,
        "synthetic_block_parameter_count": SYNTHETIC_BLOCK_PARAMETER_COUNT,
        "synthetic_final_norm_parameter_count": SYNTHETIC_FINAL_NORM_PARAMETER_COUNT,
        "synthetic_hidden_width": SYNTHETIC_HIDDEN_WIDTH,
        "raw_neural_payload_present": False, "deterministic_records_required": True,
    }
    if fixture_contract != expected_fixture_contract:
        raise ValueError("G5 synthetic fixture contract drifted")

    algorithm = _mapping(contract.get("algorithm_contract"), "algorithm contract")
    if (
        algorithm.get("transfer_mode") != "frozen_g4_map_without_refit"
        or algorithm.get("input_dimension") != 4
        or algorithm.get("output_dimension") != 4
        or algorithm.get("design_dimension_with_intercept") != 5
        or algorithm.get("evaluation_role") != "primary_evaluation"
        or algorithm.get("claim_bearing_groups_per_cell") != 6
        or algorithm.get("macro_error_tolerance") != 0.5
        or algorithm.get("minimum_groups_within_tolerance") != 5
        or algorithm.get("direct_replay_fidelity_tolerance") != 0.0001
        or algorithm.get("required_controls") != REQUIRED_CONTROLS
        or algorithm.get("all_cells_must_pass") is not False
        or algorithm.get("scientific_gate_evaluated") is not False
    ):
        raise ValueError("G5 fixed-map algorithm contract drifted")
    for flag in (
        "frozen_candidate_map_required", "frozen_normalizers_required",
        "generic_layer_interval_replay_required",
        "terminal_layer_normalization_only_for_target_24",
        "final_and_penultimate_observer_frames_required",
        "each_cell_classified_independently",
    ):
        if algorithm.get(flag) is not True:
            raise ValueError(f"G5 algorithm safeguard drifted: {flag}")

    cost = _mapping(contract.get("cost_contract"), "cost contract")
    if (
        cost.get("primary_unit") != "flop_estimate"
        or cost.get("profile_id") != "cell_specific_fully_burdened_recurring_60"
        or cost.get("query_count") != 60
        or cost.get("g5_measurement_cost_charged_to_recurring_shortcut") is not False
        or cost.get("synthetic_costs_claim_bearing") is not False
        or cost.get("empirical_scaling_or_allometry_evaluated") is not False
    ):
        raise ValueError("G5 cost contract drifted")
    for flag in (
        "cell_specific_replay_cost_required", "g4_fixed_cost_reused_without_refit",
        "profile_blending_forbidden",
        "wall_time_memory_io_energy_financial_separate_from_flops",
    ):
        if cost.get(flag) is not True:
            raise ValueError(f"G5 cost safeguard drifted: {flag}")

    package = _mapping(contract.get("package_contract"), "package contract")
    if (
        package.get("package_schema_version") != PACKAGE_SCHEMA_VERSION
        or package.get("manifest_schema_version") != MANIFEST_SCHEMA_VERSION
        or package.get("required_artifact_paths") != list(PACKAGE_PATHS.values())
    ):
        raise ValueError("G5 package contract drifted")
    for flag in (
        "exact_file_set_required", "symlinks_forbidden",
        "atomic_publish_and_no_overwrite_required", "manifest_written_last",
        "artifact_sha256_and_size_required", "producer_commit_in_provenance_required",
        "attempt_and_failure_receipts_outside_package_required",
    ):
        if package.get(flag) is not True:
            raise ValueError(f"G5 package safeguard drifted: {flag}")

    gate = _mapping(contract.get("gate_policy"), "gate policy")
    if (
        gate.get("producer_required_checks") != PRODUCER_CHECK_IDS
        or gate.get("independent_consumer_checks") != CONSUMER_CHECK_IDS
        or gate.get("pass_requires_every_producer_and_consumer_check") is not True
        or gate.get("cli_exit_code_pass") != 0
        or gate.get("cli_exit_code_invalid_or_failed") != 1
    ):
        raise ValueError("G5 conformance gate policy drifted")
    readiness = _mapping(contract.get("execution_readiness"), "execution readiness")
    if (
        readiness.get("g5_scientific_execution_authorized") is not False
        or readiness.get("runner_blocker_resolved_only_after_source_bound_producer_and_independent_consumer_pass") is not True
        or readiness.get("new_source_bound_execution_protocol_required") is not True
        or readiness.get("explicit_one_shot_authorization_required") is not True
        or readiness.get("replication_remains_unopened") is not True
        or not isinstance(readiness.get("remaining_blockers_after_conformance"), list)
        or len(readiness["remaining_blockers_after_conformance"]) != 3
    ):
        raise ValueError("G5 execution-readiness boundary drifted")

    protocol = load_json(design_path)
    bindings = _mapping(protocol.get("prerequisite_bindings"), "prerequisite bindings")
    primary_path = _inside(repo_root, _mapping(bindings.get("g4_primary_result"), "G4 primary binding").get("path"), "G4 primary path")
    assignment_path = _inside(repo_root, _mapping(bindings.get("g4_assignment_lock"), "G4 assignment binding").get("path"), "G4 assignment path")
    readiness_path = _inside(repo_root, _mapping(bindings.get("g5_readiness"), "G5 readiness binding").get("path"), "G5 readiness path")
    readiness_protocol = load_json(readiness_path)
    return {
        "valid": True,
        "contract_id": CONTRACT_ID,
        "contract_sha256": EXPECTED_CONTRACT_SHA256,
        "protocol": protocol,
        "primary_result": load_json(primary_path),
        "assignment_lock": load_json(assignment_path),
        "g4_cost_ledger": load_json(_readiness_artifact(readiness_protocol, repo_root, "g4_cost_ledger")),
        "g4_group_records": load_jsonl(_readiness_artifact(readiness_protocol, repo_root, "g4_group_records")),
        "producer_source_revision": PRODUCER_REVISION,
        "g5_scientific_execution_authorized": False,
    }


def _cells(protocol: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    design = _mapping(protocol.get("measurement_design"), "measurement design")
    final_cells = design.get("final_token_neighbor_cells")
    if not isinstance(final_cells, list) or len(final_cells) != 8:
        raise ValueError("G5 final-token cell roster drifted")
    cells = [_mapping(cell, "G5 cell") for cell in final_cells]
    cells.append(_mapping(design.get("observer_ablation_cell"), "observer cell"))
    return cells


def _prompt_strata(roster_row: Mapping[str, Any]) -> list[str]:
    prompt_set_id = str(roster_row.get("prompt_set_id"))
    tags: list[str] = []
    if roster_row.get("control_of") is None:
        tags.append("base_task_prompt_set")
    if "shuffled_labels" in prompt_set_id:
        tags.append("shuffled_label_control")
    if "multitemplate" in prompt_set_id:
        tags.append("multitemplate_variant")
    if "identity_control" in prompt_set_id or "line_order_control" in prompt_set_id:
        tags.append("identity_or_line_order_control")
    return tags


def _predict(
    values: np.ndarray,
    location: Sequence[float],
    scale: Sequence[float],
    coefficients: Sequence[Sequence[float]],
) -> np.ndarray:
    matrix = np.asarray(values, dtype=np.float64)
    center = np.asarray(location, dtype=np.float64)
    spread = np.asarray(scale, dtype=np.float64)
    coefficient = np.asarray(coefficients, dtype=np.float64)
    if matrix.ndim != 2 or matrix.shape[1] != 4:
        raise ValueError("fixed-map inputs must be an n-by-four matrix")
    if center.shape != (4,) or spread.shape != (4,) or coefficient.shape != (5, 4):
        raise ValueError("fixed-map normalizer or coefficient dimensions drifted")
    if not all(np.isfinite(value).all() for value in (matrix, center, spread, coefficient)) or np.any(spread <= 0):
        raise ValueError("fixed-map values must be finite with positive scales")
    normalized = (matrix - center) / spread
    return np.column_stack([np.ones(matrix.shape[0]), normalized]) @ coefficient


def _expected_records(bundle: Mapping[str, Any]) -> list[dict[str, Any]]:
    protocol = _mapping(bundle.get("protocol"), "protocol")
    primary = _mapping(bundle.get("primary_result"), "primary result")
    assignment = _mapping(bundle.get("assignment_lock"), "assignment lock")
    assignments = assignment.get("assignments")
    roster_rows = assignment.get("roster")
    if not isinstance(assignments, list) or not isinstance(roster_rows, list):
        raise ValueError("G4 assignment lock arrays are invalid")
    opened = [row for row in assignments if isinstance(row, Mapping) and row.get("role") != "replication"]
    sealed = [row for row in assignments if isinstance(row, Mapping) and row.get("role") == "replication"]
    if len(opened) != 30 or len(sealed) != 4 or Counter(row["role"] for row in opened) != Counter(EXPECTED_ROLE_COUNTS):
        raise ValueError("G4 opened or sealed roster drifted")
    roster = {row["prompt_set_id"]: row for row in roster_rows if isinstance(row, Mapping)}
    normalization = _mapping(primary.get("normalization"), "normalization")
    candidate = _mapping(primary.get("candidate"), "candidate")
    amplitudes = [0.08, 0.12, 0.18, 0.26, 0.34, 0.46, 0.62, 0.84, 0.20]
    rng = np.random.default_rng(SYNTHETIC_SEED)
    records: list[dict[str, Any]] = []
    for cell_index, (cell, amplitude) in enumerate(zip(_cells(protocol), amplitudes, strict=True)):
        normalized_inputs = rng.normal(0.0, 0.8, size=(30, 4))
        raw_inputs = np.asarray(normalization["input_location"], dtype=np.float64) + normalized_inputs * np.asarray(normalization["input_scale"], dtype=np.float64)
        predicted = _predict(raw_inputs, normalization["input_location"], normalization["input_scale"], candidate["selected_coefficients"])
        signs = np.asarray(
            [[1.0 if (cell_index + row + component) % 2 == 0 else -1.0 for component in range(4)] for row in range(30)],
            dtype=np.float64,
        )
        normalized_targets = predicted + amplitude * signs
        raw_targets = np.asarray(normalization["target_location"], dtype=np.float64) + normalized_targets * np.asarray(normalization["target_scale"], dtype=np.float64)
        replay_delta = np.resize(np.asarray([1e-7, -1e-7, 5e-8, -5e-8], dtype=np.float64), raw_targets.shape)
        raw_replay = raw_targets + replay_delta
        normalized_flat = rng.normal(0.0, 1.0, size=(30, 4))
        raw_flat = np.asarray(normalization["flat_feature_location"], dtype=np.float64) + normalized_flat * np.asarray(normalization["flat_feature_scale"], dtype=np.float64)
        source = int(cell["source_layer_index"])
        target = int(cell["target_layer_index"])
        horizon = int(cell["horizon"])
        replay_parameters = horizon * SYNTHETIC_BLOCK_PARAMETER_COUNT + (SYNTHETIC_FINAL_NORM_PARAMETER_COUNT if target == 24 else 0)
        for row_index, item in enumerate(opened):
            prompt_id = str(item["prompt_set_id"])
            roster_row = _mapping(roster.get(prompt_id), "G4 roster row")
            prompt_count = int(roster_row["prompt_count"])
            active = prompt_count * 12
            pair_count = prompt_count * (prompt_count - 1) // 2
            records.append({
                "schema_version": RECORD_SCHEMA_VERSION,
                "record_id": f"g5_synthetic__{cell['cell_id']}__{prompt_id}",
                "cell_id": cell["cell_id"], "axis_id": cell["axis_id"],
                "source_layer_index": source, "target_layer_index": target,
                "source_token_position": cell["source_token_position"],
                "target_token_position": cell["target_token_position"],
                "horizon": horizon,
                "atlas_scope_expansion_eligible": bool(cell.get("atlas_scope_expansion_eligible", True)),
                "group_id": item["group_id"], "prompt_set_id": prompt_id,
                "role": item["role"], "assignment_sha256": item["assignment_sha256"],
                "prompt_strata": _prompt_strata(roster_row),
                "input_vector": raw_inputs[row_index].tolist(),
                "target_vector": raw_targets[row_index].tolist(),
                "direct_replay_vector": raw_replay[row_index].tolist(),
                "flat_feature_vector": raw_flat[row_index].tolist(),
                "direct_replay_vector_max_absolute_error": float(np.max(np.abs(replay_delta[row_index]))),
                "baseline_execution_flops": 2 * replay_parameters * active,
                "baseline_verification_flops": pair_count * SYNTHETIC_HIDDEN_WIDTH * horizon,
                "shortcut_frame_flops": prompt_count * SYNTHETIC_HIDDEN_WIDTH,
                "shortcut_affine_inference_flops": 2 * 5 * 4,
                "prompt_count": prompt_count, "active_token_count": active,
                "pair_count": pair_count, "replay_parameter_count": replay_parameters,
                "synthetic_fixture": True, "model_loaded": False,
                "prompt_persisted": False, "raw_neural_state_persisted": False,
            })
    return records


def validate_fixture(fixture: Mapping[str, Any], bundle: Mapping[str, Any]) -> None:
    _exact_keys(
        fixture,
        {"schema_version", "fixture_id", "seed", "protocol_id", "protocol_sha256",
         "cell_count", "opened_group_count", "record_count",
         "replication_group_count_opened", "records", "replay_kernel_self_tests",
         "observer_kernel_self_test", "model_loaded", "raw_neural_payload_present",
         "claim_classification"},
        "G5 synthetic fixture",
    )
    if (
        fixture.get("schema_version") != FIXTURE_SCHEMA_VERSION
        or fixture.get("fixture_id") != "g5-fixed-map-localization-synthetic-conformance-v0.1"
        or fixture.get("seed") != SYNTHETIC_SEED
        or fixture.get("protocol_id") != PROTOCOL_ID
        or fixture.get("protocol_sha256") != PROTOCOL_SHA256
        or fixture.get("cell_count") != 9
        or fixture.get("opened_group_count") != 30
        or fixture.get("record_count") != 270
        or fixture.get("replication_group_count_opened") != 0
        or fixture.get("model_loaded") is not False
        or fixture.get("raw_neural_payload_present") is not False
    ):
        raise ValueError("G5 synthetic fixture identity or boundary drifted")
    records = fixture.get("records")
    if not isinstance(records, list) or len(records) != 270:
        raise ValueError("G5 synthetic fixture must contain exactly 270 records")
    for key in _walk_keys(records):
        if any(marker in key for marker in FORBIDDEN_RECORD_MARKERS):
            raise ValueError("G5 synthetic fixture contains a forbidden raw-payload marker")
    _equivalent(records, _expected_records(bundle), label="deterministic fixture")

    expected_replay: list[dict[str, Any]] = []
    for cell in _cells(_mapping(bundle.get("protocol"), "protocol")):
        source = int(cell["source_layer_index"])
        target = int(cell["target_layer_index"])
        count = sum(range(source + 1, target + 1)) + (3 if target == 24 else 0)
        expected_replay.append({
            "cell_id": cell["cell_id"], "expected_parameter_count": count,
            "parameter_count": count, "passed": True,
            "source_layer_index": source, "state_max_absolute_error": 0.0,
            "target_layer_index": target,
            "terminal_layer_norm_applied": target == 24,
        })
    _equivalent(fixture.get("replay_kernel_self_tests"), expected_replay, label="generic replay self-tests")
    _equivalent(
        fixture.get("observer_kernel_self_test"),
        {"final_token_max_absolute_error": 0.0, "passed": True, "penultimate_token_max_absolute_error": 0.0},
        label="observer self-test",
    )


def _errors(prediction: np.ndarray, target: np.ndarray) -> dict[str, Any]:
    absolute = np.abs(prediction - target)
    group_rmse = np.sqrt(np.mean(np.square(prediction - target), axis=1))
    return {
        "macro_error": float(np.mean(group_rmse)),
        "group_rmse": group_rmse.tolist(),
        "component_absolute_errors": absolute.tolist(),
    }


def _g4_fixed_cost(cost: Mapping[str, Any]) -> float:
    rows = cost.get("component_rows")
    if not isinstance(rows, list):
        raise ValueError("G4 cost component rows are invalid")
    names = {
        "training_and_calibration_target_generation",
        "training_and_calibration_frame_construction",
        "five_ridge_fits",
        "five_penalty_calibration_inference",
    }
    values = {
        str(row.get("component")): float(row.get("flop_estimate"))
        for row in rows if isinstance(row, Mapping) and row.get("component") in names
    }
    if set(values) != names or any(not math.isfinite(value) or value < 0 for value in values.values()):
        raise ValueError("G4 fixed-cost components drifted")
    return float(sum(values.values()))


def _cell_cost_profile(rows: Sequence[Mapping[str, Any]], g4_cost: Mapping[str, Any]) -> dict[str, Any]:
    primary = [row for row in rows if row.get("role") == "primary_evaluation"]
    if len(primary) != 6:
        raise ValueError("each G5 cell requires six primary groups")
    baseline_six = float(sum(int(row["baseline_execution_flops"]) + int(row["baseline_verification_flops"]) for row in primary))
    shortcut_six = float(sum(int(row["shortcut_frame_flops"]) + int(row["shortcut_affine_inference_flops"]) for row in primary))
    fixed = _g4_fixed_cost(g4_cost)
    baseline_sixty = baseline_six * 10.0
    shortcut_sixty = fixed + shortcut_six * 10.0
    average_baseline = baseline_six / 6.0
    average_shortcut = shortcut_six / 6.0
    denominator = average_baseline - average_shortcut
    components = {
        "baseline_execution_flops": sum(int(row["baseline_execution_flops"]) for row in rows),
        "baseline_verification_flops": sum(int(row["baseline_verification_flops"]) for row in rows),
        "shortcut_frame_flops": sum(int(row["shortcut_frame_flops"]) for row in rows),
        "shortcut_affine_inference_flops": sum(int(row["shortcut_affine_inference_flops"]) for row in rows),
    }
    return {
        "profile_id": "cell_specific_fully_burdened_recurring_60", "query_count": 60,
        "baseline_flop_estimate": baseline_sixty, "shortcut_flop_estimate": shortcut_sixty,
        "shortcut_gain": math.log(baseline_sixty / shortcut_sixty),
        "break_even_query_count": fixed / denominator if denominator > 0 else None,
        "g4_fixed_cost_flops": fixed, "six_group_baseline_flops": baseline_six,
        "six_group_shortcut_variable_flops": shortcut_six,
        "g5_localization_measurement_components": components,
        "g5_localization_measurement_flops": sum(components.values()),
        "g5_localization_measurement_cost_charged_to_recurring_shortcut": False,
        "synthetic_costs_claim_bearing": False,
    }


def independently_recompute(
    fixture: Mapping[str, Any], bundle: Mapping[str, Any]
) -> tuple[dict[str, Any], dict[str, Any]]:
    validate_fixture(fixture, bundle)
    protocol = _mapping(bundle.get("protocol"), "protocol")
    primary = _mapping(bundle.get("primary_result"), "primary result")
    g4_cost = _mapping(bundle.get("g4_cost_ledger"), "G4 cost ledger")
    g4_records = bundle.get("g4_group_records")
    if not isinstance(g4_records, list):
        raise ValueError("G4 group records are invalid")
    normalization = _mapping(primary.get("normalization"), "normalization")
    candidate = _mapping(primary.get("candidate"), "candidate")
    controls = _mapping(primary.get("controls"), "controls")
    policy = _mapping(protocol.get("evaluation_policy"), "evaluation policy")
    if policy.get("required_controls") != [
        "same_cell_source_persistence", "frozen_g4_training_mean",
        "deterministic_target_permutation_seed_73021", "frozen_g4_flat_feature_ablation",
    ]:
        raise ValueError("G5 control inventory drifted")
    tolerance = float(policy["macro_error_tolerance"])
    required_within = int(policy["minimum_groups_within_tolerance"])
    replay_tolerance = float(policy["direct_replay_fidelity_tolerance"])
    strata = _mapping(_mapping(protocol.get("measurement_design"), "measurement design").get("prompt_strata"), "prompt strata").get("required_overlapping_tags")
    if not isinstance(strata, list) or not all(isinstance(tag, str) and tag for tag in strata):
        raise ValueError("G5 prompt strata are invalid")
    frozen_targets = np.asarray(
        [row.get("target_vector") for row in g4_records if isinstance(row, Mapping) and row.get("role") == "shortcut_training"],
        dtype=np.float64,
    )
    if frozen_targets.shape != (15, 4) or not np.isfinite(frozen_targets).all():
        raise ValueError("frozen G4 training targets are invalid")
    target_location = np.asarray(normalization["target_location"], dtype=np.float64)
    target_scale = np.asarray(normalization["target_scale"], dtype=np.float64)
    frozen_mean = np.mean((frozen_targets - target_location) / target_scale, axis=0)
    records = fixture["records"]
    cell_results: list[dict[str, Any]] = []
    cell_profiles: list[dict[str, Any]] = []
    for cell_id in dict.fromkeys(str(row["cell_id"]) for row in records):
        cell_rows = [row for row in records if row["cell_id"] == cell_id]
        claim_rows = sorted((row for row in cell_rows if row["role"] == "primary_evaluation"), key=lambda row: row["group_id"])
        inputs = np.asarray([row["input_vector"] for row in claim_rows], dtype=np.float64)
        targets = np.asarray([row["target_vector"] for row in claim_rows], dtype=np.float64)
        flat_values = np.asarray([row["flat_feature_vector"] for row in claim_rows], dtype=np.float64)
        normalized_targets = (targets - target_location) / target_scale
        candidate_error = _errors(_predict(inputs, normalization["input_location"], normalization["input_scale"], candidate["selected_coefficients"]), normalized_targets)
        normalized_inputs = (inputs - np.asarray(normalization["input_location"], dtype=np.float64)) / np.asarray(normalization["input_scale"], dtype=np.float64)
        training_mean_error = _errors(np.repeat(frozen_mean[None, :], len(claim_rows), axis=0), normalized_targets)
        persistence_error = _errors(normalized_inputs, normalized_targets)
        permutation = _mapping(controls.get("target_permutation"), "target permutation control")
        permutation_error = _errors(_predict(inputs, normalization["input_location"], normalization["input_scale"], permutation["selected_coefficients"]), normalized_targets)
        flat = _mapping(controls.get("flat_feature_ablation"), "flat-feature control")
        flat_error = _errors(_predict(flat_values, normalization["flat_feature_location"], normalization["flat_feature_scale"], flat["selected_coefficients"]), normalized_targets)
        control_errors = {
            "frozen_g4_training_mean": training_mean_error,
            "same_cell_source_persistence": persistence_error,
            "deterministic_target_permutation_seed_73021": permutation_error,
            "frozen_g4_flat_feature_ablation": flat_error,
        }
        candidate_macro = float(candidate_error["macro_error"])
        within = sum(float(value) <= tolerance for value in candidate_error["group_rmse"])
        replay_max = max(float(row["direct_replay_vector_max_absolute_error"]) for row in cell_rows)
        better = all(candidate_macro < float(error["macro_error"]) for error in control_errors.values())
        predictive = bool(replay_max <= replay_tolerance and candidate_macro <= tolerance and within >= required_within and better)
        profile = {"cell_id": cell_id, **_cell_cost_profile(cell_rows, g4_cost)}
        cell_profiles.append(profile)
        cost_positive = float(profile["shortcut_gain"]) > 0.0
        if predictive and cost_positive:
            classification = "candidate_fixed_map_neighbor"
        elif predictive:
            classification = "predictive_only_neighbor"
        elif not better:
            classification = "control_equivalent_neighbor"
        elif within > 0:
            classification = "partial_or_heterogeneous_neighbor"
        else:
            classification = "no_observed_fixed_map_neighbor"
        strata_counts = Counter(tag for row in cell_rows for tag in row.get("prompt_strata", []))
        group_results = [{
            "group_id": row["group_id"], "prompt_set_id": row["prompt_set_id"],
            "prompt_strata": row["prompt_strata"],
            "candidate_rmse": candidate_error["group_rmse"][index],
            "candidate_component_absolute_errors": candidate_error["component_absolute_errors"][index],
            "control_rmse": {name: error["group_rmse"][index] for name, error in control_errors.items()},
            "direct_replay_vector_max_absolute_error": row["direct_replay_vector_max_absolute_error"],
            "within_tolerance": bool(float(candidate_error["group_rmse"][index]) <= tolerance),
        } for index, row in enumerate(claim_rows)]
        first = cell_rows[0]
        cell_results.append({
            "cell_id": cell_id, "axis_id": first["axis_id"],
            "source_layer_index": first["source_layer_index"],
            "target_layer_index": first["target_layer_index"],
            "source_token_position": first["source_token_position"],
            "target_token_position": first["target_token_position"],
            "atlas_scope_expansion_eligible": first["atlas_scope_expansion_eligible"],
            "classification": classification, "candidate_error": candidate_error,
            "controls": control_errors, "direct_replay_max_absolute_error": replay_max,
            "groups_within_tolerance": within,
            "required_groups_within_tolerance": required_within, "tolerance": tolerance,
            "candidate_better_than_all_controls": better,
            "predictive_gate_passed": predictive, "cost_gate_passed": cost_positive,
            "prompt_strata_counts": {tag: int(strata_counts.get(tag, 0)) for tag in strata},
            "group_results": group_results, "complete_group_count": len(cell_rows),
            "claim_bearing_group_count": len(claim_rows), "scientific_gate_evaluated": False,
        })
    result = {
        "schema_version": RESULT_SCHEMA_VERSION, "protocol_id": PROTOCOL_ID,
        "protocol_sha256": PROTOCOL_SHA256, "cell_results": cell_results,
        "classification_counts": dict(sorted(Counter(row["classification"] for row in cell_results).items())),
        "all_cells_must_pass": False, "every_cell_reported": len(cell_results) == 9,
        "g4_candidate_regenerated": False, "replication_opened": False,
        "model_loaded": False, "scientific_gate_evaluated": False,
        "claim_classification": "synthetic_runner_conformance_only_not_localization_evidence",
    }
    cost = {
        "schema_version": COST_SCHEMA_VERSION, "primary_unit": "flop_estimate",
        "cell_profiles": cell_profiles, "cell_count": len(cell_profiles),
        "profile_blending_performed": False,
        "wall_time_memory_io_energy_financial_combined_with_flops": False,
        "empirical_scaling_or_allometry_evaluated": False,
        "scientific_cost_claim_authorized": False,
    }
    return result, cost


def expected_checks() -> dict[str, Any]:
    return {
        "schema_version": CHECKS_SCHEMA_VERSION,
        "required_check_ids": PRODUCER_CHECK_IDS,
        "checks": [{"check_id": check_id, "status": "pass"} for check_id in PRODUCER_CHECK_IDS],
        "all_required_checks_passed": True,
        "model_loaded": False,
        "scientific_gate_evaluated": False,
        "replication_opened": False,
    }


def _validate_exact_cost_components(
    observed: Mapping[str, Any], expected: Mapping[str, Any]
) -> None:
    observed_profiles = observed.get("cell_profiles")
    expected_profiles = expected.get("cell_profiles")
    if not isinstance(observed_profiles, list) or not isinstance(expected_profiles, list):
        raise ValueError("cell-cost profile arrays are invalid")
    exact_fields = {
        "query_count",
        "baseline_flop_estimate",
        "shortcut_flop_estimate",
        "g4_fixed_cost_flops",
        "six_group_baseline_flops",
        "six_group_shortcut_variable_flops",
        "g5_localization_measurement_flops",
    }
    if len(observed_profiles) != len(expected_profiles):
        raise ValueError("cell-cost profile count disagrees")
    for observed_row, expected_row in zip(
        observed_profiles, expected_profiles, strict=True
    ):
        if not isinstance(observed_row, Mapping) or not isinstance(expected_row, Mapping):
            raise ValueError("cell-cost profile row is invalid")
        for field in exact_fields:
            if observed_row.get(field) != expected_row.get(field):
                raise ValueError(f"independent cell-cost replay.{field} disagrees")
        if observed_row.get("g5_localization_measurement_components") != expected_row.get(
            "g5_localization_measurement_components"
        ):
            raise ValueError("independent cell-cost replay components disagree")


def validate_package(
    *,
    package_dir: Path,
    contract: Mapping[str, Any],
    contract_path: Path,
    repo_root: Path,
    producer_repo_root: Path,
    require_manifest_mtime: bool = True,
) -> dict[str, Any]:
    if package_dir.is_symlink():
        raise ValueError("G5 conformance package root cannot be a symlink")
    package_dir = package_dir.resolve()
    if not package_dir.is_dir():
        raise ValueError("G5 conformance package directory is missing")
    symlinks = package_symlinks(package_dir)
    if symlinks:
        raise ValueError(f"G5 conformance package contains symlinks: {symlinks}")
    expected_files = set(PACKAGE_PATHS.values()) | {"package_manifest.json"}
    observed_files = {path.relative_to(package_dir).as_posix() for path in package_dir.rglob("*") if path.is_file()}
    if observed_files != expected_files:
        raise ValueError("G5 conformance package file set is not exact")
    bundle = validate_contract(
        contract, contract_path=contract_path, repo_root=repo_root,
        producer_repo_root=producer_repo_root,
    )
    manifest_path = package_dir / "package_manifest.json"
    manifest = load_json(manifest_path)
    _exact_keys(
        manifest,
        {"schema_version", "package_schema_version", "package_id", "protocol_id",
         "protocol_sha256", "created_at", "completed_at", "artifacts", "record_count",
         "cell_count", "complete", "atomic_publish", "manifest_written_last",
         "model_loaded", "scientific_gate_evaluated", "replication_opened",
         "evidence_stage", "claim_classification"},
        "G5 package manifest",
    )
    if (
        manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION
        or manifest.get("package_schema_version") != PACKAGE_SCHEMA_VERSION
        or not isinstance(manifest.get("package_id"), str)
        or not manifest["package_id"].startswith("g5-runner-conformance-")
        or manifest.get("protocol_id") != PROTOCOL_ID
        or manifest.get("protocol_sha256") != PROTOCOL_SHA256
        or manifest.get("record_count") != 270 or manifest.get("cell_count") != 9
        or manifest.get("complete") is not True or manifest.get("atomic_publish") is not True
        or manifest.get("manifest_written_last") is not True
        or manifest.get("model_loaded") is not False
        or manifest.get("scientific_gate_evaluated") is not False
        or manifest.get("replication_opened") is not False
        or manifest.get("evidence_stage") != "E1"
        or manifest.get("claim_classification") != "synthetic_software_conformance_only_not_g5_measurement"
    ):
        raise ValueError("G5 conformance manifest identity or boundary drifted")
    artifacts = _mapping(manifest.get("artifacts"), "manifest artifacts")
    if set(artifacts) != set(PACKAGE_PATHS):
        raise ValueError("G5 conformance manifest artifact map is incomplete")
    artifact_paths: list[Path] = []
    for role, relative in PACKAGE_PATHS.items():
        item = _mapping(artifacts.get(role), f"{role} artifact")
        _exact_keys(item, {"path", "sha256", "size_bytes"}, f"{role} artifact")
        path = package_dir / relative
        artifact_paths.append(path)
        if item.get("path") != relative or item.get("sha256") != sha256_file(path) or item.get("size_bytes") != path.stat().st_size:
            raise ValueError(f"G5 conformance artifact hash or size drifted: {role}")
    if require_manifest_mtime and any(manifest_path.stat().st_mtime_ns < path.stat().st_mtime_ns for path in artifact_paths):
        raise ValueError("G5 package manifest was not written last")

    fixture = load_json(package_dir / PACKAGE_PATHS["fixture"])
    expected_result, expected_cost = independently_recompute(fixture, bundle)
    observed_result = load_json(package_dir / PACKAGE_PATHS["cell_results"])
    observed_cost = load_json(package_dir / PACKAGE_PATHS["cost_ledger"])
    observed_checks = load_json(package_dir / PACKAGE_PATHS["checks"])
    _equivalent(observed_result, expected_result, label="independent fixed-map result replay")
    _validate_exact_cost_components(observed_cost, expected_cost)
    _equivalent(observed_cost, expected_cost, label="independent cell-cost replay")
    _equivalent(observed_checks, expected_checks(), label="producer check replay")

    provenance = load_json(package_dir / PACKAGE_PATHS["provenance"])
    if (
        provenance.get("schema_version") != PROVENANCE_SCHEMA_VERSION
        or provenance.get("protocol_id") != PROTOCOL_ID
        or provenance.get("protocol_sha256") != PROTOCOL_SHA256
        or provenance.get("producer_commit") != PRODUCER_REVISION
        or not all(isinstance(provenance.get(field), str) and provenance[field] for field in ("python", "torch", "numpy"))
        or provenance.get("synthetic_conformance_only") is not True
        or provenance.get("model_loaded") is not False
        or provenance.get("scientific_execution_authorized") is not False
        or provenance.get("replication_opened") is not False
    ):
        raise ValueError("G5 producer provenance boundary drifted")
    telemetry = load_json(package_dir / PACKAGE_PATHS["telemetry"])
    if (
        telemetry.get("schema_version") != TELEMETRY_SCHEMA_VERSION
        or telemetry.get("device") != "cpu_synthetic_only"
        or telemetry.get("record_count") != 270 or telemetry.get("cell_count") != 9
        or telemetry.get("model_loaded") is not False
        or telemetry.get("raw_neural_payload_persisted") is not False
        or telemetry.get("wall_time_memory_io_energy_financial_combined_with_flops") is not False
        or not isinstance(telemetry.get("wall_time_seconds"), (int, float))
        or not math.isfinite(float(telemetry["wall_time_seconds"]))
        or float(telemetry["wall_time_seconds"]) <= 0
        or not isinstance(telemetry.get("peak_rss"), int) or telemetry["peak_rss"] <= 0
        or telemetry.get("peak_rss_unit") != "bytes"
    ):
        raise ValueError("G5 producer telemetry boundary drifted")
    return {
        "schema_version": VALIDATION_SCHEMA_VERSION,
        "valid": True,
        "contract_id": CONTRACT_ID,
        "contract_sha256": EXPECTED_CONTRACT_SHA256,
        "producer_source_revision": PRODUCER_REVISION,
        "package_id": manifest["package_id"],
        "protocol_id": PROTOCOL_ID,
        "cell_count": 9,
        "record_count": 270,
        "producer_required_checks_passed": len(PRODUCER_CHECK_IDS),
        "independent_consumer_checks_passed": len(CONSUMER_CHECK_IDS),
        "model_loaded": False,
        "scientific_gate_evaluated": False,
        "replication_opened": False,
        "g5_scientific_execution_authorized": False,
        "next_gate": "new_source_bound_g5_execution_protocol_and_explicit_one_shot_authorization",
        "claim_classification": "source_bound_producer_and_independent_consumer_synthetic_conformance_only",
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Independently validate a source-bound synthetic G5 runner package."
    )
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--producer-repo-root", type=Path, required=True)
    parser.add_argument("--package-dir", type=Path, required=True)
    parser.add_argument(
        "--git-reference", action="store_true",
        help="Validate a committed reference package without relying on Git-lost mtimes.",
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
        OSError, TypeError, ValueError, json.JSONDecodeError,
        subprocess.CalledProcessError,
    ) as error:
        print(json.dumps({
            "schema_version": VALIDATION_SCHEMA_VERSION,
            "valid": False,
            "g5_scientific_execution_authorized": False,
            "error": str(error),
        }, indent=2, sort_keys=True))
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
