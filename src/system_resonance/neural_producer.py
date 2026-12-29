"""Fail-closed G2 producer and query contracts for Neural Geometry outputs.

This module validates metadata, provenance, query identity, cost policy, split
isolation, and leakage controls. It does not read Neural Geometry payload bytes,
search for shortcuts, or evaluate a resonance certificate.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from typing import Any, Mapping, Sequence


CONTRACT_SCHEMA_VERSION = "neural-producer-query-contract.v0.1"
CONTRACT_CLAIM_CLASSIFICATION = (
    "producer_query_contract_only_not_reducibility_evidence"
)

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_GIT_REVISION = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
_TOP_LEVEL_KEYS = {
    "schema_version",
    "contract_id",
    "contract_status",
    "evidence_stage",
    "claim_classification",
    "upstream_reducibility_contract",
    "producer_source_binding",
    "historical_payload",
    "system",
    "observer_frame",
    "reducibility_query",
    "target_semantics",
    "baseline",
    "cost_policy",
    "split_policy",
    "controls",
    "leakage_firewall",
    "finding_policy",
    "claims_not_supported",
    "stop_conditions",
}
_SOURCE_ROLES = {
    "benchmark_run_manifest",
    "metric_bundle_manifest",
    "activation_manifest",
    "behavior_manifest",
    "split_manifest",
    "model_registry",
    "producer_runner",
    "legacy_payload_disposition",
    "family_disposition_matrix",
}
_EXPECTED_PAYLOAD_FILES = {
    "activations/final_token_layers_12_24.safetensors",
    "behavior/final_token_layers_12_24.jsonl",
    "cyclic_benchmark_execution_plan.json",
    "metrics/metric_bundle.json",
    "payload_run_summary.json",
}
_METRIC_FAMILIES = (
    "projection_shadow",
    "structural_observability",
    "local_geometry_distortion",
    "observer_metric_error",
)
_PROSPECTIVE_ROLES = (
    "shortcut_training",
    "shortcut_calibration",
    "primary_evaluation",
    "replication",
)
_CONTROL_KINDS = {
    "direct-replay-baseline": "baseline",
    "training-mean-target": "negative",
    "layer12-persistence": "baseline",
    "target-permutation": "destructive",
    "flat-feature-no-geometry": "ablation",
}
_HISTORICAL_ALLOWED_USES = {
    "metadata_only_source_availability_check",
    "producer_shape_compatibility_planning",
    "non_claim_bearing_adapter_smoke",
}
_HISTORICAL_PROHIBITED_USES = {
    "shortcut_training",
    "threshold_calibration",
    "retrospective_scientific_gating",
    "prospective_evaluation",
    "family_aggregation",
    "reducibility_or_resonance_claim",
}


def load_neural_producer_contract(
    path: Path,
    *,
    producer_repo_root: Path | None = None,
    reducibility_repo_root: Path | None = None,
    lab_root: Path | None = None,
) -> dict[str, Any]:
    """Load G2 and optionally verify both source repos and payload presence."""

    record = json.loads(path.read_text(encoding="utf-8"))
    contract = _mapping(record, "producer query contract")
    validate_neural_producer_contract(
        contract,
        repo_root=path.resolve().parents[1],
    )
    source_records: dict[str, Any] | None = None
    if producer_repo_root is not None:
        source_records = _verify_producer_source(
            contract,
            producer_repo_root,
        )
        _verify_source_semantics(contract, source_records)
    if reducibility_repo_root is not None:
        _verify_reducibility_source(contract, reducibility_repo_root)
    payload_present = False
    if lab_root is not None:
        _verify_payload_presence(contract, lab_root)
        payload_present = True
    return {
        "contract": dict(contract),
        "validation": {
            "record_type": "neural-producer-query-validation.v0.1",
            "valid": True,
            "contract_id": contract["contract_id"],
            "evidence_stage": "E1",
            "system_id": contract["system"]["system_id"],
            "frame_id": contract["observer_frame"]["frame_id"],
            "query_id": contract["reducibility_query"]["query_id"],
            "query_horizon": contract["reducibility_query"]["horizon"],
            "query_tolerance": contract["reducibility_query"][
                "tolerance"
            ],
            "source_files_verified": source_records is not None,
            "reducibility_schemas_verified": (
                reducibility_repo_root is not None
            ),
            "historical_payload_present": payload_present,
            "historical_payload_bytes_read": False,
            "historical_payload_scientific_claim_authorized": False,
            "shortcut_search_authorized": False,
            "reducibility_claim_authorized": False,
            "resonance_claim_authorized": False,
            "next_stage": "retrospective_adapter_feasibility",
        },
    }


def validate_neural_producer_contract(
    record: Mapping[str, Any],
    *,
    repo_root: Path,
) -> dict[str, Any]:
    """Validate one in-memory contract without touching external sources."""

    contract = _mapping(record, "producer query contract")
    _validate_contract(contract, repo_root=repo_root.resolve())
    return dict(contract)


def assign_prospective_split(
    group_id: str,
    split_policy: Mapping[str, Any],
) -> str:
    """Assign an entity group before generation using the frozen hash rule."""

    _text(group_id, "group_id")
    salt = _text(split_policy.get("split_salt"), "split_salt")
    digest = hashlib.sha256(f"{salt}:{group_id}".encode("utf-8")).digest()
    bucket = int.from_bytes(digest[:8], "big") % 100
    ranges = split_policy.get("prospective_ranges")
    if not isinstance(ranges, list):
        raise ValueError("prospective_ranges must be a list")
    for item in ranges:
        split_range = _mapping(item, "prospective split range")
        lower = _integer(split_range.get("lower_inclusive"), "split lower")
        upper = _integer(split_range.get("upper_exclusive"), "split upper")
        if lower <= bucket < upper:
            return _text(split_range.get("role"), "split role")
    raise ValueError("prospective split ranges do not cover the hash bucket")


def deterministic_target_permutation(
    record_ids: Sequence[str],
    *,
    seed: int,
) -> dict[str, str]:
    """Return a deterministic, margin-preserving derangement of target IDs."""

    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("permutation seed must be an integer")
    ordered = sorted(_text(value, "record_id") for value in record_ids)
    if len(ordered) < 2 or len(ordered) != len(set(ordered)):
        raise ValueError("target permutation requires unique record IDs")
    seed_digest = hashlib.sha256(str(seed).encode("utf-8")).digest()
    offset = int.from_bytes(seed_digest[:8], "big") % (len(ordered) - 1) + 1
    rotated = ordered[offset:] + ordered[:offset]
    return dict(zip(ordered, rotated, strict=True))


def _validate_contract(
    contract: Mapping[str, Any],
    *,
    repo_root: Path,
) -> None:
    _require_exact_keys(contract, _TOP_LEVEL_KEYS, "producer query contract")
    if contract["schema_version"] != CONTRACT_SCHEMA_VERSION:
        raise ValueError("unsupported producer query schema")
    if contract["contract_status"] != "frozen_before_shortcut_search":
        raise ValueError("contract must be frozen before shortcut search")
    if contract["evidence_stage"] != "E1":
        raise ValueError("producer query contract must remain E1")
    if contract["claim_classification"] != CONTRACT_CLAIM_CLASSIFICATION:
        raise ValueError("producer query contract cannot classify as evidence")
    _text(contract["contract_id"], "contract_id")

    upstream = _mapping(
        contract["upstream_reducibility_contract"],
        "upstream_reducibility_contract",
    )
    _require_exact_keys(
        upstream,
        {
            "binding_id",
            "binding_protocol_path",
            "binding_protocol_sha256",
            "source_revision",
            "query_schema",
            "cost_schema",
        },
        "upstream_reducibility_contract",
    )
    binding_path = _safe_relative_path(
        _text(upstream["binding_protocol_path"], "binding protocol path")
    )
    binding_digest = _sha256_file(repo_root / binding_path)
    if binding_digest != upstream["binding_protocol_sha256"]:
        raise ValueError("local reducibility binding hash mismatch")
    binding = json.loads((repo_root / binding_path).read_text(encoding="utf-8"))
    if binding.get("binding_id") != upstream["binding_id"]:
        raise ValueError("local reducibility binding ID mismatch")
    if binding.get("source_revision") != upstream["source_revision"]:
        raise ValueError("reducibility source revision mismatch")
    _validate_bound_schema(upstream["query_schema"], "query_schema")
    _validate_bound_schema(upstream["cost_schema"], "cost_schema")

    source = _mapping(
        contract["producer_source_binding"],
        "producer_source_binding",
    )
    _require_exact_keys(
        source,
        {"repository", "revision", "source_files"},
        "producer_source_binding",
    )
    _text(source["repository"], "producer repository")
    revision = _text(source["revision"], "producer revision")
    if not _GIT_REVISION.fullmatch(revision):
        raise ValueError("producer revision must be a Git commit hash")
    source_files = source["source_files"]
    if not isinstance(source_files, list):
        raise ValueError("source_files must be a list")
    roles: set[str] = set()
    paths: set[str] = set()
    for index, value in enumerate(source_files):
        source_file = _mapping(value, f"source_files[{index}]")
        _require_exact_keys(
            source_file,
            {"role", "path", "sha256"},
            f"source_files[{index}]",
        )
        role = _text(source_file["role"], "source file role")
        path = _safe_relative_path(
            _text(source_file["path"], "source file path")
        )
        _sha256(source_file["sha256"], "source file sha256")
        if role in roles or path in paths:
            raise ValueError("source file roles and paths must be unique")
        roles.add(role)
        paths.add(path)
    if roles != _SOURCE_ROLES:
        raise ValueError("producer source roles are incomplete or unexpected")

    historical = _mapping(contract["historical_payload"], "historical_payload")
    _validate_historical_payload(historical)
    system = _mapping(contract["system"], "system")
    _validate_system(system)
    frame = _mapping(contract["observer_frame"], "observer_frame")
    _validate_observer_frame(frame)
    query = _mapping(contract["reducibility_query"], "reducibility_query")
    _validate_query(query, frame)
    target = _mapping(contract["target_semantics"], "target_semantics")
    _validate_target_semantics(target, query)
    baseline = _mapping(contract["baseline"], "baseline")
    _validate_baseline(baseline, frame)
    cost = _mapping(contract["cost_policy"], "cost_policy")
    _validate_cost_policy(cost)
    split = _mapping(contract["split_policy"], "split_policy")
    _validate_split_policy(split)
    _validate_controls(contract["controls"])
    _validate_true_policy(
        contract["leakage_firewall"],
        "leakage_firewall",
        list_key="prohibited_input_patterns",
    )
    _validate_true_policy(contract["finding_policy"], "finding_policy")
    _string_list(contract["claims_not_supported"], "claims_not_supported")
    _string_list(contract["stop_conditions"], "stop_conditions")


def _validate_historical_payload(historical: Mapping[str, Any]) -> None:
    required = {
        "lab_root_relative_path",
        "expected_files",
        "availability_policy",
        "lineage_id",
        "run_id",
        "run_manifest_id",
        "identity_sha256",
        "artifact_set_sha256",
        "disposition_subject_sha256",
        "disposition_status",
        "payload_preserved_in_place",
        "retrospective_gating_authorized",
        "scientific_claim_authorized",
        "family_aggregation_authorized",
        "manifest_id_collision",
        "allowed_uses",
        "prohibited_uses",
    }
    _require_exact_keys(historical, required, "historical_payload")
    _safe_relative_path(
        _text(historical["lab_root_relative_path"], "historical payload path")
    )
    if set(_string_list(historical["expected_files"], "expected_files")) != (
        _EXPECTED_PAYLOAD_FILES
    ):
        raise ValueError("historical payload expected-file set changed")
    if historical["availability_policy"] != (
        "metadata_only_path_presence_no_payload_read_or_rehash"
    ):
        raise ValueError("historical payload availability policy changed")
    for name in ("lineage_id", "run_id", "run_manifest_id"):
        _text(historical[name], name)
    for name in (
        "identity_sha256",
        "artifact_set_sha256",
        "disposition_subject_sha256",
    ):
        _sha256(historical[name], name)
    if historical["disposition_status"] != "quarantined_exploratory_only":
        raise ValueError("historical payload must remain quarantined")
    expected_booleans = {
        "payload_preserved_in_place": True,
        "retrospective_gating_authorized": False,
        "scientific_claim_authorized": False,
        "family_aggregation_authorized": False,
        "manifest_id_collision": True,
    }
    for name, expected in expected_booleans.items():
        if historical[name] is not expected:
            raise ValueError(f"historical payload {name} must be {expected}")
    if set(_string_list(historical["allowed_uses"], "allowed_uses")) != (
        _HISTORICAL_ALLOWED_USES
    ):
        raise ValueError("historical payload allowed uses changed")
    if set(
        _string_list(historical["prohibited_uses"], "prohibited_uses")
    ) != _HISTORICAL_PROHIBITED_USES:
        raise ValueError("historical payload prohibited uses changed")


def _validate_system(system: Mapping[str, Any]) -> None:
    _require_exact_keys(
        system,
        {
            "system_id",
            "model_registry_id",
            "model_key",
            "model_id",
            "model_revision",
            "dynamics",
            "task_family",
            "boundary",
        },
        "system",
    )
    for name, value in system.items():
        _text(value, f"system.{name}")
    if not _GIT_REVISION.fullmatch(system["model_revision"]):
        raise ValueError("model revision must be a commit hash")


def _validate_observer_frame(frame: Mapping[str, Any]) -> None:
    _require_exact_keys(
        frame,
        {
            "frame_id",
            "unit_of_analysis",
            "source_layer_index",
            "target_layer_index",
            "token_position",
            "hook_point",
            "aggregation",
            "accessible_fields",
            "prohibited_fields",
            "metric_family_order",
        },
        "observer_frame",
    )
    for name in (
        "frame_id",
        "unit_of_analysis",
        "token_position",
        "hook_point",
        "aggregation",
    ):
        _text(frame[name], f"observer_frame.{name}")
    source_layer = _integer(frame["source_layer_index"], "source layer")
    target_layer = _integer(frame["target_layer_index"], "target layer")
    if source_layer < 0 or target_layer <= source_layer:
        raise ValueError("observer layers must be ordered and nonnegative")
    accessible = _string_list(frame["accessible_fields"], "accessible_fields")
    prohibited = _string_list(frame["prohibited_fields"], "prohibited_fields")
    if set(accessible) & set(prohibited):
        raise ValueError("accessible and prohibited observer fields overlap")
    if not any("layer24" in value for value in prohibited):
        raise ValueError("target-layer fields must be explicitly prohibited")
    if tuple(frame["metric_family_order"]) != _METRIC_FAMILIES:
        raise ValueError("observer metric family order changed")


def _validate_query(query: Mapping[str, Any], frame: Mapping[str, Any]) -> None:
    _require_exact_keys(
        query,
        {
            "query_id",
            "observable",
            "horizon",
            "tolerance",
            "error_metric",
            "evaluation_distribution_id",
        },
        "reducibility_query",
    )
    for name in ("query_id", "error_metric", "evaluation_distribution_id"):
        _text(query[name], f"reducibility_query.{name}")
    observable = _mapping(query["observable"], "query observable")
    _require_exact_keys(
        observable,
        {
            "input",
            "target",
            "target_layer_index",
            "metric_family_order",
            "coarse_grained",
        },
        "query observable",
    )
    _text(observable["input"], "query input")
    _text(observable["target"], "query target")
    if observable["coarse_grained"] is not True:
        raise ValueError("G2 query must remain explicitly coarse-grained")
    if tuple(observable["metric_family_order"]) != _METRIC_FAMILIES:
        raise ValueError("query metric family order changed")
    source_layer = frame["source_layer_index"]
    target_layer = frame["target_layer_index"]
    if observable["target_layer_index"] != target_layer:
        raise ValueError("query target layer must match observer frame")
    if query["horizon"] != target_layer - source_layer:
        raise ValueError("query horizon must equal the declared layer gap")
    _nonnegative_number(query["tolerance"], "query tolerance")


def _validate_target_semantics(
    target: Mapping[str, Any],
    query: Mapping[str, Any],
) -> None:
    _require_exact_keys(
        target,
        {
            "normalization",
            "primary_tolerance",
            "tolerance_basis",
            "coverage_floor",
            "baseline_replay_tolerance",
            "exploratory_tolerance_grid",
            "claim_promotion_uses_primary_tolerance_only",
            "continuous_error_distribution_required",
        },
        "target_semantics",
    )
    _text(target["normalization"], "target normalization")
    _text(target["tolerance_basis"], "tolerance basis")
    primary = _nonnegative_number(
        target["primary_tolerance"],
        "primary tolerance",
    )
    if primary != query["tolerance"]:
        raise ValueError("query and target primary tolerance must match")
    coverage = _number(target["coverage_floor"], "coverage floor")
    if not 0 < coverage <= 1:
        raise ValueError("coverage floor must be in (0, 1]")
    _nonnegative_number(
        target["baseline_replay_tolerance"],
        "baseline replay tolerance",
    )
    grid = target["exploratory_tolerance_grid"]
    if not isinstance(grid, list) or not grid:
        raise ValueError("exploratory tolerance grid must be non-empty")
    values = [_nonnegative_number(value, "grid tolerance") for value in grid]
    if values != sorted(set(values)) or primary not in values:
        raise ValueError("tolerance grid must be sorted, unique, and primary")
    for name in (
        "claim_promotion_uses_primary_tolerance_only",
        "continuous_error_distribution_required",
    ):
        if target[name] is not True:
            raise ValueError(f"target semantics {name} must be true")


def _validate_baseline(
    baseline: Mapping[str, Any],
    frame: Mapping[str, Any],
) -> None:
    _require_exact_keys(
        baseline,
        {
            "baseline_id",
            "kind",
            "input_frame_id",
            "start_layer_exclusive",
            "end_layer_inclusive",
            "execution",
            "verification",
            "same_query_required",
            "same_evaluation_groups_required",
            "same_error_metric_required",
            "same_tolerance_required",
        },
        "baseline",
    )
    for name in ("baseline_id", "input_frame_id", "execution", "verification"):
        _text(baseline[name], f"baseline.{name}")
    if baseline["kind"] != "direct_replay":
        raise ValueError("baseline must remain direct replay")
    if baseline["input_frame_id"] != frame["frame_id"]:
        raise ValueError("baseline frame must match observer frame")
    if baseline["start_layer_exclusive"] != frame["source_layer_index"]:
        raise ValueError("baseline start layer mismatch")
    if baseline["end_layer_inclusive"] != frame["target_layer_index"]:
        raise ValueError("baseline end layer mismatch")
    for name in (
        "same_query_required",
        "same_evaluation_groups_required",
        "same_error_metric_required",
        "same_tolerance_required",
    ):
        if baseline[name] is not True:
            raise ValueError(f"baseline comparability {name} must be true")


def _validate_cost_policy(cost: Mapping[str, Any]) -> None:
    _require_exact_keys(
        cost,
        {
            "primary",
            "secondary_diagnostic",
            "amortization_sensitivity_multipliers",
            "break_even_query_count_required",
            "cross_unit_scalar_combination_forbidden",
            "post_evaluation_cost_rule_changes_forbidden",
        },
        "cost_policy",
    )
    primary = _mapping(cost["primary"], "primary cost")
    _require_exact_keys(
        primary,
        {
            "unit",
            "measurement_method",
            "evaluation_queries",
            "amortization_queries",
            "baseline_components",
            "shortcut_components",
            "operator_accounting",
        },
        "primary cost",
    )
    if primary["unit"] != "flop_estimate":
        raise ValueError("primary cost must use flop_estimate")
    if primary["measurement_method"] != "estimated":
        raise ValueError("primary FLOP cost must be estimated")
    for name in ("evaluation_queries", "amortization_queries", "operator_accounting"):
        _text(primary[name], f"primary cost {name}")
    if set(primary["baseline_components"]) != {"execution", "verification"}:
        raise ValueError("baseline cost components are incomplete")
    if set(primary["shortcut_components"]) != {
        "frame_construction",
        "training",
        "inference",
        "verification",
    }:
        raise ValueError("shortcut cost components are incomplete")
    secondary = _mapping(cost["secondary_diagnostic"], "secondary cost")
    _require_exact_keys(
        secondary,
        {
            "unit",
            "measurement_method",
            "same_device_and_precision_required",
            "warmup_repetitions",
            "measured_repetitions",
            "aggregate",
            "claim_bearing",
        },
        "secondary cost",
    )
    if secondary["unit"] != "wall_time_seconds":
        raise ValueError("secondary cost must use wall_time_seconds")
    if secondary["measurement_method"] != "measured":
        raise ValueError("secondary wall time must be measured")
    if secondary["same_device_and_precision_required"] is not True:
        raise ValueError("wall-time paths must share device and precision")
    if secondary["claim_bearing"] is not False:
        raise ValueError("secondary wall time must remain diagnostic")
    if _integer(secondary["warmup_repetitions"], "warmups") < 1:
        raise ValueError("at least one warmup is required")
    if _integer(secondary["measured_repetitions"], "repetitions") < 3:
        raise ValueError("at least three measured repetitions are required")
    if secondary["aggregate"] != "median":
        raise ValueError("wall-time aggregate must remain median")
    multipliers = cost["amortization_sensitivity_multipliers"]
    if multipliers != [1, 10, 100]:
        raise ValueError("amortization sensitivity multipliers changed")
    for name in (
        "break_even_query_count_required",
        "cross_unit_scalar_combination_forbidden",
        "post_evaluation_cost_rule_changes_forbidden",
    ):
        if cost[name] is not True:
            raise ValueError(f"cost safeguard {name} must be true")


def _validate_split_policy(split: Mapping[str, Any]) -> None:
    _require_exact_keys(
        split,
        {
            "historical_payload_role",
            "historical_payload_excluded_from_all_prospective_splits",
            "prospective_generation_required",
            "assignment_unit",
            "assignment_hash",
            "split_salt",
            "prospective_ranges",
            "system_family_transfer_holdout",
            "primary_and_replication_untouched_until_declared_stage",
        },
        "split_policy",
    )
    if split["historical_payload_role"] != "retrospective_adapter_only":
        raise ValueError("historical payload split role changed")
    for name in (
        "historical_payload_excluded_from_all_prospective_splits",
        "prospective_generation_required",
        "primary_and_replication_untouched_until_declared_stage",
    ):
        if split[name] is not True:
            raise ValueError(f"split safeguard {name} must be true")
    for name in (
        "assignment_unit",
        "assignment_hash",
        "split_salt",
        "system_family_transfer_holdout",
    ):
        _text(split[name], f"split_policy.{name}")
    ranges = split["prospective_ranges"]
    if not isinstance(ranges, list) or len(ranges) != 4:
        raise ValueError("split policy requires exactly four ranges")
    cursor = 0
    roles = []
    for value in ranges:
        item = _mapping(value, "prospective split range")
        _require_exact_keys(
            item,
            {"role", "lower_inclusive", "upper_exclusive", "allowed_use"},
            "prospective split range",
        )
        role = _text(item["role"], "prospective role")
        lower = _integer(item["lower_inclusive"], "range lower")
        upper = _integer(item["upper_exclusive"], "range upper")
        _text(item["allowed_use"], "range allowed use")
        if lower != cursor or upper <= lower:
            raise ValueError("prospective split ranges must be contiguous")
        cursor = upper
        roles.append(role)
    if cursor != 100 or tuple(roles) != _PROSPECTIVE_ROLES:
        raise ValueError("prospective split ranges must cover 0..100 in order")


def _validate_controls(value: Any) -> None:
    if not isinstance(value, list) or len(value) != len(_CONTROL_KINDS):
        raise ValueError("controls must contain the frozen control set")
    seen = set()
    permutation_found = False
    for index, raw in enumerate(value):
        control = _mapping(raw, f"controls[{index}]")
        _require_exact_keys(
            control,
            {"control_id", "kind", "definition", "required_disposition"},
            f"controls[{index}]",
        )
        control_id = _text(control["control_id"], "control_id")
        if control_id in seen or _CONTROL_KINDS.get(control_id) != control["kind"]:
            raise ValueError("control ID, uniqueness, or kind changed")
        seen.add(control_id)
        _text(control["definition"], "control definition")
        _text(control["required_disposition"], "control disposition")
        if control_id == "target-permutation":
            permutation_found = "73021" in control["definition"]
    if seen != set(_CONTROL_KINDS) or not permutation_found:
        raise ValueError("frozen control set or permutation seed changed")


def _validate_true_policy(
    value: Any,
    label: str,
    *,
    list_key: str | None = None,
) -> None:
    policy = _mapping(value, label)
    if not policy:
        raise ValueError(f"{label} must be non-empty")
    for name, item in policy.items():
        if list_key is not None and name == list_key:
            _string_list(item, f"{label}.{name}")
        elif item is not True:
            raise ValueError(f"{label}.{name} must be true")


def _verify_producer_source(
    contract: Mapping[str, Any],
    root_path: Path,
) -> dict[str, Any]:
    source = contract["producer_source_binding"]
    revision = source["revision"]
    root = root_path.expanduser().resolve()
    _verify_git_commit(root, revision)
    records: dict[str, Any] = {}
    for value in source["source_files"]:
        relative_path = _safe_relative_path(value["path"])
        payload = _git_blob(root, revision, relative_path)
        digest = hashlib.sha256(payload).hexdigest()
        if digest != value["sha256"]:
            raise ValueError(f"producer source hash mismatch: {relative_path}")
        if relative_path.endswith(".json"):
            records[value["role"]] = json.loads(payload)
    return records


def _verify_reducibility_source(
    contract: Mapping[str, Any],
    root_path: Path,
) -> None:
    upstream = contract["upstream_reducibility_contract"]
    root = root_path.expanduser().resolve()
    revision = upstream["source_revision"]
    _verify_git_commit(root, revision)
    for key in ("query_schema", "cost_schema"):
        schema = upstream[key]
        payload = _git_blob(root, revision, _safe_relative_path(schema["path"]))
        if hashlib.sha256(payload).hexdigest() != schema["sha256"]:
            raise ValueError(f"reducibility {key} hash mismatch")


def _verify_source_semantics(
    contract: Mapping[str, Any],
    records: Mapping[str, Any],
) -> None:
    system = contract["system"]
    frame = contract["observer_frame"]
    historical = contract["historical_payload"]
    run = records["benchmark_run_manifest"]
    if run.get("run_manifest_id") != historical["run_manifest_id"]:
        raise ValueError("producer run-manifest ID mismatch")
    if run.get("model_ref", {}).get("model_key") != system["model_key"]:
        raise ValueError("producer model key mismatch")
    if run.get("model_ref", {}).get("model_revision") != system["model_revision"]:
        raise ValueError("producer model revision mismatch")
    if run.get("frame_policy", {}).get("layer_indices") != [
        frame["source_layer_index"],
        frame["target_layer_index"],
    ]:
        raise ValueError("producer layer policy mismatch")
    if run.get("frame_policy", {}).get("token_position") != frame["token_position"]:
        raise ValueError("producer token-position mismatch")

    metrics = records["metric_bundle_manifest"]
    if tuple(metrics.get("metric_families", ())) != _METRIC_FAMILIES:
        raise ValueError("producer metric-family order mismatch")
    shared_manifest_id = run.get("run_manifest_id")
    for role in ("metric_bundle_manifest", "activation_manifest", "behavior_manifest"):
        if records[role].get("run_manifest_id") != shared_manifest_id:
            raise ValueError(f"{role} run-manifest binding mismatch")
    split_id = records["split_manifest"].get("split_manifest_id")
    if split_id != run.get("split_manifest_id"):
        raise ValueError("producer split-manifest binding mismatch")

    models = records["model_registry"].get("models", [])
    model = next(
        (item for item in models if item.get("model_key") == system["model_key"]),
        None,
    )
    if model is None or model.get("revision") != system["model_revision"]:
        raise ValueError("producer model registry binding mismatch")

    entries = records["legacy_payload_disposition"].get("entries", [])
    entry = next(
        (item for item in entries if item.get("lineage_id") == historical["lineage_id"]),
        None,
    )
    if entry is None:
        raise ValueError("historical lineage is absent from disposition")
    for name in (
        "run_id",
        "run_manifest_id",
        "identity_sha256",
        "artifact_set_sha256",
        "disposition_subject_sha256",
        "disposition_status",
        "payload_preserved_in_place",
        "retrospective_gating_authorized",
        "scientific_claim_authorized",
        "family_aggregation_authorized",
    ):
        if entry.get(name) != historical[name]:
            raise ValueError(f"historical disposition {name} mismatch")
    rows = records["family_disposition_matrix"].get("rows", [])
    row = next(
        (item for item in rows if item.get("lineage_id") == historical["lineage_id"]),
        None,
    )
    if row is None or row.get("aggregate_conclusion_included") is not False:
        raise ValueError("historical family exclusion is not preserved")
    if row.get("manifest_id_collision") is not historical["manifest_id_collision"]:
        raise ValueError("historical manifest-collision status mismatch")


def _verify_payload_presence(contract: Mapping[str, Any], root_path: Path) -> None:
    root = root_path.expanduser().resolve()
    if not root.is_dir():
        raise ValueError("lab root does not exist")
    historical = contract["historical_payload"]
    payload_root = (root / historical["lab_root_relative_path"]).resolve()
    _require_within(payload_root, root, "historical payload")
    if not payload_root.is_dir():
        raise ValueError("historical payload directory does not exist")
    for value in historical["expected_files"]:
        relative_path = _safe_relative_path(value)
        path = (payload_root / relative_path).resolve()
        _require_within(path, payload_root, "historical payload file")
        if not path.is_file():
            raise ValueError(f"missing historical payload file: {relative_path}")


def _validate_bound_schema(value: Any, label: str) -> None:
    schema = _mapping(value, label)
    _require_exact_keys(schema, {"schema_id", "path", "sha256"}, label)
    _text(schema["schema_id"], f"{label}.schema_id")
    _safe_relative_path(_text(schema["path"], f"{label}.path"))
    _sha256(schema["sha256"], f"{label}.sha256")


def _verify_git_commit(root: Path, revision: str) -> None:
    if not root.is_dir():
        raise ValueError("source repository root does not exist")
    try:
        subprocess.run(
            ["git", "cat-file", "-e", f"{revision}^{{commit}}"],
            cwd=root,
            check=True,
            capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise ValueError("bound source Git revision is unavailable") from error


def _git_blob(root: Path, revision: str, relative_path: str) -> bytes:
    try:
        result = subprocess.run(
            ["git", "show", f"{revision}:{relative_path}"],
            cwd=root,
            check=True,
            capture_output=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise ValueError(f"cannot read bound source file: {relative_path}") from error
    return result.stdout


def _sha256_file(path: Path) -> str:
    if not path.is_file():
        raise ValueError(f"missing bound local file: {path}")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _sha256(value: Any, label: str) -> str:
    result = _text(value, label)
    if not _SHA256.fullmatch(result):
        raise ValueError(f"{label} must be a lowercase SHA-256")
    return result


def _safe_relative_path(value: str) -> str:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError("bound path must be repository-relative")
    return path.as_posix()


def _require_within(path: Path, root: Path, label: str) -> None:
    try:
        path.relative_to(root)
    except ValueError as error:
        raise ValueError(f"{label} escapes its declared root") from error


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


def _text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a non-empty string")
    return value


def _string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{label} must be a non-empty list")
    result = [_text(item, f"{label} item") for item in value]
    if len(result) != len(set(result)):
        raise ValueError(f"{label} contains duplicates")
    return result


def _integer(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} must be an integer")
    return value


def _number(value: Any, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a number")
    result = float(value)
    if result != result or result in {float("inf"), float("-inf")}:
        raise ValueError(f"{label} must be finite")
    return result


def _nonnegative_number(value: Any, label: str) -> float:
    result = _number(value, label)
    if result < 0:
        raise ValueError(f"{label} must be nonnegative")
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the frozen Neural Geometry G2 producer query.",
    )
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--producer-repo-root", type=Path)
    parser.add_argument("--reducibility-repo-root", type=Path)
    parser.add_argument("--lab-root", type=Path)
    args = parser.parse_args(argv)
    try:
        result = load_neural_producer_contract(
            args.contract,
            producer_repo_root=args.producer_repo_root,
            reducibility_repo_root=args.reducibility_repo_root,
            lab_root=args.lab_root,
        )
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(
            json.dumps(
                {
                    "record_type": "neural-producer-query-validation.v0.1",
                    "valid": False,
                    "error": str(error),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 1
    print(json.dumps(result["validation"], indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
