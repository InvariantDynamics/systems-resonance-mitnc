from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import struct
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Mapping, Sequence


PROTOCOL_SCHEMA_VERSION = "neural-prospective-dry-run-protocol.v0.1"
PACKAGE_SCHEMA_VERSION = "sno.system_resonance_g3r_package.v0.1"
MANIFEST_SCHEMA_VERSION = "sno.system_resonance_g3r_package_manifest.v0.1"
VALIDATION_SCHEMA_VERSION = "system-resonance-neural-producer-dry-run-validation.v0.1"

PACKAGE_PATHS = {
    "assignment_lock": "assignment_lock.json",
    "observer_records": "observer/observer_records.jsonl",
    "observer_tensors": "observer/observer_tensors.safetensors",
    "target_records": "target/target_records.jsonl",
    "replay_records": "baseline_private/replay_records.jsonl",
    "replay_tensors": "baseline_private/replay_tensors.safetensors",
    "cost_ledger": "cost/cost_ledger.json",
    "provenance": "provenance.json",
    "telemetry": "operations/telemetry.json",
}

TOP_LEVEL_PROTOCOL_KEYS = {
    "schema_version",
    "protocol_id",
    "contract_status",
    "evidence_stage",
    "claim_classification",
    "source_query_contract",
    "producer_binding",
    "dry_run_boundary",
    "split_assignment_contract",
    "observer_record_contract",
    "target_record_contract",
    "baseline_replay_contract",
    "cost_contract",
    "provenance_contract",
    "operations_contract",
    "gate_policy",
    "claims_not_supported",
    "stop_conditions",
}


def load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object at {path}")
    return payload


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        payload = json.loads(line)
        if not isinstance(payload, dict):
            raise ValueError(f"expected JSON object at {path}:{line_number}")
        rows.append(payload)
    return rows


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json_atomic_new(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"refuse to overwrite existing JSON output: {path}")
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{path.name}.partial-",
        dir=path.parent,
    )
    temporary_path = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temporary_path, path)
        except FileExistsError as error:
            raise FileExistsError(
                f"refuse to overwrite existing JSON output: {path}"
            ) from error
    finally:
        temporary_path.unlink(missing_ok=True)


def require_exact_keys(value: Mapping[str, Any], expected: set[str], label: str) -> None:
    missing = expected - set(value)
    extra = set(value) - expected
    if missing or extra:
        raise ValueError(f"{label} keys mismatch: missing={sorted(missing)}, extra={sorted(extra)}")


def require_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{label} must be a trimmed non-empty string")
    return value


def require_sha256(value: Any, label: str) -> str:
    text = require_text(value, label)
    if len(text) != 64 or any(character not in "0123456789abcdef" for character in text):
        raise ValueError(f"{label} must be a lowercase SHA-256 digest")
    return text


def safe_relative_path(value: Any, label: str) -> str:
    text = require_text(value, label)
    path = Path(text)
    if path.is_absolute() or not path.parts or ".." in path.parts:
        raise ValueError(f"{label} must be a safe repository-relative path")
    return path.as_posix()


def git(repo_root: Path, *args: str) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def prospective_split_assignment(group_id: str, split_contract: Mapping[str, Any]) -> dict[str, Any]:
    salt = require_text(split_contract.get("split_salt"), "split salt")
    digest = hashlib.sha256(f"{salt}:{group_id}".encode("utf-8")).hexdigest()
    bucket = int(digest, 16) % 100
    ranges = split_contract.get("prospective_ranges")
    if not isinstance(ranges, list):
        raise ValueError("prospective_ranges must be an array")
    for item in ranges:
        if not isinstance(item, Mapping):
            continue
        lower = item.get("lower_inclusive")
        upper = item.get("upper_exclusive")
        if isinstance(lower, int) and isinstance(upper, int) and lower <= bucket < upper:
            return {
                "group_id": group_id,
                "sha256": digest,
                "bucket": bucket,
                "computed_prospective_split_role": item["role"],
                "disposition": "permanently_excluded_g3r_schema_probe",
            }
    raise ValueError(f"no split range covers bucket {bucket}")


def validate_protocol(protocol: Mapping[str, Any], *, protocol_path: Path, repo_root: Path) -> dict[str, Any]:
    require_exact_keys(protocol, TOP_LEVEL_PROTOCOL_KEYS, "G3R protocol")
    if protocol["schema_version"] != PROTOCOL_SCHEMA_VERSION:
        raise ValueError("unsupported G3R protocol schema")
    if protocol["contract_status"] != "frozen_before_dry_run_generation":
        raise ValueError("G3R protocol must be frozen before generation")
    if protocol["evidence_stage"] != "E1":
        raise ValueError("G3R evidence stage must remain E1")
    if protocol["claim_classification"] != "producer_conformance_only_not_reducibility_evidence":
        raise ValueError("G3R claim classification is invalid")

    source = protocol["source_query_contract"]
    if not isinstance(source, Mapping):
        raise ValueError("source_query_contract must be an object")
    require_exact_keys(source, {"path", "sha256", "contract_id"}, "source_query_contract")
    source_path = (repo_root / safe_relative_path(source["path"], "source query path")).resolve()
    try:
        source_path.relative_to(repo_root.resolve())
    except ValueError as error:
        raise ValueError("source query path escapes Systems Resonance repository") from error
    if sha256_file(source_path) != require_sha256(source["sha256"], "source query hash"):
        raise ValueError("source query contract hash drift")
    if load_json(source_path).get("contract_id") != source["contract_id"]:
        raise ValueError("source query contract ID mismatch")

    producer = protocol["producer_binding"]
    if not isinstance(producer, Mapping):
        raise ValueError("producer_binding must be an object")
    if (
        producer.get("model_key"),
        producer.get("source_layer_index"),
        producer.get("target_layer_index"),
        producer.get("token_position"),
    ) != ("pythia410m", 12, 24, "final_token"):
        raise ValueError("G3R producer identity or observer frame drifted")

    boundary = protocol["dry_run_boundary"]
    if not isinstance(boundary, Mapping):
        raise ValueError("dry_run_boundary must be an object")
    groups = boundary.get("groups")
    if not isinstance(groups, list) or len(groups) < 2:
        raise ValueError("G3R requires positive and control schema probes")
    group_ids = [require_text(item.get("group_id"), "dry-run group ID") for item in groups if isinstance(item, Mapping)]
    if len(group_ids) != len(groups) or len(group_ids) != len(set(group_ids)):
        raise ValueError("G3R dry-run group IDs must be unique")
    if any(
        boundary.get(field) is not True
        for field in (
            "permanently_excluded_from_shortcut_training",
            "permanently_excluded_from_shortcut_calibration",
            "permanently_excluded_from_primary_evaluation",
            "permanently_excluded_from_replication",
        )
    ):
        raise ValueError("G3R dry-run groups must be permanently excluded from every prospective role")
    if any(
        boundary.get(field) is not False
        for field in (
            "primary_or_replication_generation_authorized",
            "shortcut_training_authorized",
            "scientific_gating_authorized",
        )
    ):
        raise ValueError("G3R cannot authorize data generation, shortcut training, or scientific gating")

    metric_order = protocol["target_record_contract"].get("metric_family_order")
    if metric_order != [
        "projection_shadow",
        "structural_observability",
        "local_geometry_distortion",
        "observer_metric_error",
    ]:
        raise ValueError("G3R target metric order drifted from G2")
    if protocol["target_record_contract"].get("formal_v1_or_domain_validity_claim_authorized") is not False:
        raise ValueError("G3R cannot authorize metric-validity claims")

    replay = protocol["baseline_replay_contract"]
    for field in (
        "state_max_absolute_error_tolerance",
        "ordered_metric_vector_max_absolute_error_tolerance",
    ):
        value = replay.get(field)
        if isinstance(value, bool) or not isinstance(value, int | float) or not 0 < float(value) <= 0.0001:
            raise ValueError(f"invalid or weakened replay tolerance: {field}")
    required_checks = protocol["gate_policy"].get("required_checks")
    if not isinstance(required_checks, list) or len(required_checks) != len(set(required_checks)):
        raise ValueError("G3R required checks must be a unique array")
    return {
        "protocol_id": protocol["protocol_id"],
        "protocol_sha256": sha256_file(protocol_path),
        "group_ids": group_ids,
        "required_checks": list(required_checks),
        "metric_family_order": metric_order,
    }


def safetensors_header(path: Path) -> dict[str, dict[str, Any]]:
    file_size = path.stat().st_size
    with path.open("rb") as handle:
        prefix = handle.read(8)
        if len(prefix) != 8:
            raise ValueError(f"SafeTensors file is missing its header length: {path}")
        header_length = struct.unpack("<Q", prefix)[0]
        if header_length < 2 or 8 + header_length > file_size:
            raise ValueError(f"SafeTensors header length is invalid: {path}")
        header_bytes = handle.read(header_length)
    payload = json.loads(header_bytes.decode("utf-8").rstrip(" "))
    if not isinstance(payload, dict):
        raise ValueError(f"SafeTensors header must be an object: {path}")
    result: dict[str, dict[str, Any]] = {}
    data_size = file_size - 8 - header_length
    for key, value in payload.items():
        if key == "__metadata__":
            continue
        if not isinstance(value, Mapping):
            raise ValueError(f"SafeTensors entry must be an object: {key}")
        shape = value.get("shape")
        offsets = value.get("data_offsets")
        dtype = value.get("dtype")
        if (
            not isinstance(shape, list)
            or not shape
            or any(not isinstance(item, int) or item < 1 for item in shape)
            or not isinstance(offsets, list)
            or len(offsets) != 2
            or any(not isinstance(item, int) for item in offsets)
            or not 0 <= offsets[0] <= offsets[1] <= data_size
            or not isinstance(dtype, str)
        ):
            raise ValueError(f"SafeTensors entry is malformed: {key}")
        result[key] = {"shape": shape, "dtype": dtype, "data_offsets": offsets}
    if not result:
        raise ValueError(f"SafeTensors file contains no tensors: {path}")
    return result


def walk_keys(value: Any, prefix: str = "") -> list[str]:
    keys: list[str] = []
    if isinstance(value, Mapping):
        for key, item in value.items():
            path = f"{prefix}.{key}" if prefix else str(key)
            keys.append(path)
            keys.extend(walk_keys(item, path))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            keys.extend(walk_keys(item, f"{prefix}[{index}]"))
    return keys


def check(check_id: str, passed: bool, evidence: Any) -> dict[str, Any]:
    return {"check_id": check_id, "status": "pass" if passed else "fail", "evidence": evidence}


def _tensor_ref_valid(ref: Any, metadata: Mapping[str, Any], expected_path: str) -> bool:
    if not isinstance(ref, Mapping) or ref.get("artifact_relative_path") != expected_path:
        return False
    entry = metadata.get(ref.get("tensor_key"))
    if not isinstance(entry, Mapping):
        return False
    expected_dtype = {
        "F32": "float32",
        "I64": "int64",
    }.get(entry.get("dtype"), str(entry.get("dtype", "")).lower())
    return entry.get("shape") == ref.get("shape") and expected_dtype == ref.get("dtype")


def package_symlinks(package_dir: Path) -> list[str]:
    symlinks: list[str] = []
    for root, directory_names, file_names in os.walk(package_dir, followlinks=False):
        root_path = Path(root)
        for name in (*directory_names, *file_names):
            candidate = root_path / name
            if candidate.is_symlink():
                symlinks.append(candidate.relative_to(package_dir).as_posix())
    return sorted(symlinks)


def validate_g3r_package(
    *,
    protocol: Mapping[str, Any],
    protocol_path: Path,
    package_dir: Path,
    producer_validation_path: Path,
    repo_root: Path,
    producer_repo_root: Path,
) -> dict[str, Any]:
    protocol_validation = validate_protocol(protocol, protocol_path=protocol_path, repo_root=repo_root)
    package_dir = package_dir.resolve()
    symlinks = package_symlinks(package_dir)
    if symlinks:
        raise ValueError(
            "G3R package contains symlinks and was rejected before content read: "
            + ", ".join(symlinks)
        )
    producer_repo_root = producer_repo_root.resolve()
    manifest_path = package_dir / "package_manifest.json"
    if not manifest_path.is_file():
        raise ValueError("G3R package is missing package_manifest.json")
    manifest = load_json(manifest_path)
    checks: list[dict[str, Any]] = []

    checks.append(
        check(
            "protocol-binding",
            manifest.get("protocol_id") == protocol["protocol_id"]
            and manifest.get("protocol_sha256") == protocol_validation["protocol_sha256"],
            {
                "expected_protocol_id": protocol["protocol_id"],
                "observed_protocol_id": manifest.get("protocol_id"),
                "expected_protocol_sha256": protocol_validation["protocol_sha256"],
                "observed_protocol_sha256": manifest.get("protocol_sha256"),
            },
        )
    )

    expected_files = set(PACKAGE_PATHS.values()) | {"package_manifest.json"}
    observed_files = {
        path.relative_to(package_dir).as_posix()
        for path in package_dir.rglob("*")
        if path.is_file()
    }
    artifacts = manifest.get("artifacts") if isinstance(manifest.get("artifacts"), Mapping) else {}
    hashes_valid = set(artifacts) == set(PACKAGE_PATHS)
    if hashes_valid:
        for role, relative_path in PACKAGE_PATHS.items():
            item = artifacts.get(role)
            path = package_dir / relative_path
            if (
                not isinstance(item, Mapping)
                or item.get("path") != relative_path
                or not path.is_file()
                or item.get("sha256") != sha256_file(path)
                or item.get("size_bytes") != path.stat().st_size
            ):
                hashes_valid = False
                break
    manifest_last = all(manifest_path.stat().st_mtime_ns >= (package_dir / path).stat().st_mtime_ns for path in PACKAGE_PATHS.values())
    checks.append(
        check(
            "exact-complete-package",
            manifest.get("schema_version") == MANIFEST_SCHEMA_VERSION
            and manifest.get("package_schema_version") == PACKAGE_SCHEMA_VERSION
            and manifest.get("complete") is True
            and manifest.get("atomic_publish") is True
            and manifest.get("manifest_written_last") is True
            and observed_files == expected_files
            and not symlinks
            and hashes_valid
            and manifest_last,
            {
                "expected_files": sorted(expected_files),
                "observed_files": sorted(observed_files),
                "symlinks": symlinks,
                "artifact_hashes_valid": hashes_valid,
                "manifest_written_last": manifest_last,
            },
        )
    )

    assignment = load_json(package_dir / PACKAGE_PATHS["assignment_lock"])
    assignments = assignment.get("assignments") if isinstance(assignment.get("assignments"), list) else []
    assignment_by_group = {
        item.get("group_id"): item
        for item in assignments
        if isinstance(item, Mapping) and isinstance(item.get("group_id"), str)
    }
    expected_group_ids = protocol_validation["group_ids"]
    assignments_valid = list(assignment_by_group) == expected_group_ids and all(
        assignment_by_group[group_id] == prospective_split_assignment(group_id, protocol["split_assignment_contract"])
        for group_id in expected_group_ids
    )
    checks.append(
        check(
            "pre-generation-split-lock",
            assignment.get("schema_version") == "sno.system_resonance_split_assignment_lock.v0.1"
            and assignment.get("locked_before_model_load") is True
            and assignments_valid
            and isinstance(manifest.get("model_load_started_at"), str)
            and manifest["model_load_started_at"] > assignment.get("created_at", ""),
            {
                "assignment_group_ids": list(assignment_by_group),
                "assignments_recomputed": assignments_valid,
                "assignment_created_at": assignment.get("created_at"),
                "model_load_started_at": manifest.get("model_load_started_at"),
            },
        )
    )
    checks.append(
        check(
            "dry-run-permanent-exclusion",
            assignment.get("permanently_excluded_from_all_prospective_roles") is True
            and all(item.get("disposition") == "permanently_excluded_g3r_schema_probe" for item in assignment_by_group.values())
            and manifest.get("primary_or_replication_data_present") is False
            and manifest.get("shortcut_training_present") is False
            and manifest.get("scientific_gating_present") is False,
            {
                "assignment_dispositions": {key: item.get("disposition") for key, item in assignment_by_group.items()},
                "primary_or_replication_data_present": manifest.get("primary_or_replication_data_present"),
            },
        )
    )

    observers = load_jsonl(package_dir / PACKAGE_PATHS["observer_records"])
    targets = load_jsonl(package_dir / PACKAGE_PATHS["target_records"])
    replays = load_jsonl(package_dir / PACKAGE_PATHS["replay_records"])
    observer_by_group = {row.get("group_id"): row for row in observers}
    target_by_group = {row.get("group_id"): row for row in targets}
    replay_by_group = {row.get("group_id"): row for row in replays}
    linkage_valid = (
        len(observer_by_group) == len(observers)
        and len(target_by_group) == len(targets)
        and len(replay_by_group) == len(replays)
        and list(observer_by_group) == expected_group_ids
        and list(target_by_group) == expected_group_ids
        and list(replay_by_group) == expected_group_ids
    )
    checks.append(
        check(
            "stable-group-linkage",
            linkage_valid,
            {
                "observer_group_ids": list(observer_by_group),
                "target_group_ids": list(target_by_group),
                "replay_group_ids": list(replay_by_group),
            },
        )
    )

    observer_header = safetensors_header(package_dir / PACKAGE_PATHS["observer_tensors"])
    prohibited_patterns = [text.lower() for text in protocol["observer_record_contract"]["prohibited_field_patterns"]]
    prohibited_record_keys = [
        key
        for row in observers
        for key in walk_keys(row)
        if any(pattern in key.lower() for pattern in prohibited_patterns)
    ]
    observer_valid = True
    for group_id, row in observer_by_group.items():
        if row.get("schema_version") != protocol["observer_record_contract"]["record_schema_version"]:
            observer_valid = False
        if row.get("prompt_text_persisted") is not False:
            observer_valid = False
        if row.get("computed_prospective_split_role") != assignment_by_group.get(group_id, {}).get("computed_prospective_split_role"):
            observer_valid = False
        if any(
            not _tensor_ref_valid(row.get(field), observer_header, PACKAGE_PATHS["observer_tensors"])
            for field in ("layer12_cluster_hidden_states", "attention_mask", "position_ids")
        ):
            observer_valid = False
        mapping = row.get("group_to_tensor_row_mapping")
        prompt_ids = row.get("member_prompt_ids")
        if (
            not isinstance(mapping, list)
            or not isinstance(prompt_ids, list)
            or [item.get("prompt_id") for item in mapping if isinstance(item, Mapping)] != prompt_ids
            or [item.get("row_index") for item in mapping if isinstance(item, Mapping)] != list(range(len(prompt_ids)))
        ):
            observer_valid = False
    checks.append(
        check(
            "observer-record-conformance",
            observer_valid and not prohibited_record_keys,
            {"tensor_keys": sorted(observer_header), "prohibited_record_keys": prohibited_record_keys},
        )
    )

    metric_order = protocol_validation["metric_family_order"]
    target_valid = True
    for row in targets:
        vector = row.get("layer24_ordered_four_metric_vector")
        if (
            row.get("schema_version") != protocol["target_record_contract"]["record_schema_version"]
            or row.get("metric_family_order") != metric_order
            or not isinstance(vector, list)
            or len(vector) != 4
            or any(isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(float(value)) for value in vector)
            or row.get("shortcut_access_authorized") is not False
        ):
            target_valid = False
    checks.append(
        check(
            "target-vector-conformance",
            target_valid,
            {"target_count": len(targets), "metric_family_order": metric_order},
        )
    )
    marker = protocol["target_record_contract"]["independent_generation_marker"]
    checks.append(
        check(
            "independent-target-generation",
            all(row.get("independent_target_generation_marker") == marker and row.get("generated_before_direct_replay") is True for row in targets),
            {"required_marker": marker},
        )
    )

    replay_header = safetensors_header(package_dir / PACKAGE_PATHS["replay_tensors"])
    replay_private_valid = all(
        row.get("schema_version") == protocol["baseline_replay_contract"]["record_schema_version"]
        and row.get("artifact_relative_path") == PACKAGE_PATHS["replay_tensors"]
        and row.get("shortcut_access_authorized") is False
        for row in replays
    )
    checks.append(
        check(
            "baseline-private-boundary",
            replay_private_valid
            and all("layer24" not in key.lower() and "full_sequence" not in key.lower() for key in observer_header)
            and any("layer24_target" in key for key in replay_header),
            {"observer_tensor_keys": sorted(observer_header), "baseline_private_tensor_keys": sorted(replay_header)},
        )
    )

    producer_validation = load_json(producer_validation_path)
    package_validation = producer_validation.get("package_validation")
    replay_verification = producer_validation.get("replay_verification")
    replay_report_groups = []
    if isinstance(replay_verification, Mapping) and isinstance(replay_verification.get("group_results"), list):
        replay_report_groups = [item.get("group_id") for item in replay_verification["group_results"] if isinstance(item, Mapping)]
    recorded_replay_passed = all(
        isinstance(row.get("state_max_absolute_error"), int | float)
        and not isinstance(row.get("state_max_absolute_error"), bool)
        and float(row["state_max_absolute_error"]) <= float(protocol["baseline_replay_contract"]["state_max_absolute_error_tolerance"])
        and isinstance(row.get("ordered_metric_vector_max_absolute_error"), int | float)
        and not isinstance(row.get("ordered_metric_vector_max_absolute_error"), bool)
        and float(row["ordered_metric_vector_max_absolute_error"])
        <= float(protocol["baseline_replay_contract"]["ordered_metric_vector_max_absolute_error_tolerance"])
        and row.get("fidelity_passed") is True
        for row in replays
    )
    replay_validation_passed = (
        isinstance(package_validation, Mapping)
        and package_validation.get("valid") is True
        and Path(str(package_validation.get("package_dir"))).resolve() == package_dir
        and isinstance(replay_verification, Mapping)
        and replay_verification.get("valid") is True
        and replay_verification.get("model_id") == protocol["producer_binding"]["model_id"]
        and replay_verification.get("model_revision") == protocol["producer_binding"]["model_revision"]
        and replay_report_groups == expected_group_ids
    )
    checks.append(
        check(
            "direct-replay-fidelity",
            recorded_replay_passed and replay_validation_passed,
            {
                "recorded_replay_passed": recorded_replay_passed,
                "independent_producer_replay_validation_passed": replay_validation_passed,
                "producer_validation_sha256": sha256_file(producer_validation_path),
                "replay_group_ids": replay_report_groups,
            },
        )
    )

    ledger = load_json(package_dir / PACKAGE_PATHS["cost_ledger"])
    entries = ledger.get("entries") if isinstance(ledger.get("entries"), list) else []
    expected_components = set(protocol["cost_contract"]["required_components"])
    components_by_group = {
        group_id: {item.get("component") for item in entries if isinstance(item, Mapping) and item.get("group_id") == group_id}
        for group_id in expected_group_ids
    }
    cost_valid = (
        ledger.get("schema_version") == protocol["cost_contract"]["ledger_schema_version"]
        and ledger.get("estimator_version") == protocol["cost_contract"]["estimator_version"]
        and ledger.get("dry_run_cost_values_claim_bearing") is False
        and all(components == expected_components for components in components_by_group.values())
        and len(entries) == len(expected_group_ids) * len(expected_components)
    )
    for entry in entries:
        if not isinstance(entry, Mapping):
            cost_valid = False
            continue
        estimate = entry.get("flop_estimate")
        if isinstance(estimate, bool) or not isinstance(estimate, int) or estimate < 0 or entry.get("query_count") != 1:
            cost_valid = False
        if entry.get("executed") is False and (estimate != 0 or not entry.get("reason")):
            cost_valid = False
    checks.append(
        check(
            "cost-ledger-completeness",
            cost_valid,
            {"components_by_group": {key: sorted(value) for key, value in components_by_group.items()}, "entry_count": len(entries)},
        )
    )

    provenance = load_json(package_dir / PACKAGE_PATHS["provenance"])
    source_hashes = provenance.get("producer_source_file_hashes") if isinstance(provenance.get("producer_source_file_hashes"), Mapping) else {}
    source_hashes_valid = bool(source_hashes)
    for relative_path, digest in source_hashes.items():
        path = producer_repo_root / safe_relative_path(relative_path, "producer source path")
        if not path.is_file() or digest != sha256_file(path):
            source_hashes_valid = False
    current_status = git(producer_repo_root, "status", "--porcelain=v1", "--untracked-files=all")
    current_status_sha256 = hashlib.sha256(current_status.encode("utf-8")).hexdigest()
    worktree = provenance.get("worktree_state") if isinstance(provenance.get("worktree_state"), Mapping) else {}
    required_provenance = set(protocol["provenance_contract"]["required_fields"])
    provenance_valid = (
        provenance.get("schema_version") == "sno.system_resonance_provenance.v0.1"
        and required_provenance <= set(provenance)
        and provenance.get("origin_commit") == git(producer_repo_root, "rev-parse", "HEAD")
        and provenance.get("protocol_sha256") == protocol_validation["protocol_sha256"]
        and provenance.get("pre_generation_split_assignment_sha256") == sha256_file(package_dir / PACKAGE_PATHS["assignment_lock"])
        and provenance.get("unique_run_manifest_id") == manifest.get("unique_run_manifest_id")
        and provenance.get("lockfile_hash") == sha256_file(producer_repo_root / "uv.lock")
        and source_hashes_valid
        and worktree.get("status_sha256") == current_status_sha256
    )
    checks.append(
        check(
            "provenance-completeness",
            provenance_valid,
            {
                "origin_commit": provenance.get("origin_commit"),
                "worktree_state": worktree,
                "source_hash_count": len(source_hashes),
                "source_hashes_valid": source_hashes_valid,
                "current_status_matches": worktree.get("status_sha256") == current_status_sha256,
            },
        )
    )

    telemetry = load_json(package_dir / PACKAGE_PATHS["telemetry"])
    phases = telemetry.get("phase_seconds") if isinstance(telemetry.get("phase_seconds"), Mapping) else {}
    resources = telemetry.get("resources") if isinstance(telemetry.get("resources"), Mapping) else {}
    required_phases = set(protocol["operations_contract"]["required_phase_timings"])
    required_resources = set(protocol["operations_contract"]["resource_fields"])
    telemetry_valid = (
        telemetry.get("schema_version") == protocol["operations_contract"]["telemetry_schema_version"]
        and required_phases <= set(phases)
        and all(isinstance(value, int | float) and not isinstance(value, bool) and float(value) >= 0 for value in phases.values())
        and required_resources <= set(resources)
        and telemetry.get("raw_prompts_persisted") is False
        and telemetry.get("raw_model_outputs_in_telemetry") is False
    )
    checks.append(
        check(
            "operation-telemetry-completeness",
            telemetry_valid,
            {"phase_names": sorted(phases), "resource_fields": sorted(resources)},
        )
    )

    observer_tensor_leaks = [
        key for key in observer_header if any(pattern in key.lower() for pattern in prohibited_patterns)
    ]
    checks.append(
        check(
            "target-and-future-statistic-leakage-rejection",
            not prohibited_record_keys and not observer_tensor_leaks,
            {"record_key_leaks": prohibited_record_keys, "tensor_key_leaks": observer_tensor_leaks},
        )
    )

    check_by_id = {item["check_id"]: item for item in checks}
    required_checks = protocol_validation["required_checks"]
    missing_checks = sorted(set(required_checks) - set(check_by_id))
    required_failures = [
        check_id
        for check_id in required_checks
        if check_id not in check_by_id or check_by_id[check_id]["status"] != "pass"
    ]
    warnings: list[str] = []
    if worktree.get("dirty") is True and source_hashes_valid:
        warnings.append("dirty_worktree_with_complete_source_hashes")
    warnings.extend(
        [
            "non_claim_bearing_dry_run_cost_estimates",
            "canonical_v0_metric_adapter_not_formal_v1_or_domain_validity",
        ]
    )
    valid = not missing_checks and not required_failures
    return {
        "schema_version": VALIDATION_SCHEMA_VERSION,
        "protocol_id": protocol["protocol_id"],
        "package_dir": str(package_dir),
        "valid": valid,
        "status": protocol["gate_policy"]["pass_status"] if valid else protocol["gate_policy"]["fail_status"],
        "evidence_stage": "E1",
        "claim_classification": protocol["claim_classification"],
        "required_check_count": len(required_checks),
        "required_failure_count": len(required_failures),
        "required_failures": required_failures,
        "missing_checks": missing_checks,
        "checks": checks,
        "warnings": warnings,
        "group_count": len(expected_group_ids),
        "retained_findings": {
            "observer_records": len(observers),
            "target_records": len(targets),
            "replay_records": len(replays),
            "cost_ledger_entries": len(entries),
            "producer_validation_sha256": sha256_file(producer_validation_path),
        },
        "claims_not_supported": list(protocol["claims_not_supported"]),
        "next_stage": "G4_protocol_planning_only" if valid else "G3R_repair",
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate the G3R Neural Geometry prospective producer dry-run package.")
    parser.add_argument("--protocol", required=True, type=Path)
    parser.add_argument("--package-dir", required=True, type=Path)
    parser.add_argument("--producer-validation", required=True, type=Path)
    parser.add_argument("--producer-repo-root", required=True, type=Path)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path)
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    repo_root = Path(args.repo_root).resolve()
    protocol_path = Path(args.protocol).resolve()
    protocol = load_json(protocol_path)
    result = validate_g3r_package(
        protocol=protocol,
        protocol_path=protocol_path,
        package_dir=Path(args.package_dir),
        producer_validation_path=Path(args.producer_validation).resolve(),
        repo_root=repo_root,
        producer_repo_root=Path(args.producer_repo_root),
    )
    if args.output is not None:
        output_path = Path(args.output).resolve()
        try:
            output_path.relative_to(repo_root)
        except ValueError:
            pass
        else:
            raise ValueError("refuse to write G3R validation output inside the repository")
        write_json_atomic_new(output_path, result)
    print(json.dumps(result, indent=2, sort_keys=True))
    if not result["valid"]:
        raise SystemExit(protocol["gate_policy"]["cli_exit_code_gate_failure"])


if __name__ == "__main__":
    main()
