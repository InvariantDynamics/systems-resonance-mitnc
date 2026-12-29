"""G3 structural compatibility audit for a quarantined Neural Geometry payload.

The adapter reads JSON structure, JSONL identifiers, and the SafeTensors header.
It never reads activation tensor data, evaluates metric or behavior values,
rehashes payload files, fits a model, or authorizes a scientific claim.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
from typing import Any, Mapping, Sequence

from .neural_producer import load_neural_producer_contract


PROTOCOL_SCHEMA_VERSION = "neural-retrospective-adapter-protocol.v0.1"
PROTOCOL_CLAIM_CLASSIFICATION = (
    "compatibility_audit_only_not_reducibility_evidence"
)
_TOP_LEVEL_KEYS = {
    "schema_version",
    "protocol_id",
    "contract_status",
    "evidence_stage",
    "claim_classification",
    "source_query_contract",
    "payload_binding",
    "read_policy",
    "compatibility_requirements",
    "decision_policy",
    "finding_policy",
    "claims_not_supported",
    "stop_conditions",
}
_EXPECTED_FILES = {
    "activations/final_token_layers_12_24.safetensors",
    "behavior/final_token_layers_12_24.jsonl",
    "cyclic_benchmark_execution_plan.json",
    "metrics/metric_bundle.json",
    "payload_run_summary.json",
}
_INSPECTION_MODES = {
    "activations/final_token_layers_12_24.safetensors": (
        "safetensors_header_only"
    ),
    "behavior/final_token_layers_12_24.jsonl": (
        "keys_types_counts_and_identifiers_only"
    ),
    "cyclic_benchmark_execution_plan.json": (
        "declared_metadata_and_structure_only"
    ),
    "metrics/metric_bundle.json": (
        "keys_types_shapes_and_identifiers_only"
    ),
    "payload_run_summary.json": "declared_metadata_and_structure_only",
}
_REQUIREMENTS = {
    "producer_identity": {
        "model_key",
        "model_id",
        "model_revision",
        "run_id",
        "run_manifest_id",
        "layer_indices",
    },
    "observer_inputs": {
        "layer12_cluster_hidden_states",
        "attention_mask",
        "position_ids",
        "group_id",
        "group_to_tensor_row_mapping",
        "fixed_model_config",
    },
    "target_record": {
        "group_id",
        "layer24_ordered_four_metric_vector",
        "metric_family_order",
        "independent_target_generation_marker",
    },
    "baseline_replay": {
        "full_sequence_layer12_residual_state",
        "attention_mask",
        "position_ids",
        "pinned_blocks_13_through_24",
        "replay_fidelity_instrumentation",
    },
    "cost_instrumentation": {
        "flop_estimator_version",
        "baseline_execution_flops",
        "baseline_verification_flops",
        "shortcut_frame_construction_flops",
        "shortcut_training_flops",
        "shortcut_inference_flops",
        "shortcut_verification_flops",
        "query_count_and_amortization_ledger",
    },
    "prospective_provenance": {
        "origin_commit",
        "runtime_versions",
        "lockfile_hash",
        "hardware_identity",
        "worktree_state",
        "unique_run_manifest_id",
        "pre_generation_split_assignment",
    },
}
_READ_GUARDS = {
    "activation_tensor_data_read_forbidden",
    "metric_or_behavior_value_analysis_forbidden",
    "payload_file_rehash_forbidden",
    "training_tuning_or_scientific_gating_forbidden",
    "raw_values_in_report_forbidden",
    "payload_mutation_forbidden",
}
_FINDING_GUARDS = {
    "preserve_compatible_missing_ambiguous_and_blocking_fields",
    "preserve_controls_and_prompt_set_inventory",
    "emit_prospective_generation_requirements",
    "forbid_shortcut_or_metric_performance_summary",
    "forbid_retrospective_promotion",
    "failed_compatibility_not_global_irreducibility",
}
_TENSOR_NAME = re.compile(
    r"^(?P<prompt_set>.+)__layer_(?P<layer>\d+)__"
    r"(?P<role>source|distance_unit)_final_token$"
)
_MAX_SAFETENSORS_HEADER_BYTES = 16 * 1024 * 1024


def load_neural_adapter_protocol(path: Path) -> dict[str, Any]:
    """Validate the G3 protocol and return its bound G2 contract."""

    record = json.loads(path.read_text(encoding="utf-8"))
    protocol = _mapping(record, "adapter protocol")
    repo_root = path.resolve().parents[1]
    source = _validate_protocol(protocol, repo_root=repo_root)
    return {"protocol": dict(protocol), "source_contract": source}


def validate_neural_adapter_protocol(
    record: Mapping[str, Any],
    *,
    repo_root: Path,
) -> dict[str, Any]:
    """Validate an in-memory G3 protocol without inspecting the payload."""

    protocol = _mapping(record, "adapter protocol")
    source = _validate_protocol(protocol, repo_root=repo_root.resolve())
    return {"protocol": dict(protocol), "source_contract": source}


def run_neural_adapter_feasibility(
    protocol_path: Path,
    *,
    lab_root: Path,
) -> dict[str, Any]:
    """Inspect only payload structure and emit a non-claim-bearing map."""

    loaded = load_neural_adapter_protocol(protocol_path)
    protocol = loaded["protocol"]
    source = loaded["source_contract"]
    payload_root = _payload_root(protocol, lab_root)

    activation = _inspect_safetensors_header(
        payload_root / "activations/final_token_layers_12_24.safetensors"
    )
    behavior = _inspect_behavior_structure(
        payload_root / "behavior/final_token_layers_12_24.jsonl"
    )
    plan = _inspect_plan_structure(
        payload_root / "cyclic_benchmark_execution_plan.json"
    )
    metrics = _inspect_metric_structure(
        payload_root / "metrics/metric_bundle.json"
    )
    summary = _inspect_summary_structure(
        payload_root / "payload_run_summary.json"
    )

    checks = _compatibility_checks(
        source,
        activation=activation,
        behavior=behavior,
        plan=plan,
        metrics=metrics,
        summary=summary,
    )
    identity_passed = _check_status(checks, "producer-identity") == "pass"
    mappable = any(
        _check_status(checks, check_id) == "pass"
        for check_id in (
            "layer12-final-token-structure",
            "layer24-structure",
            "metric-family-declaration",
        )
    )
    required_failures = [
        check["check_id"]
        for check in checks
        if check["required"] and check["status"] != "pass"
    ]
    decision = protocol["decision_policy"]
    if identity_passed and not required_failures:
        status = decision["compatible_status"]
        exit_code = decision["cli_exit_code_compatible"]
    elif identity_passed and mappable:
        status = decision["partial_status"]
        exit_code = decision["cli_exit_code_partial_or_incompatible"]
    else:
        status = decision["incompatible_status"]
        exit_code = decision["cli_exit_code_partial_or_incompatible"]

    prompt_sets = sorted(
        set(activation["prompt_set_ids"])
        | set(behavior["prompt_set_ids"])
        | set(metrics["prompt_set_ids"])
    )
    return {
        "record_type": "neural-retrospective-adapter-compatibility.v0.1",
        "valid_execution": True,
        "protocol_id": protocol["protocol_id"],
        "evidence_stage": "E1",
        "compatibility_status": status,
        "promotion_gate_passed": status == decision["compatible_status"],
        "exit_code": exit_code,
        "read_attestation": {
            "json_structure_and_identifiers_read": True,
            "safetensors_header_bytes_read": activation["header_bytes_read"],
            "activation_tensor_data_read": False,
            "metric_or_behavior_values_evaluated": False,
            "payload_files_rehashed": False,
            "payload_files_modified": False,
            "shortcut_trained_tuned_or_scored": False,
            "raw_payload_values_emitted": False,
        },
        "structural_inventory": {
            "prompt_set_count": len(prompt_sets),
            "prompt_set_ids": prompt_sets,
            "activation_tensor_count": activation["tensor_count"],
            "activation_layers": activation["layers"],
            "activation_roles": activation["roles"],
            "activation_dtypes": activation["dtypes"],
            "activation_hidden_widths": activation["hidden_widths"],
            "behavior_row_count": behavior["row_count"],
            "behavior_prompt_id_count": behavior["prompt_id_count"],
            "behavior_key_sets": behavior["key_sets"],
            "prompt_text_persisted": summary["prompt_text_persisted"],
            "metric_layers": metrics["layers"],
            "metric_families": metrics["metric_families"],
            "metric_entry_key_sets": metrics["entry_key_sets"],
        },
        "compatibility_checks": checks,
        "required_failure_count": len(required_failures),
        "required_failures": required_failures,
        "prospective_generation_specification": (
            _prospective_generation_specification(source)
        ),
        "scientific_claim_authorized": False,
        "shortcut_search_authorized": False,
        "reducibility_claim_authorized": False,
        "resonance_claim_authorized": False,
        "scaling_claim_authorized": False,
        "next_stage": "prospective_producer_repair_and_dry_run",
    }


def _validate_protocol(
    protocol: Mapping[str, Any],
    *,
    repo_root: Path,
) -> dict[str, Any]:
    _require_exact_keys(protocol, _TOP_LEVEL_KEYS, "adapter protocol")
    if protocol["schema_version"] != PROTOCOL_SCHEMA_VERSION:
        raise ValueError("unsupported neural adapter protocol schema")
    if protocol["contract_status"] != (
        "retrospective_structure_audit_not_preregistered_claim_test"
    ):
        raise ValueError("G3 must remain a retrospective structure audit")
    if protocol["evidence_stage"] != "E1":
        raise ValueError("G3 compatibility audit must remain E1")
    if protocol["claim_classification"] != PROTOCOL_CLAIM_CLASSIFICATION:
        raise ValueError("G3 cannot classify as scientific evidence")
    _text(protocol["protocol_id"], "protocol_id")

    source_ref = _mapping(
        protocol["source_query_contract"],
        "source_query_contract",
    )
    _require_exact_keys(source_ref, {"path", "sha256"}, "source query")
    source_path = _safe_relative_path(
        _text(source_ref["path"], "source query path")
    )
    expected_hash = _sha256(source_ref["sha256"], "source query sha256")
    resolved_source = (repo_root / source_path).resolve()
    _require_within(resolved_source, repo_root, "source query contract")
    if not resolved_source.is_file():
        raise ValueError("source query contract is missing")
    if hashlib.sha256(resolved_source.read_bytes()).hexdigest() != expected_hash:
        raise ValueError("source query contract hash mismatch")
    source = load_neural_producer_contract(resolved_source)["contract"]

    payload = _mapping(protocol["payload_binding"], "payload_binding")
    _require_exact_keys(
        payload,
        {
            "lab_root_relative_path",
            "expected_files",
            "disposition_required",
            "manifest_id_collision_required",
        },
        "payload_binding",
    )
    _safe_relative_path(
        _text(payload["lab_root_relative_path"], "payload relative path")
    )
    if set(_string_list(payload["expected_files"], "expected_files")) != (
        _EXPECTED_FILES
    ):
        raise ValueError("G3 expected payload-file set changed")
    historical = source["historical_payload"]
    if payload["lab_root_relative_path"] != historical["lab_root_relative_path"]:
        raise ValueError("G3 payload path differs from G2")
    if set(payload["expected_files"]) != set(historical["expected_files"]):
        raise ValueError("G3 payload files differ from G2")
    if payload["disposition_required"] != historical["disposition_status"]:
        raise ValueError("G3 payload disposition differs from G2")
    if payload["manifest_id_collision_required"] is not historical[
        "manifest_id_collision"
    ]:
        raise ValueError("G3 manifest-collision status differs from G2")

    read_policy = _mapping(protocol["read_policy"], "read_policy")
    _require_exact_keys(
        read_policy,
        {"allowed_inspections", *_READ_GUARDS},
        "read_policy",
    )
    if not all(read_policy[name] is True for name in _READ_GUARDS):
        raise ValueError("every G3 read-policy safeguard must be true")
    inspections = read_policy["allowed_inspections"]
    if not isinstance(inspections, list) or len(inspections) != 5:
        raise ValueError("G3 requires exactly five bounded inspections")
    observed_modes: dict[str, str] = {}
    for index, value in enumerate(inspections):
        inspection = _mapping(value, f"allowed_inspections[{index}]")
        _require_exact_keys(
            inspection,
            {"path", "mode"},
            f"allowed_inspections[{index}]",
        )
        path = _safe_relative_path(_text(inspection["path"], "inspection path"))
        mode = _text(inspection["mode"], "inspection mode")
        if path in observed_modes:
            raise ValueError("duplicate G3 inspection path")
        observed_modes[path] = mode
    if observed_modes != _INSPECTION_MODES:
        raise ValueError("G3 inspection path or mode changed")

    requirements = _mapping(
        protocol["compatibility_requirements"],
        "compatibility_requirements",
    )
    _require_exact_keys(requirements, set(_REQUIREMENTS), "requirements")
    for name, expected in _REQUIREMENTS.items():
        if set(_string_list(requirements[name], name)) != expected:
            raise ValueError(f"G3 {name} requirements changed")
    _validate_decision_policy(protocol["decision_policy"])
    finding = _mapping(protocol["finding_policy"], "finding_policy")
    _require_exact_keys(finding, _FINDING_GUARDS, "finding_policy")
    if not all(finding[name] is True for name in _FINDING_GUARDS):
        raise ValueError("every G3 finding-policy safeguard must be true")
    _string_list(protocol["claims_not_supported"], "claims_not_supported")
    _string_list(protocol["stop_conditions"], "stop_conditions")
    return source


def _validate_decision_policy(value: Any) -> None:
    policy = _mapping(value, "decision_policy")
    expected = {
        "compatible_status": "compatible_for_prospective_shortcut_protocol",
        "partial_status": "partially_compatible_requires_producer_repair",
        "incompatible_status": "incompatible_unmappable_payload",
        "compatible_requires_every_required_check": True,
        "partial_requires_identity_and_at_least_one_mappable_structure": True,
        "incompatible_on_identity_mismatch_or_unparseable_structure": True,
        "cli_exit_code_compatible": 0,
        "cli_exit_code_partial_or_incompatible": 2,
        "cli_exit_code_invalid_execution": 1,
    }
    _require_exact_keys(policy, set(expected), "decision_policy")
    for name, expected_value in expected.items():
        if policy[name] != expected_value:
            raise ValueError(f"G3 decision policy {name} changed")


def _payload_root(protocol: Mapping[str, Any], lab_root: Path) -> Path:
    root = lab_root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError("lab root does not exist")
    relative = _safe_relative_path(
        protocol["payload_binding"]["lab_root_relative_path"]
    )
    payload_root = (root / relative).resolve()
    _require_within(payload_root, root, "payload root")
    if not payload_root.is_dir():
        raise ValueError("payload root does not exist")
    for value in protocol["payload_binding"]["expected_files"]:
        path = (payload_root / _safe_relative_path(value)).resolve()
        _require_within(path, payload_root, "payload file")
        if not path.is_file():
            raise ValueError(f"missing G3 payload file: {value}")
    return payload_root


def _inspect_safetensors_header(path: Path) -> dict[str, Any]:
    file_size = path.stat().st_size
    with path.open("rb") as handle:
        prefix = handle.read(8)
        if len(prefix) != 8:
            raise ValueError("SafeTensors file is missing its header length")
        header_size = struct.unpack("<Q", prefix)[0]
        if not 0 < header_size <= _MAX_SAFETENSORS_HEADER_BYTES:
            raise ValueError("SafeTensors header length is outside G3 bounds")
        if header_size + 8 > file_size:
            raise ValueError("SafeTensors header exceeds the file size")
        header_bytes = handle.read(header_size)
        if len(header_bytes) != header_size:
            raise ValueError("SafeTensors header is truncated")
    header = _mapping(json.loads(header_bytes), "SafeTensors header")
    prompt_sets: set[str] = set()
    layers: set[int] = set()
    roles: set[str] = set()
    dtypes: set[str] = set()
    hidden_widths: set[int] = set()
    tensor_count = 0
    for name, raw in header.items():
        if name == "__metadata__":
            continue
        tensor = _mapping(raw, f"tensor header {name}")
        match = _TENSOR_NAME.fullmatch(name)
        if match is None:
            raise ValueError(f"unrecognized G3 tensor name: {name}")
        shape = tensor.get("shape")
        if not isinstance(shape, list) or len(shape) != 2:
            raise ValueError("G3 requires two-dimensional final-token tensors")
        rows = _integer(shape[0], "tensor row count")
        width = _integer(shape[1], "tensor hidden width")
        if rows < 1 or width < 1:
            raise ValueError("tensor dimensions must be positive")
        dtype = _text(tensor.get("dtype"), "tensor dtype")
        prompt_sets.add(match.group("prompt_set"))
        layers.add(int(match.group("layer")))
        roles.add(match.group("role"))
        dtypes.add(dtype)
        hidden_widths.add(width)
        tensor_count += 1
    if tensor_count < 1:
        raise ValueError("SafeTensors header contains no tensors")
    metadata = header.get("__metadata__") or {}
    if not isinstance(metadata, Mapping):
        raise ValueError("SafeTensors metadata must be an object")
    return {
        "header_bytes_read": 8 + header_size,
        "tensor_count": tensor_count,
        "prompt_set_ids": sorted(prompt_sets),
        "layers": sorted(layers),
        "roles": sorted(roles),
        "dtypes": sorted(dtypes),
        "hidden_widths": sorted(hidden_widths),
        "metadata_keys": sorted(str(key) for key in metadata),
    }


def _inspect_behavior_structure(path: Path) -> dict[str, Any]:
    row_count = 0
    prompt_ids: set[str] = set()
    prompt_sets: set[str] = set()
    key_sets: set[tuple[str, ...]] = set()
    top_token_key_sets: set[tuple[str, ...]] = set()
    prompt_text_flags: set[bool] = set()
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            row = _mapping(json.loads(line), f"behavior row {line_number}")
            key_sets.add(tuple(sorted(str(key) for key in row)))
            prompt_ids.add(_text(row.get("prompt_id"), "behavior prompt_id"))
            prompt_sets.add(
                _text(row.get("prompt_set_id"), "behavior prompt_set_id")
            )
            flag = row.get("prompt_text_persisted")
            if not isinstance(flag, bool):
                raise ValueError("behavior prompt_text_persisted must be boolean")
            prompt_text_flags.add(flag)
            top_tokens = row.get("top_tokens")
            if not isinstance(top_tokens, list):
                raise ValueError("behavior top_tokens must be an array")
            for item in top_tokens:
                token = _mapping(item, "behavior top-token structure")
                top_token_key_sets.add(tuple(sorted(str(key) for key in token)))
            row_count += 1
    if row_count < 1:
        raise ValueError("behavior payload contains no records")
    return {
        "row_count": row_count,
        "prompt_id_count": len(prompt_ids),
        "prompt_ids_unique": len(prompt_ids) == row_count,
        "prompt_set_ids": sorted(prompt_sets),
        "key_sets": [list(value) for value in sorted(key_sets)],
        "field_names": sorted(
            {field for key_set in key_sets for field in key_set}
        ),
        "top_token_key_sets": [
            list(value) for value in sorted(top_token_key_sets)
        ],
        "prompt_text_persisted_values": sorted(prompt_text_flags),
    }


def _inspect_plan_structure(path: Path) -> dict[str, Any]:
    plan = _mapping(_read_json(path), "execution plan")
    model = _mapping(plan.get("model_ref"), "execution-plan model_ref")
    frame = _mapping(plan.get("frame_policy"), "execution-plan frame_policy")
    return {
        "top_level_keys": sorted(str(key) for key in plan),
        "run_manifest_id": plan.get("run_manifest_id"),
        "split_manifest_id": plan.get("split_manifest_id"),
        "model_ref": {
            "model_key": model.get("model_key"),
            "model_id": model.get("model_id"),
            "model_revision": model.get("model_revision"),
        },
        "layer_indices": frame.get("layer_indices"),
        "token_position": frame.get("token_position"),
        "artifact_policy_keys": sorted(
            str(key)
            for key in _mapping(
                plan.get("artifact_policy"),
                "execution-plan artifact_policy",
            )
        ),
    }


def _inspect_metric_structure(path: Path) -> dict[str, Any]:
    bundle = _mapping(_read_json(path), "metric bundle")
    families = _string_list(bundle.get("metric_families"), "metric families")
    summaries = _mapping(
        bundle.get("distance_summaries_by_prompt_set"),
        "distance summaries",
    )
    layers: set[int] = set()
    entry_key_sets: set[tuple[str, ...]] = set()
    state_shapes: set[tuple[int, ...]] = set()
    source_shapes: set[tuple[int, ...]] = set()
    for prompt_set_id, raw_entries in summaries.items():
        _text(prompt_set_id, "metric prompt_set_id")
        if not isinstance(raw_entries, list) or not raw_entries:
            raise ValueError("metric prompt-set entries must be non-empty")
        for raw in raw_entries:
            entry = _mapping(raw, "metric structural entry")
            entry_key_sets.add(tuple(sorted(str(key) for key in entry)))
            layers.add(_integer(entry.get("layer_index"), "metric layer"))
            state_shapes.add(_shape_tuple(entry.get("state_shape")))
            source_shapes.add(_shape_tuple(entry.get("source_state_shape")))
    return {
        "top_level_keys": sorted(str(key) for key in bundle),
        "metric_families": families,
        "prompt_set_ids": sorted(str(key) for key in summaries),
        "layers": sorted(layers),
        "entry_key_sets": [list(value) for value in sorted(entry_key_sets)],
        "state_shapes": [list(value) for value in sorted(state_shapes)],
        "source_state_shapes": [
            list(value) for value in sorted(source_shapes)
        ],
    }


def _inspect_summary_structure(path: Path) -> dict[str, Any]:
    summary = _mapping(_read_json(path), "payload run summary")
    artifacts = _mapping(summary.get("artifacts"), "summary artifacts")
    return {
        "top_level_keys": sorted(str(key) for key in summary),
        "run_id": summary.get("run_id"),
        "run_manifest_id": summary.get("run_manifest_id"),
        "activation_tensor_count": summary.get("activation_tensor_count"),
        "behavior_row_count": summary.get("behavior_row_count"),
        "prompt_set_count": summary.get("prompt_set_count"),
        "prompt_text_persisted": summary.get("prompt_text_persisted"),
        "artifact_keys": sorted(str(key) for key in artifacts),
    }


def _compatibility_checks(
    source: Mapping[str, Any],
    *,
    activation: Mapping[str, Any],
    behavior: Mapping[str, Any],
    plan: Mapping[str, Any],
    metrics: Mapping[str, Any],
    summary: Mapping[str, Any],
) -> list[dict[str, Any]]:
    system = source["system"]
    frame = source["observer_frame"]
    historical = source["historical_payload"]
    identity_ok = (
        plan["model_ref"]["model_key"] == system["model_key"]
        and plan["model_ref"]["model_id"] == system["model_id"]
        and plan["model_ref"]["model_revision"] == system["model_revision"]
        and summary["run_id"] == historical["run_id"]
        and summary["run_manifest_id"] == historical["run_manifest_id"]
        and plan["run_manifest_id"] == historical["run_manifest_id"]
        and plan["layer_indices"]
        == [frame["source_layer_index"], frame["target_layer_index"]]
    )
    source_layer = frame["source_layer_index"]
    target_layer = frame["target_layer_index"]
    activation_sets = set(activation["prompt_set_ids"])
    behavior_sets = set(behavior["prompt_set_ids"])
    metric_sets = set(metrics["prompt_set_ids"])
    set_parity = activation_sets == behavior_sets == metric_sets
    metric_families_ok = metrics["metric_families"] == list(
        frame["metric_family_order"]
    )
    target_fields = set().union(
        *(set(value) for value in metrics["entry_key_sets"])
    )
    explicit_target_fields = set(frame["metric_family_order"])
    plan_keys = set(plan["top_level_keys"])
    summary_keys = set(summary["top_level_keys"])
    declared_keys = plan_keys | summary_keys
    behavior_fields = set(behavior["field_names"])
    cost_fields = _REQUIREMENTS["cost_instrumentation"]
    provenance_fields = _REQUIREMENTS["prospective_provenance"]

    return [
        _check(
            "producer-identity",
            identity_ok,
            "Pinned model, run-manifest, run, and layer identities agree."
            if identity_ok
            else "Pinned producer identity does not agree with the payload metadata.",
        ),
        _check(
            "manifest-to-payload-shape-parity",
            set_parity,
            "Activation, behavior, and metric artifacts name the same prompt sets."
            if set_parity
            else "Prompt-set identities diverge across payload artifacts.",
        ),
        _check(
            "layer12-final-token-structure",
            source_layer in activation["layers"]
            and "source" in activation["roles"],
            "Layer-12 source final-token tensor structure is present."
            if source_layer in activation["layers"]
            else "Layer-12 source tensor structure is absent.",
        ),
        _check(
            "layer24-structure",
            target_layer in activation["layers"]
            and target_layer in metrics["layers"],
            "Layer-24 tensor and metric structure is present."
            if target_layer in activation["layers"]
            and target_layer in metrics["layers"]
            else "Layer-24 target structure is incomplete.",
        ),
        _check(
            "metric-family-declaration",
            metric_families_ok,
            "The four frozen metric-family names and order are declared."
            if metric_families_ok
            else "The frozen metric-family declaration is absent or drifted.",
        ),
        _check(
            "stable-group-id",
            "group_id" in behavior_fields and "group_id" in target_fields,
            "Observer and target structures share an explicit group_id."
            if "group_id" in behavior_fields and "group_id" in target_fields
            else "Only prompt and prompt-set IDs exist; the frozen prospective group_id is absent.",
        ),
        _check(
            "group-to-tensor-row-mapping",
            "group_to_tensor_row_mapping" in activation["metadata_keys"],
            "SafeTensors metadata supplies an explicit group-to-row map."
            if "group_to_tensor_row_mapping" in activation["metadata_keys"]
            else "Tensor rows have no explicit group or prompt-ID mapping.",
        ),
        _check(
            "attention-mask",
            "attention_mask" in plan_keys or "attention_mask" in summary_keys,
            "Attention-mask structure is declared."
            if "attention_mask" in plan_keys or "attention_mask" in summary_keys
            else "No attention-mask artifact or field is declared.",
        ),
        _check(
            "position-ids",
            "position_ids" in plan_keys or "position_ids" in summary_keys,
            "Position-ID structure is declared."
            if "position_ids" in plan_keys or "position_ids" in summary_keys
            else "No position-ID artifact or field is declared.",
        ),
        _check(
            "fixed-model-config",
            "model_config" in plan_keys or "model_config" in summary_keys,
            "A complete fixed model configuration is declared."
            if "model_config" in plan_keys or "model_config" in summary_keys
            else "The model revision is named, but a complete replay configuration is absent.",
        ),
        _check(
            "explicit-layer24-four-metric-target",
            explicit_target_fields <= target_fields,
            "Explicit per-group four-metric target fields are present."
            if explicit_target_fields <= target_fields
            else "Metric-family names exist only as declarations; no explicit per-group four-metric target vector exists.",
        ),
        _check(
            "independent-target-generation-marker",
            "independent_target_generation_marker" in target_fields,
            "Targets carry an independent-generation marker."
            if "independent_target_generation_marker" in target_fields
            else "Targets do not carry an independent-generation marker.",
        ),
        _check(
            "full-sequence-layer12-replay-state",
            "full_sequence_layer12_residual_state" in declared_keys,
            "A full-sequence layer-12 replay-state artifact is declared."
            if "full_sequence_layer12_residual_state" in declared_keys
            else "Only two-dimensional final-token tensors are present; replay requires full-sequence layer-12 state.",
        ),
        _check(
            "replay-fidelity-instrumentation",
            "replay_fidelity" in plan_keys or "replay_fidelity" in summary_keys,
            "Replay fidelity instrumentation is declared."
            if "replay_fidelity" in plan_keys or "replay_fidelity" in summary_keys
            else "No direct-replay fidelity instrument is declared.",
        ),
        _check(
            "flop-cost-ledger",
            cost_fields <= declared_keys,
            "Every required FLOP and amortization field is declared."
            if cost_fields <= declared_keys
            else "No component-level FLOP estimator or amortization ledger is declared.",
        ),
        _check(
            "prospective-split-assignment",
            "pre_generation_split_assignment" in declared_keys,
            "The frozen G2 group split is assigned before generation."
            if "pre_generation_split_assignment" in declared_keys
            else "The historical split is not the frozen pre-generation G2 group assignment.",
        ),
        _check(
            "confirmatory-provenance",
            provenance_fields <= declared_keys,
            "All prospective provenance fields are declared."
            if provenance_fields <= declared_keys
            else "Origin commit, runtimes, lock hash, hardware identity, worktree state, and a collision-free run-manifest identity are incomplete.",
        ),
        _check(
            "forbidden-field-leakage-firewall",
            "observer_input_contract" in declared_keys
            and "target_layer_access_forbidden" in declared_keys,
            "A record-level observer-input contract declares target-layer exclusion."
            if "observer_input_contract" in declared_keys
            and "target_layer_access_forbidden" in declared_keys
            else "The payload has no record-level observer-input contract proving target-layer and future-statistic exclusion.",
        ),
    ]


def _check(check_id: str, passed: bool, evidence: str) -> dict[str, Any]:
    return {
        "check_id": check_id,
        "required": True,
        "status": "pass" if passed else "fail",
        "evidence": evidence,
    }


def _check_status(checks: Sequence[Mapping[str, Any]], check_id: str) -> str:
    for check in checks:
        if check["check_id"] == check_id:
            return str(check["status"])
    raise ValueError(f"missing compatibility check: {check_id}")


def _prospective_generation_specification(
    source: Mapping[str, Any],
) -> dict[str, Any]:
    return {
        "system_id": source["system"]["system_id"],
        "frame_id": source["observer_frame"]["frame_id"],
        "query_id": source["reducibility_query"]["query_id"],
        "split_assignment": (
            "Apply the frozen salted group-ID hash before model execution."
        ),
        "observer_record_required_fields": list(
            source["observer_frame"]["accessible_fields"]
        ),
        "target_record_required_fields": [
            "group_id",
            "layer24_ordered_four_metric_vector",
            "metric_family_order",
            "independent_target_generation_marker",
        ],
        "baseline_private_replay_fields": [
            "full_sequence_layer12_residual_state",
            "attention_mask",
            "position_ids",
            "pinned_model_config_and_weights",
            "replay_fidelity_result",
        ],
        "cost_ledger_required_fields": [
            "estimator_version",
            "path",
            "component",
            "flop_estimate",
            "query_count",
            "amortization_role",
        ],
        "provenance_required_fields": list(
            sorted(_REQUIREMENTS["prospective_provenance"])
        ),
        "dry_run_only": True,
        "primary_and_replication_data_generation_authorized": False,
        "shortcut_training_authorized": False,
        "scientific_gating_authorized": False,
    }


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _shape_tuple(value: Any) -> tuple[int, ...]:
    if not isinstance(value, list) or not value:
        raise ValueError("metric state shape must be a non-empty array")
    result = tuple(_integer(item, "shape dimension") for item in value)
    if any(item < 1 for item in result):
        raise ValueError("metric state-shape dimensions must be positive")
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


def _sha256(value: Any, label: str) -> str:
    result = _text(value, label)
    if not re.fullmatch(r"[0-9a-f]{64}", result):
        raise ValueError(f"{label} must be a lowercase SHA-256")
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run the non-claim-bearing G3 Neural Geometry adapter audit.",
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--lab-root", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = run_neural_adapter_feasibility(
            args.protocol,
            lab_root=args.lab_root,
        )
    except (OSError, ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
        print(
            json.dumps(
                {
                    "record_type": (
                        "neural-retrospective-adapter-compatibility.v0.1"
                    ),
                    "valid_execution": False,
                    "error": str(error),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return int(result["exit_code"])


if __name__ == "__main__":
    raise SystemExit(main())
