"""Fail-closed G5 v0.4 independent consumer execution binding, preflight, and package validator.

This module is the Systems Resonance consumer-side counterpart to the Neural Geometry
producer entrypoint (`ng-run-system-resonance-g5-localization`). It validates the
consumer-authored execution binding
`protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.4.json`,
revalidates the bound v0.4 design preregistration in memory on every call, verifies the
digest-pinned producer entrypoint files when a producer checkout is supplied, builds and
validates consumer preflight receipts that keep every authorization flag false, and
replay-validates the structure of a future completed G5 scientific package against the
v0.4 roster (26 opened groups, 9 cells, 234 observations).

The binding is permanently blocked: producer reconciliation items
(record roster, design identity, retired readiness predecessor, authorization arming)
must be closed by separate reviewed producer changes, and arming requires explicit
owner one-shot authorization. This module never authorizes execution, loads a model,
or reads model-cache bytes.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from typing import Any, Mapping, Sequence

from system_resonance.neural_g5_v04 import (
    EXPECTED_CELL_IDS,
    G5_V04_PROTOCOL_ID,
    _canonical_json_sha256,
    _sha256_bytes,
    validate_g5_v04_preregistration,
)


EXECUTION_V04_SCHEMA_VERSION = "neural-reducibility-localization-execution.v0.4"
EXECUTION_V04_PROTOCOL_ID = "pythia410m-g5-fixed-map-localization-execution.v0.4"
EXECUTION_V04_STATUS = (
    "consumer_bound_blocked_pending_producer_reconciliation_and_owner_one_shot_authorization"
)
ARMED_EXECUTION_STATUS = "one_shot_localization_execution_authorized"
DEFAULT_PROTOCOL_PATH = Path(
    "protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.4.json"
)
RETIRED_PREDECESSOR_IDS = frozenset(
    {
        "pythia410m-g5-fixed-map-localization-preregistration.v0.2",
        "pythia410m-g5-fixed-map-localization-execution-preflight.v0.3",
    }
)
RETIRED_STATUS = "permanently_retired_bound_to_invalidated_g4_v0_3"

EXPECTED_OPENED_GROUP_COUNT = 26
EXPECTED_CELL_COUNT = 9
EXPECTED_OBSERVATION_COUNT = 234
SEALED_REPLICATION_GROUP_COUNT = 4

REQUIRED_RECONCILIATION_IDS = frozenset(
    {
        "record-roster-v04",
        "design-protocol-identity",
        "retired-readiness-predecessor",
        "authorization-arming",
    }
)

PACKAGE_ARTIFACT_PATHS = [
    "execution/measurement_lock.json",
    "records/cell_group_records.jsonl",
    "results/cell_results.json",
    "cost/cell_cost_ledger.json",
    "conformance/checks.json",
    "provenance/provenance.json",
    "operations/telemetry.json",
]
PACKAGE_MANIFEST_FILE = "package_manifest.json"
PACKAGE_COMPLETE_FILE_COUNT = 8

CONSUMER_REQUIRED_CHECK_IDS = [
    "authorized-source-bound-execution",
    "fresh-model-snapshot-byte-revalidation",
    "pre-model-load-measurement-lock",
    "authorization-consumed-before-model-load",
    "frozen-g4-map-and-normalizers",
    "exact-nine-cell-roster",
    "opened-twentysix-group-roster",
    "replication-remained-sealed",
    "generic-layer-replay",
    "final-and-penultimate-observer-selection",
    "complete-234-record-table",
    "direct-replay-fidelity",
    "all-controls-and-cell-results-retained",
    "cell-specific-cost-accounting",
    "no-raw-neural-payload-persisted",
    "exact-atomic-package",
]
RETIRED_CHECK_IDS = ["opened-thirty-group-roster", "complete-270-record-table"]

FORBIDDEN_RECORD_KEYS = frozenset(
    {
        "activation",
        "activations",
        "hidden_state",
        "hidden_states",
        "logit",
        "logits",
        "model_output",
        "model_outputs",
        "prompt",
        "prompt_text",
        "prompt_texts",
        "tensor",
        "tensors",
    }
)
FORBIDDEN_KEY_MARKERS = ("activation", "hidden_state", "logit", "model_output", "prompt_text")

PRODUCER_ROLE_FILES = {
    "g5_scientific_execution_entrypoint": "src/neural_geometry/system_resonance_g5_execution.py",
    "g5_entrypoint_tests": "tests/test_system_resonance_g5_execution.py",
}
CONSUMER_MODULE_PATH = "src/system_resonance/neural_g5_v04_execution.py"
CONSUMER_TEST_PATH = "tests/test_neural_g5_v04_execution.py"

PREFLIGHT_RECEIPT_SCHEMA = "system-resonance-neural-g5-v04-execution-consumer-preflight.v1"
PROTOCOL_VALIDATION_SCHEMA = "system-resonance-neural-g5-v04-execution-consumer-validation.v1"
RECEIPT_VALIDATION_SCHEMA = "system-resonance-neural-g5-v04-preflight-receipt-validation.v1"
PACKAGE_VALIDATION_SCHEMA = "system-resonance-neural-g5-v04-package-validation.v1"

MODEL_ID = "EleutherAI/pythia-410m-deduped"
MODEL_REVISION = "c4fc8d586d62df497f1f9b69d66d3ca419992d3e"
MODEL_EXACT_FILE_COUNT = 8
MODEL_TOTAL_SIZE_BYTES = 1_824_952_788

CLAIM_MARKERS = ("fresh", "replication", "scaling", "allometry", "resonance", "product")


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def _sha256_file(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _require_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"G5 v0.4 consumer binding requires a mapping for {label}")
    return value


def _require_sha256(value: Any, label: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or any(
        char not in "0123456789abcdef" for char in value
    ):
        raise ValueError(f"G5 v0.4 consumer binding requires a lowercase sha256 for {label}")
    return value


def _require_commit(value: Any, label: str) -> str:
    if not isinstance(value, str) or len(value) != 40 or any(
        char not in "0123456789abcdef" for char in value
    ):
        raise ValueError(f"G5 v0.4 consumer binding requires a lowercase commit hash for {label}")
    return value


def _inside(root: Path, relative: Any, label: str) -> Path:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError(f"G5 v0.4 consumer binding requires a repo-relative path for {label}")
    path = (root / relative).resolve()
    path.relative_to(root.resolve())
    return path


def _git(repo_root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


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


def _contains_forbidden_record_payload(value: Any) -> bool:
    for key in _walk_keys(value):
        if key in {"prompt_persisted", "raw_neural_state_persisted"}:
            continue
        if key in FORBIDDEN_RECORD_KEYS or any(
            marker in key for marker in FORBIDDEN_KEY_MARKERS
        ):
            return True
    return False


def _symlink_present(root: Path) -> bool:
    return any(path.is_symlink() for path in root.rglob("*"))


def _load_design_protocol(
    protocol: Mapping[str, Any], *, repo_root: Path
) -> tuple[dict[str, Any], dict[str, Any]]:
    predecessors = _require_mapping(
        protocol.get("predecessor_bindings"), "predecessor bindings"
    )
    design_binding = _require_mapping(
        predecessors.get("design_preregistration"), "design preregistration binding"
    )
    if set(design_binding) != {"protocol_id", "path", "file_sha256", "validation"}:
        raise ValueError("design preregistration binding keys drifted")
    if design_binding.get("protocol_id") != G5_V04_PROTOCOL_ID:
        raise ValueError("design preregistration binding must target preregistration.v0.4")
    if design_binding.get("validation") != "revalidated_in_memory_on_every_consumer_validation":
        raise ValueError("design preregistration must be revalidated on every consumer validation")
    design_path = _inside(repo_root, design_binding.get("path"), "design preregistration")
    if not design_path.is_file():
        raise ValueError(f"missing bound design preregistration: {design_path}")
    if _sha256_file(design_path) != _require_sha256(
        design_binding.get("file_sha256"), "design preregistration file"
    ):
        raise ValueError("design preregistration file_sha256 mismatch")

    retired = predecessors.get("permanently_retired_predecessors")
    if not isinstance(retired, list):
        raise ValueError("permanently_retired_predecessors must be declared")
    retired_ids = {
        str(item.get("protocol_id"))
        for item in retired
        if isinstance(item, Mapping) and item.get("status") == RETIRED_STATUS
    }
    if retired_ids != RETIRED_PREDECESSOR_IDS:
        raise ValueError("consumer binding must permanently retire the v0.2/v0.3 G5 predecessors")
    remainder = {
        key: value
        for key, value in protocol.items()
        if key not in {"predecessor_bindings", "producer_reconciliation"}
    }
    if any(
        retired_id in json.dumps(remainder, sort_keys=True)
        for retired_id in RETIRED_PREDECESSOR_IDS
    ):
        raise ValueError("retired v0.2/v0.3 identifiers must never be bound outside the retirement list")

    design_protocol = _load_json(design_path)
    design_report = validate_g5_v04_preregistration(design_protocol, repo_root=repo_root)
    return design_protocol, design_report


def _load_opened_group_ids(repo_root: Path, design_protocol: Mapping[str, Any]) -> list[str]:
    bindings = _require_mapping(
        design_protocol.get("prerequisite_bindings"), "design prerequisite bindings"
    )
    records_binding = _require_mapping(
        bindings.get("g4_v04_group_records"), "G4 v0.4 group records binding"
    )
    records_path = _inside(repo_root, records_binding.get("path"), "G4 v0.4 group records")
    if not records_path.is_file():
        raise ValueError(f"missing G4 v0.4 group records: {records_path}")
    if _sha256_file(records_path) != _require_sha256(
        records_binding.get("file_sha256"), "G4 v0.4 group records file"
    ):
        raise ValueError("G4 v0.4 group records file_sha256 mismatch")
    records = _load_jsonl(records_path)
    group_ids = sorted({str(record["group_id"]) for record in records})
    if len(group_ids) != EXPECTED_OPENED_GROUP_COUNT:
        raise ValueError("G4 v0.4 opened roster drifted from 26 groups")
    return group_ids


def _verify_producer_binding(
    protocol: Mapping[str, Any],
    *,
    repo_root: Path,
    producer_repo_root: Path | None,
) -> dict[str, Any]:
    sources = _require_mapping(protocol.get("source_bindings"), "source bindings")
    producer = _require_mapping(sources.get("producer"), "producer source binding")
    if producer.get("repository") != "git@github.com:InvariantDynamics/neural-geometry.git":
        raise ValueError("producer repository drifted")
    if producer.get("required_reference") != "origin/main":
        raise ValueError("producer must bind origin/main")
    bound_commit = _require_commit(producer.get("bound_commit"), "producer bound_commit")
    if producer.get("entrypoint") != "ng-run-system-resonance-g5-localization":
        raise ValueError("producer entrypoint drifted")
    if producer.get("file_verification_required_before_execution") is not True:
        raise ValueError("producer file verification must be required before execution")

    roles = _require_mapping(producer.get("roles"), "producer roles")
    if set(roles) != set(PRODUCER_ROLE_FILES):
        raise ValueError("producer role set drifted")
    expected_files: dict[str, str] = {}
    for role, rel_path in PRODUCER_ROLE_FILES.items():
        role_binding = _require_mapping(roles.get(role), f"producer role {role}")
        if set(role_binding) != {"path", "file_sha256"}:
            raise ValueError(f"producer role {role} keys drifted")
        if role_binding.get("path") != rel_path:
            raise ValueError(f"producer role {role} path drifted")
        expected_files[rel_path] = _require_sha256(
            role_binding.get("file_sha256"), f"producer role {role}"
        )

    consumer = _require_mapping(sources.get("consumer"), "consumer source binding")
    if consumer.get("repository") != "git@github.com:InvariantDynamics/systems-resonance.git":
        raise ValueError("consumer repository drifted")
    if consumer.get("required_reference") != "origin/main":
        raise ValueError("consumer must bind origin/main")
    if consumer.get("commit_recording") != "recorded_in_consumer_preflight_receipt_not_embedded":
        raise ValueError("consumer commit must be recorded in the preflight receipt, never embedded")
    consumer_roles = _require_mapping(consumer.get("roles"), "consumer roles")
    if set(consumer_roles) != {"g5_execution_preflight_validator", "g5_consumer_tests"}:
        raise ValueError("consumer role set drifted")
    for role, rel_path in (
        ("g5_execution_preflight_validator", CONSUMER_MODULE_PATH),
        ("g5_consumer_tests", CONSUMER_TEST_PATH),
    ):
        role_binding = _require_mapping(consumer_roles.get(role), f"consumer role {role}")
        if (
            role_binding.get("path") != rel_path
            or role_binding.get("sha256_recording") != "recorded_in_consumer_preflight_receipt"
        ):
            raise ValueError(f"consumer role {role} binding drifted")

    producer_files_verified = False
    producer_git_ancestry_verified = False
    if producer_repo_root is not None:
        producer_root = producer_repo_root.resolve()
        if not producer_root.is_dir():
            raise ValueError(f"producer checkout missing: {producer_root}")
        for rel_path, expected_sha in expected_files.items():
            file_path = _inside(producer_root, rel_path, f"producer file {rel_path}")
            if not file_path.is_file():
                raise ValueError(f"missing producer file: {file_path}")
            if _sha256_file(file_path) != expected_sha:
                raise ValueError(f"producer file digest drifted: {rel_path}")
        producer_files_verified = True
        if (producer_root / ".git").exists():
            head = _git(producer_root, "rev-parse", "HEAD")
            subprocess.run(
                ["git", "-C", str(producer_root), "merge-base", "--is-ancestor", bound_commit, head],
                check=True,
            )
            producer_git_ancestry_verified = True

    return {
        "producer_commit": bound_commit,
        "producer_files_verified": producer_files_verified,
        "producer_git_ancestry_verified": producer_git_ancestry_verified,
    }


def _validate_model_binding(protocol: Mapping[str, Any], *, repo_root: Path) -> None:
    model = _require_mapping(protocol.get("model_binding"), "model binding")
    if (
        model.get("model_id") != MODEL_ID
        or model.get("revision") != MODEL_REVISION
        or not isinstance(model.get("attestation_package_id"), str)
        or not model.get("attestation_package_id")
        or model.get("exact_file_count") != MODEL_EXACT_FILE_COUNT
        or model.get("total_size_bytes") != MODEL_TOTAL_SIZE_BYTES
        or model.get("fresh_cache_revalidation_required_before_model_load") is not True
    ):
        raise ValueError("G5 frozen model identity or revalidation rule drifted")
    manifest_binding = _require_mapping(
        model.get("attestation_manifest"), "model attestation manifest binding"
    )
    if set(manifest_binding) != {"path", "file_sha256"}:
        raise ValueError("model attestation manifest binding keys drifted")
    manifest_path = _inside(repo_root, manifest_binding.get("path"), "model attestation manifest")
    if not manifest_path.is_file():
        raise ValueError(f"missing model attestation manifest: {manifest_path}")
    if _sha256_file(manifest_path) != _require_sha256(
        manifest_binding.get("file_sha256"), "model attestation manifest"
    ):
        raise ValueError("model attestation manifest file_sha256 mismatch")


def _validate_frozen_measurement(
    protocol: Mapping[str, Any], design_report: Mapping[str, Any]
) -> None:
    frozen = _require_mapping(protocol.get("frozen_measurement"), "frozen measurement")
    if (
        frozen.get("transfer_mode") != "frozen_g4_v04_map_without_refit"
        or frozen.get("refit_or_reselection_permitted") is not False
        or frozen.get("normalizer_refit_permitted") is not False
        or frozen.get("design_authority") != "predecessor_bindings.design_preregistration"
        or frozen.get("measurement_cell_count") != EXPECTED_CELL_COUNT
        or frozen.get("opened_group_count") != EXPECTED_OPENED_GROUP_COUNT
        or frozen.get("observation_count") != EXPECTED_OBSERVATION_COUNT
        or frozen.get("sealed_replication_group_count") != SEALED_REPLICATION_GROUP_COUNT
        or frozen.get("replication_opened") is not False
    ):
        raise ValueError("frozen measurement roster drifted from the v0.4 design")
    if (
        design_report.get("opened_group_count") != EXPECTED_OPENED_GROUP_COUNT
        or design_report.get("measurement_cell_count") != EXPECTED_CELL_COUNT
        or design_report.get("observation_count") != EXPECTED_OBSERVATION_COUNT
        or design_report.get("execution_authorized") is not False
    ):
        raise ValueError("bound design preregistration is not the blocked v0.4 roster")


def _validate_reconciliation(protocol: Mapping[str, Any]) -> list[str]:
    reconciliation = _require_mapping(
        protocol.get("producer_reconciliation"), "producer reconciliation"
    )
    if reconciliation.get("status") != "required_before_any_execution":
        raise ValueError("producer reconciliation must remain required before any execution")
    items = reconciliation.get("items")
    if not isinstance(items, list):
        raise ValueError("producer reconciliation items must be declared")
    item_ids: list[str] = []
    for item in items:
        item_map = _require_mapping(item, "producer reconciliation item")
        item_id = str(item_map.get("item_id"))
        item_ids.append(item_id)
        for field in ("producer_current", "v04_design", "required_change"):
            if not isinstance(item_map.get(field), str) or not item_map.get(field):
                raise ValueError(f"producer reconciliation item {item_id} requires {field}")
        if item_id == "record-roster-v04" and (
            "opened-twentysix-group-roster" not in item_map["required_change"]
            or "complete-234-record-table" not in item_map["required_change"]
        ):
            raise ValueError("record-roster-v04 reconciliation must rename the roster checks")
    if set(item_ids) != REQUIRED_RECONCILIATION_IDS:
        raise ValueError("producer reconciliation item set drifted")
    return sorted(item_ids)


def _validate_package_contract(protocol: Mapping[str, Any]) -> None:
    package = _require_mapping(protocol.get("package_contract"), "package contract")
    if (
        package.get("required_artifact_paths") != PACKAGE_ARTIFACT_PATHS
        or package.get("package_manifest_file") != PACKAGE_MANIFEST_FILE
        or package.get("complete_file_count") != PACKAGE_COMPLETE_FILE_COUNT
        or package.get("required_check_ids_v04") != CONSUMER_REQUIRED_CHECK_IDS
        or package.get("retired_check_ids") != RETIRED_CHECK_IDS
        or package.get("record_count_required") != EXPECTED_OBSERVATION_COUNT
        or package.get("exact_file_set_required") is not True
        or package.get("symlinks_forbidden") is not True
        or package.get("atomic_publish_required") is not True
        or package.get("manifest_written_last") is not True
        or package.get("artifact_hash_and_size_required") is not True
        or package.get("attempt_and_failure_receipts_outside_package_required") is not True
        or package.get("prompt_logits_and_raw_hidden_states_persisted") is not False
        or package.get("complete_cell_group_table_required") is not True
    ):
        raise ValueError("G5 v0.4 consumer package contract drifted")
    schema_versions = _require_mapping(
        package.get("artifact_schema_versions"), "artifact schema versions"
    )
    if set(schema_versions) != set(PACKAGE_ARTIFACT_PATHS):
        raise ValueError("artifact schema version map drifted")
    for rel_path, schema in schema_versions.items():
        if not isinstance(schema, str) or not schema.startswith("sno.system_resonance_g5"):
            raise ValueError(f"artifact schema version drifted for {rel_path}")


def _validate_prospective_and_claims(protocol: Mapping[str, Any]) -> str:
    prospective = _require_mapping(
        protocol.get("prospective_execution"), "prospective execution"
    )
    run_id = prospective.get("one_shot_run_id")
    if (
        not isinstance(run_id, str)
        or not run_id.startswith("pythia410m-g5-localization-")
        or prospective.get("run_id_state") != "reserved_not_authorized"
        or prospective.get("authorized_attempt_count") != 0
        or prospective.get("maximum_future_attempt_count") != 1
        or prospective.get("no_overwrite_required") is not True
        or prospective.get("retry_under_same_protocol_permitted") is not False
        or prospective.get("outside_git_required") is not True
        or not isinstance(prospective.get("lab_relative_package_path"), str)
    ):
        raise ValueError("prospective execution must remain reserved, one-shot, and outside Git")

    claims = protocol.get("claims_not_supported")
    if not isinstance(claims, list) or not all(
        isinstance(claim, str) and claim for claim in claims
    ):
        raise ValueError("G5 unsupported-claim inventory is missing")
    claim_text = " ".join(claims).lower()
    if any(marker not in claim_text for marker in CLAIM_MARKERS):
        raise ValueError("G5 unsupported-claim inventory is incomplete")
    return run_id


def validate_g5_v04_execution_consumer_protocol(
    protocol: Mapping[str, Any],
    *,
    repo_root: Path,
    producer_repo_root: Path | None = None,
) -> dict[str, Any]:
    """Validate the blocked consumer execution binding fail-closed."""
    if (
        protocol.get("schema_version") != EXECUTION_V04_SCHEMA_VERSION
        or protocol.get("protocol_id") != EXECUTION_V04_PROTOCOL_ID
        or protocol.get("contract_status") != EXECUTION_V04_STATUS
        or protocol.get("evidence_stage") != "E1"
        or protocol.get("evidence_stage_ceiling") != "E2"
    ):
        raise ValueError("unsupported G5 v0.4 consumer execution binding identity")

    authorization = _require_mapping(protocol.get("authorization"), "authorization")
    if not authorization or any(value is not False for value in authorization.values()):
        raise ValueError("G5 v0.4 consumer binding must keep all authorization flags set to false")
    if protocol.get("execution_authorized") is not False:
        raise ValueError("G5 v0.4 consumer binding must keep execution_authorized false")

    _, design_report = _load_design_protocol(protocol, repo_root=repo_root)
    _validate_frozen_measurement(protocol, design_report)
    producer_report = _verify_producer_binding(
        protocol, repo_root=repo_root, producer_repo_root=producer_repo_root
    )
    _validate_model_binding(protocol, repo_root=repo_root)
    reconciliation_ids = _validate_reconciliation(protocol)
    _validate_package_contract(protocol)
    run_id = _validate_prospective_and_claims(protocol)

    return {
        "schema_version": PROTOCOL_VALIDATION_SCHEMA,
        "valid": True,
        "status": "valid_but_blocked_pending_producer_reconciliation_and_owner_one_shot_authorization",
        "protocol_id": EXECUTION_V04_PROTOCOL_ID,
        "evidence_stage": "E1",
        "one_shot_run_id": run_id,
        "opened_group_count": EXPECTED_OPENED_GROUP_COUNT,
        "measurement_cell_count": EXPECTED_CELL_COUNT,
        "observation_count": EXPECTED_OBSERVATION_COUNT,
        "sealed_replication_group_count": SEALED_REPLICATION_GROUP_COUNT,
        "producer_commit": producer_report["producer_commit"],
        "producer_files_verified": producer_report["producer_files_verified"],
        "producer_git_ancestry_verified": producer_report["producer_git_ancestry_verified"],
        "reconciliation_item_ids": reconciliation_ids,
        "required_check_id_count": len(CONSUMER_REQUIRED_CHECK_IDS),
        "design_revalidation": {
            "valid": design_report["valid"],
            "status": design_report["status"],
            "frozen_coefficient_matrix_sha256": design_report[
                "frozen_coefficient_matrix_sha256"
            ],
            "frozen_normalizer_sha256": design_report["frozen_normalizer_sha256"],
        },
        "execution_authorized": False,
    }


def build_g5_v04_consumer_preflight_receipt(
    protocol: Mapping[str, Any],
    *,
    repo_root: Path,
    package_dir: Path,
    attempt_receipt: Path,
    failure_receipt: Path,
    producer_repo_root: Path | None = None,
    protocol_path: Path | None = None,
) -> dict[str, Any]:
    """Build a consumer preflight receipt that keeps every authorization flag false."""
    report = validate_g5_v04_execution_consumer_protocol(
        protocol, repo_root=repo_root, producer_repo_root=producer_repo_root
    )
    for value, label in (
        (package_dir, "package_dir"),
        (attempt_receipt, "attempt_receipt"),
        (failure_receipt, "failure_receipt"),
    ):
        if not value.is_absolute():
            raise ValueError(f"G5 v0.4 consumer preflight {label} must be an absolute outside-Git path")
        if value.exists():
            raise ValueError(f"G5 v0.4 consumer preflight {label} must be absent before execution")

    consumer_commit = _git(repo_root, "rev-parse", "HEAD")
    module_path = _inside(repo_root, CONSUMER_MODULE_PATH, "consumer module")
    test_path = _inside(repo_root, CONSUMER_TEST_PATH, "consumer tests")
    if not module_path.is_file() or not test_path.is_file():
        raise ValueError("consumer module or test file is missing")

    if protocol_path is None:
        protocol_path = (repo_root / DEFAULT_PROTOCOL_PATH).resolve()
    receipt: dict[str, Any] = {
        "schema_version": PREFLIGHT_RECEIPT_SCHEMA,
        "valid": True,
        "execution_ready": False,
        "scientific_execution_authorized": False,
        "replication_authorized": False,
        "shortcut_refit_authorized": False,
        "protocol_id": EXECUTION_V04_PROTOCOL_ID,
        "protocol_sha256": _sha256_file(protocol_path),
        "one_shot_run_id": report["one_shot_run_id"],
        "producer_commit": report["producer_commit"],
        "consumer_commit": consumer_commit,
        "consumer_module_sha256": _sha256_file(module_path),
        "consumer_test_sha256": _sha256_file(test_path),
        "producer_files_verified": report["producer_files_verified"],
        "producer_git_ancestry_verified": report["producer_git_ancestry_verified"],
        "producer_must_revalidate_model_bytes": True,
        "authorization_consumed_on_model_load_attempt": False,
        "reconciliation_items_confirmed": True,
        "outside_git_required": True,
        "package_dir": str(package_dir),
        "attempt_receipt": str(attempt_receipt),
        "failure_receipt": str(failure_receipt),
    }
    receipt["receipt_sha256"] = _canonical_json_sha256(receipt)
    return receipt


def validate_g5_v04_consumer_preflight_receipt(
    receipt: Mapping[str, Any],
    *,
    protocol: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate a consumer preflight receipt against the blocked binding."""
    prospective = _require_mapping(
        protocol.get("prospective_execution"), "prospective execution"
    )
    producer = _require_mapping(
        _require_mapping(protocol.get("source_bindings"), "source bindings").get("producer"),
        "producer source binding",
    )
    if (
        receipt.get("schema_version") != PREFLIGHT_RECEIPT_SCHEMA
        or receipt.get("valid") is not True
        or receipt.get("execution_ready") is not False
        or receipt.get("scientific_execution_authorized") is not False
        or receipt.get("replication_authorized") is not False
        or receipt.get("shortcut_refit_authorized") is not False
        or receipt.get("protocol_id") != EXECUTION_V04_PROTOCOL_ID
        or receipt.get("one_shot_run_id") != prospective.get("one_shot_run_id")
        or receipt.get("producer_commit") != producer.get("bound_commit")
        or receipt.get("producer_must_revalidate_model_bytes") is not True
        or receipt.get("authorization_consumed_on_model_load_attempt") is not False
        or receipt.get("reconciliation_items_confirmed") is not True
        or receipt.get("outside_git_required") is not True
    ):
        raise ValueError("G5 v0.4 consumer preflight receipt is invalid")
    normalized = dict(receipt)
    claimed_hash = normalized.pop("receipt_sha256", None)
    if _canonical_json_sha256(normalized) != claimed_hash:
        raise ValueError("G5 v0.4 consumer preflight receipt hash drifted")
    for field in ("package_dir", "attempt_receipt", "failure_receipt"):
        value = receipt.get(field)
        if not isinstance(value, str) or not Path(value).is_absolute():
            raise ValueError(f"G5 v0.4 consumer preflight {field} is invalid")
    return {
        "schema_version": RECEIPT_VALIDATION_SCHEMA,
        "valid": True,
        "receipt_sha256": claimed_hash,
        "package_dir": receipt["package_dir"],
        "attempt_receipt": receipt["attempt_receipt"],
        "failure_receipt": receipt["failure_receipt"],
        "scientific_execution_authorized": False,
    }


def _artifact_hashes(package_dir: Path) -> dict[str, dict[str, Any]]:
    return {
        rel_path: {
            "sha256": _sha256_file(package_dir / rel_path),
            "size_bytes": (package_dir / rel_path).stat().st_size,
        }
        for rel_path in PACKAGE_ARTIFACT_PATHS
    }


def validate_g5_v04_scientific_package(
    package_dir: Path,
    *,
    protocol: Mapping[str, Any],
    repo_root: Path,
) -> dict[str, Any]:
    """Replay-validate the structure of a future completed G5 v0.4 scientific package.

    Metric-table replay is deferred to the reconciled producer replay validator; this
    consumer validator enforces the exact file set, schema identities, the v0.4 roster
    (26 opened groups x 9 cells = 234 records), the renamed check roster, the
    no-raw-payload boundary, the sealed-replication boundary, and the requirement that
    the package reference this consumer binding without claiming execution under the
    blocked binding itself.
    """
    report = validate_g5_v04_execution_consumer_protocol(protocol, repo_root=repo_root)
    design_protocol, design_report = _load_design_protocol(protocol, repo_root=repo_root)
    expected_groups = _load_opened_group_ids(repo_root, design_protocol)

    package_dir = package_dir.resolve()
    if not package_dir.is_dir():
        raise ValueError(f"G5 v0.4 scientific package missing: {package_dir}")
    if _symlink_present(package_dir):
        raise ValueError("G5 v0.4 scientific package contains symlinks")
    observed_files = {
        path.relative_to(package_dir).as_posix()
        for path in package_dir.rglob("*")
        if path.is_file()
    }
    expected_files = set(PACKAGE_ARTIFACT_PATHS) | {PACKAGE_MANIFEST_FILE}
    if observed_files != expected_files:
        raise ValueError("G5 v0.4 scientific package file set is not exact")

    package_contract = _require_mapping(
        protocol.get("package_contract"), "package contract"
    )
    schema_versions = package_contract["artifact_schema_versions"]
    artifacts: dict[str, Any] = {}
    for rel_path in PACKAGE_ARTIFACT_PATHS:
        artifact_path = package_dir / rel_path
        if rel_path.endswith(".jsonl"):
            artifacts[rel_path] = _load_jsonl(artifact_path)
        else:
            artifacts[rel_path] = _load_json(artifact_path)
            if artifacts[rel_path].get("schema_version") != schema_versions[rel_path]:
                raise ValueError(f"G5 v0.4 scientific package schema drifted: {rel_path}")

    records: Sequence[Mapping[str, Any]] = artifacts["records/cell_group_records.jsonl"]
    record_schema = schema_versions["records/cell_group_records.jsonl"]
    if len(records) != EXPECTED_OBSERVATION_COUNT:
        raise ValueError("G5 v0.4 scientific package must contain exactly 234 records")
    for record in records:
        if record.get("schema_version") != record_schema:
            raise ValueError("G5 v0.4 scientific record schema drifted")
    if _contains_forbidden_record_payload(records):
        raise ValueError("G5 v0.4 scientific records contain a forbidden raw payload field")
    observed_groups = sorted({str(record.get("group_id")) for record in records})
    if observed_groups != expected_groups:
        raise ValueError("G5 v0.4 scientific package group roster drifted")
    expected_cells = set(EXPECTED_CELL_IDS)
    observed_cells = {str(record.get("cell_id")) for record in records}
    if observed_cells != expected_cells:
        raise ValueError("G5 v0.4 scientific package cell roster drifted")
    pairs = {(str(r.get("cell_id")), str(r.get("group_id"))) for r in records}
    if len(pairs) != EXPECTED_OBSERVATION_COUNT:
        raise ValueError("G5 v0.4 scientific package cell-by-group table is not complete")
    if any(str(record.get("role")) == "replication" for record in records):
        raise ValueError("G5 v0.4 scientific package opened sealed replication support")

    cell_results = artifacts["results/cell_results.json"]
    result_rows = cell_results.get("cell_results")
    if (
        cell_results.get("every_cell_reported") is not True
        or not isinstance(result_rows, list)
        or len(result_rows) != EXPECTED_CELL_COUNT
        or {str(row.get("cell_id")) for row in result_rows} != expected_cells
        or any(len(_require_mapping(row.get("controls"), "result controls")) != 4 for row in result_rows)
    ):
        raise ValueError("G5 v0.4 scientific cell-result roster drifted")

    checks = artifacts["conformance/checks.json"]
    check_rows = checks.get("checks")
    if not isinstance(check_rows, list):
        raise ValueError("G5 v0.4 scientific checks artifact drifted")
    observed_check_ids = [str(row.get("check_id")) for row in check_rows]
    if set(observed_check_ids) & set(RETIRED_CHECK_IDS):
        raise ValueError("G5 v0.4 scientific package contains retired v0.3 roster checks")
    if sorted(observed_check_ids) != sorted(CONSUMER_REQUIRED_CHECK_IDS):
        raise ValueError("G5 v0.4 scientific check roster drifted")
    if any(str(row.get("status")) != "pass" for row in check_rows):
        raise ValueError("G5 v0.4 scientific checks must all pass in a completed package")
    if checks.get("replication_opened") is not False:
        raise ValueError("G5 v0.4 scientific checks replication boundary drifted")

    provenance = artifacts["provenance/provenance.json"]
    if provenance.get("scientific_execution_authorized") is not True:
        raise ValueError("completed G5 v0.4 package must record the consumed armed authorization")
    if provenance.get("replication_opened") is not False:
        raise ValueError("completed G5 v0.4 package must keep replication sealed")
    if provenance.get("g4_map_refit") is not False:
        raise ValueError("completed G5 v0.4 package must not refit the frozen G4 v0.4 map")
    blocked_sha = None
    protocol_path = (repo_root / DEFAULT_PROTOCOL_PATH).resolve()
    if protocol_path.is_file():
        blocked_sha = _sha256_file(protocol_path)
    if blocked_sha is not None and provenance.get("protocol_sha256") == blocked_sha:
        raise ValueError(
            "G5 v0.4 package must not claim execution under the blocked consumer binding"
        )
    if blocked_sha is not None and provenance.get("consumer_binding_sha256") != blocked_sha:
        raise ValueError(
            "G5 v0.4 package must reference this consumer binding for roster and semantics"
        )
    _require_sha256(provenance.get("protocol_sha256"), "package execution protocol")
    _require_commit(provenance.get("producer_commit"), "package producer commit")

    telemetry = artifacts["operations/telemetry.json"]
    if (
        telemetry.get("causal_lm_logits_materialized") is not False
        or telemetry.get("raw_prompts_logits_or_hidden_states_persisted") is not False
        or telemetry.get("replication_group_count_opened") != 0
    ):
        raise ValueError("G5 v0.4 scientific telemetry boundary drifted")

    manifest = _load_json(package_dir / PACKAGE_MANIFEST_FILE)
    if (
        manifest.get("schema_version")
        != package_contract.get("package_manifest_schema_version")
        or manifest.get("package_schema_version")
        != package_contract.get("package_schema_version")
        or not isinstance(manifest.get("package_id"), str)
        or not manifest.get("package_id")
        or manifest.get("protocol_id") != EXECUTION_V04_PROTOCOL_ID
        or manifest.get("record_count") != EXPECTED_OBSERVATION_COUNT
        or manifest.get("cell_count") != EXPECTED_CELL_COUNT
        or manifest.get("complete") is not True
        or manifest.get("atomic_publish") is not True
        or manifest.get("manifest_written_last") is not True
        or manifest.get("authorization_consumed") is not True
        or manifest.get("replication_opened") is not False
        or manifest.get("retry_under_same_protocol_authorized") is not False
        or manifest.get("evidence_stage") != "E2"
        or manifest.get("claims_not_supported") != protocol.get("claims_not_supported")
    ):
        raise ValueError("G5 v0.4 scientific manifest boundary drifted")
    if manifest.get("artifacts") != _artifact_hashes(package_dir):
        raise ValueError("G5 v0.4 scientific artifact binding failed")

    return {
        "schema_version": PACKAGE_VALIDATION_SCHEMA,
        "valid": True,
        "package_id": manifest["package_id"],
        "protocol_id": EXECUTION_V04_PROTOCOL_ID,
        "record_count": EXPECTED_OBSERVATION_COUNT,
        "group_count": len(observed_groups),
        "cell_count": EXPECTED_CELL_COUNT,
        "replication_opened": False,
        "metric_replay": "deferred_to_reconciled_producer_replay_validator",
        "consumer_binding_validation": report["status"],
        "design_status": design_report["status"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Validate the blocked G5 v0.4 consumer execution binding, a consumer "
            "preflight receipt, or a future completed G5 v0.4 scientific package."
        )
    )
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--protocol", type=Path, default=DEFAULT_PROTOCOL_PATH)
    parser.add_argument("--producer-repo-root", type=Path, default=None)
    parser.add_argument("--receipt", type=Path, default=None)
    parser.add_argument("--validate-package", type=Path, default=None)
    parser.add_argument("--build-preflight-receipt", type=Path, default=None)
    parser.add_argument("--package-dir", type=Path, default=None)
    parser.add_argument("--attempt-receipt", type=Path, default=None)
    parser.add_argument("--failure-receipt", type=Path, default=None)
    args = parser.parse_args(argv)

    repo_root = args.repo_root.resolve()
    protocol_path = (
        args.protocol if args.protocol.is_absolute() else (repo_root / args.protocol)
    ).resolve()
    protocol = _load_json(protocol_path)

    if args.build_preflight_receipt is not None:
        if not (args.package_dir and args.attempt_receipt and args.failure_receipt):
            raise SystemExit(
                "--build-preflight-receipt requires --package-dir, --attempt-receipt, and --failure-receipt"
            )
        output_path = args.build_preflight_receipt
        if output_path.exists():
            raise SystemExit("preflight receipt output must be absent")
        receipt = build_g5_v04_consumer_preflight_receipt(
            protocol,
            repo_root=repo_root,
            package_dir=args.package_dir,
            attempt_receipt=args.attempt_receipt,
            failure_receipt=args.failure_receipt,
            producer_repo_root=args.producer_repo_root,
            protocol_path=protocol_path,
        )
        output_path.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(receipt, indent=2, sort_keys=True))
        return 0

    if args.receipt is not None:
        receipt = _load_json(args.receipt)
        report = validate_g5_v04_consumer_preflight_receipt(receipt, protocol=protocol)
    elif args.validate_package is not None:
        report = validate_g5_v04_scientific_package(
            args.validate_package, protocol=protocol, repo_root=repo_root
        )
    else:
        report = validate_g5_v04_execution_consumer_protocol(
            protocol, repo_root=repo_root, producer_repo_root=args.producer_repo_root
        )
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
