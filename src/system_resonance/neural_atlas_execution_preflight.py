"""Fail-closed, non-authorizing preflight for the G5 localization experiment.

This module validates immutable source and evidence bindings, the frozen
measurement roster, the reviewed synthetic runner package, the retained model
attestation package, and the prospective outside-Git package paths.  It never
loads a model, reads model-cache bytes, generates neural records, or evaluates
the G5 scientific gate.
"""

from __future__ import annotations

import argparse
import ast
from collections.abc import Mapping, Sequence
import hashlib
import json
import os
from pathlib import Path
import subprocess
from typing import Any

from system_resonance.neural_atlas_localization import validate_preregistration
from system_resonance.neural_atlas_runner_conformance import (
    load_json,
    validate_package as validate_runner_conformance_package,
)
from system_resonance.neural_g4_execution import canonical_sha256, sha256_file


PROTOCOL_SCHEMA_VERSION = (
    "neural-reducibility-localization-execution-preflight.v0.3"
)
PROTOCOL_ID = "pythia410m-g5-fixed-map-localization-execution-preflight.v0.3"
PREFLIGHT_SCHEMA_VERSION = (
    "system-resonance-neural-localization-execution-preflight.v0.1"
)
CONTRACT_STATUS = (
    "source_bound_preflight_blocked_on_scientific_entrypoint_and_authorization"
)
EXPECTED_BLOCKERS = [
    "merged_producer_scientific_execution_entrypoint_absent",
    "explicit_one_shot_authorization_absent",
]
EXPECTED_PRE_MODEL_LOAD_CHECKS = [
    "clean_exact_producer_execution_checkout",
    "fresh_model_cache_byte_revalidation",
    "empty_outside_git_output_target",
    "authorization_and_attempt_receipt_lock",
]
EXPECTED_CELL_IDS = [
    "fixed-gap-12__layer04-to16",
    "fixed-gap-12__layer06-to18",
    "fixed-gap-12__layer08-to20",
    "fixed-gap-12__layer10-to22",
    "fixed-target-24__layer08-to24",
    "fixed-target-24__layer10-to24",
    "fixed-target-24__layer14-to24",
    "fixed-target-24__layer16-to24",
    "observer-ablation__layer12-penultimate-to24-final",
]
EXPECTED_PACKAGE_PATHS = [
    "execution/measurement_lock.json",
    "records/cell_group_records.jsonl",
    "results/cell_results.json",
    "cost/cell_cost_ledger.json",
    "conformance/checks.json",
    "provenance/provenance.json",
    "operations/telemetry.json",
]
EXPECTED_PREDECESSORS = {
    "g5_readiness",
    "g5_design",
    "g5_runner_conformance_contract",
    "g5_runner_conformance_reference",
    "g5_runner_conformance_manifest",
    "model_attestation_contract",
    "model_attestation_reference",
    "model_attestation_manifest",
    "g4_primary_reference",
    "g4_primary_manifest",
    "g4_primary_result",
    "g4_assignment_lock",
    "g4_cost_ledger",
    "g4_group_records",
}
EXPECTED_TOP_LEVEL_KEYS = {
    "schema_version",
    "protocol_id",
    "contract_status",
    "evidence_stage",
    "evidence_stage_ceiling",
    "claim_classification",
    "research_question",
    "predecessor_bindings",
    "source_bindings",
    "producer_execution_surface",
    "model_binding",
    "frozen_measurement",
    "prospective_execution",
    "authorization",
    "readiness_policy",
    "package_contract",
    "finding_policy",
    "claims_not_supported",
    "stop_conditions",
}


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


def _safe_relative(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError(f"{label} must be trimmed non-empty text")
    path = Path(value)
    if path.is_absolute() or ".." in path.parts:
        raise ValueError(f"{label} must be relative and non-traversing")
    return path.as_posix()


def _inside(root: Path, relative: Any, label: str) -> Path:
    path = (root / _safe_relative(relative, label)).resolve()
    try:
        path.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label} escapes its declared root") from error
    return path


def _assert_outside_repositories(
    path: Path, *, producer_repo_root: Path, consumer_repo_root: Path, label: str
) -> None:
    resolved = path.resolve()
    for root in (producer_repo_root.resolve(), consumer_repo_root.resolve()):
        try:
            resolved.relative_to(root)
        except ValueError:
            continue
        raise ValueError(f"{label} must remain outside Git repositories")


def _git_bytes(repo_root: Path, revision: str, relative: str) -> bytes:
    return subprocess.run(
        ["git", "show", f"{revision}:{relative}"],
        cwd=repo_root,
        check=True,
        capture_output=True,
    ).stdout


def _git_text(repo_root: Path, revision: str, relative: str) -> str:
    return _git_bytes(repo_root, revision, relative).decode("utf-8")


def _git_reference(repo_root: Path, reference: str) -> str:
    return subprocess.run(
        ["git", "rev-parse", reference],
        cwd=repo_root,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def _verify_repo_source_binding(
    binding: Mapping[str, Any], *, repo_root: Path, label: str
) -> dict[str, Any]:
    _exact_keys(
        binding,
        {"repository", "merged_commit", "required_reference", "source_files"},
        f"{label} source binding",
    )
    commit = _require_commit(binding.get("merged_commit"), f"{label} commit")
    reference = binding.get("required_reference")
    if reference != "origin/main":
        raise ValueError(f"{label} required reference must remain origin/main")
    origin_main = _git_reference(repo_root, reference)
    if subprocess.run(
        ["git", "merge-base", "--is-ancestor", commit, origin_main],
        cwd=repo_root,
        check=False,
        capture_output=True,
    ).returncode != 0:
        raise ValueError(f"{label} commit is not merged into origin/main")
    files = binding.get("source_files")
    if not isinstance(files, list) or not files:
        raise ValueError(f"{label} source file inventory is empty")
    roles: set[str] = set()
    verified: list[dict[str, str]] = []
    for item_value in files:
        item = _mapping(item_value, f"{label} source file")
        _exact_keys(item, {"role", "path", "sha256"}, f"{label} source file")
        role = item.get("role")
        if not isinstance(role, str) or not role or role in roles:
            raise ValueError(f"{label} source roles must be unique non-empty text")
        roles.add(role)
        relative = _safe_relative(item.get("path"), f"{label} source path")
        expected = _require_sha256(item.get("sha256"), f"{label} source hash")
        observed = hashlib.sha256(_git_bytes(repo_root, commit, relative)).hexdigest()
        if observed != expected:
            raise ValueError(f"{label} merged source hash drifted: {role}")
        verified.append({"role": role, "path": relative, "sha256": observed})
    return {
        "repository": binding["repository"],
        "merged_commit": commit,
        "origin_main": origin_main,
        "source_files": verified,
        "immutable_git_tree_verified": True,
        "current_worktree_state_used": False,
    }


def _verify_repo_artifact(
    binding: Mapping[str, Any], *, repo_root: Path, label: str
) -> dict[str, str]:
    _exact_keys(binding, {"path", "sha256"}, f"{label} binding")
    path = _inside(repo_root, binding.get("path"), label)
    expected = _require_sha256(binding.get("sha256"), f"{label} hash")
    if not path.is_file() or path.is_symlink() or sha256_file(path) != expected:
        raise ValueError(f"{label} repository artifact drifted")
    return {"path": binding["path"], "sha256": expected}


def _package_symlinks(package_dir: Path) -> list[str]:
    found: list[str] = []
    for root, directories, files in os.walk(package_dir, followlinks=False):
        base = Path(root)
        for name in (*directories, *files):
            path = base / name
            if path.is_symlink():
                found.append(path.relative_to(package_dir).as_posix())
    return sorted(found)


def _verify_committed_package_manifest(
    package_dir: Path, *, expected_manifest_sha256: str, expected_package_id: str
) -> dict[str, Any]:
    if package_dir.is_symlink() or not package_dir.is_dir():
        raise ValueError("bound package directory is missing or symlinked")
    symlinks = _package_symlinks(package_dir)
    if symlinks:
        raise ValueError(f"bound package contains symlinks: {symlinks}")
    manifest_path = package_dir / "package_manifest.json"
    if sha256_file(manifest_path) != expected_manifest_sha256:
        raise ValueError("bound package manifest hash drifted")
    manifest = load_json(manifest_path)
    if (
        manifest.get("package_id") != expected_package_id
        or manifest.get("complete") is not True
        or manifest.get("atomic_publish") is not True
        or manifest.get("manifest_written_last") is not True
    ):
        raise ValueError("bound package identity or publication boundary drifted")
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, Mapping) or not artifacts:
        raise ValueError("bound package manifest has no artifact map")
    expected_files = {"package_manifest.json"}
    total_bytes = manifest_path.stat().st_size
    for role, item_value in artifacts.items():
        item = _mapping(item_value, f"package artifact {role}")
        _exact_keys(item, {"path", "sha256", "size_bytes"}, f"package artifact {role}")
        relative = _safe_relative(item.get("path"), f"package artifact {role}")
        expected_files.add(relative)
        path = _inside(package_dir, relative, f"package artifact {role}")
        size = item.get("size_bytes")
        if type(size) is not int or size < 0:
            raise ValueError(f"package artifact size is invalid: {role}")
        if (
            not path.is_file()
            or path.is_symlink()
            or sha256_file(path) != _require_sha256(item.get("sha256"), str(role))
            or path.stat().st_size != size
        ):
            raise ValueError(f"bound package artifact drifted: {role}")
        total_bytes += size
    observed_files = {
        path.relative_to(package_dir).as_posix()
        for path in package_dir.rglob("*")
        if path.is_file()
    }
    if observed_files != expected_files:
        raise ValueError("bound package file set is not exact")
    return {
        "package_id": expected_package_id,
        "manifest_sha256": expected_manifest_sha256,
        "artifact_count": len(artifacts),
        "total_package_file_bytes": total_bytes,
        "exact_file_set_verified": True,
    }


def validate_protocol_structure(protocol: Mapping[str, Any]) -> None:
    _exact_keys(protocol, EXPECTED_TOP_LEVEL_KEYS, "G5 execution preflight")
    if (
        protocol.get("schema_version") != PROTOCOL_SCHEMA_VERSION
        or protocol.get("protocol_id") != PROTOCOL_ID
        or protocol.get("contract_status") != CONTRACT_STATUS
        or protocol.get("evidence_stage") != "E1"
        or protocol.get("evidence_stage_ceiling") != "E1"
        or protocol.get("claim_classification")
        != "execution_readiness_instrument_only_not_localization_or_reducibility_evidence"
    ):
        raise ValueError("unsupported G5 execution-preflight identity")
    predecessors = _mapping(protocol.get("predecessor_bindings"), "predecessors")
    if set(predecessors) != EXPECTED_PREDECESSORS:
        raise ValueError("G5 execution-preflight predecessor set is incomplete")
    sources = _mapping(protocol.get("source_bindings"), "source bindings")
    _exact_keys(sources, {"producer", "consumer"}, "source bindings")
    surface = _mapping(
        protocol.get("producer_execution_surface"), "producer execution surface"
    )
    if (
        surface.get("synthetic_conformance_entrypoint")
        != "ng-build-system-resonance-g5-runner-conformance"
        or surface.get("scientific_execution_entrypoint") is not None
        or surface.get("bound_module_scope") != "synthetic_only"
        or surface.get("generic_kernels_present") is not True
        or surface.get("model_load_capable") is not False
        or surface.get("neural_record_generation_capable") is not False
        or surface.get("scientific_package_generation_capable") is not False
        or surface.get("execution_surface_status")
        != "blocked_missing_scientific_entrypoint"
        or surface.get("separate_scientific_entrypoint_required") is not True
    ):
        raise ValueError("producer execution-surface disposition drifted")
    measurement = _mapping(protocol.get("frozen_measurement"), "frozen measurement")
    if (
        measurement.get("cell_ids") != EXPECTED_CELL_IDS
        or measurement.get("measurement_cell_count") != 9
        or measurement.get("opened_group_count") != 30
        or measurement.get("observation_count") != 270
        or measurement.get("inherited_role_counts")
        != {
            "shortcut_training": 15,
            "shortcut_calibration": 9,
            "primary_evaluation": 6,
        }
        or measurement.get("sealed_replication_group_count") != 4
        or measurement.get("replication_opened") is not False
        or measurement.get("transfer_mode") != "frozen_g4_map_without_refit"
        or measurement.get("refit_reselection_or_renormalization_permitted")
        is not False
        or measurement.get("macro_error_tolerance") != 0.5
        or measurement.get("minimum_groups_within_tolerance") != 5
        or measurement.get("query_count") != 60
        or measurement.get("all_cells_must_pass") is not False
        or measurement.get("empirical_scaling_or_allometry_evaluated") is not False
    ):
        raise ValueError("frozen G5 measurement design drifted")
    prospective = _mapping(
        protocol.get("prospective_execution"), "prospective execution"
    )
    if (
        prospective.get("prospective_one_shot_run_id")
        != "pythia410m-g5-localization-20260802-v0.3"
        or prospective.get("run_id_state") != "reserved_not_authorized"
        or prospective.get("authorized_attempt_count") != 0
        or prospective.get("maximum_future_attempt_count") != 1
        or prospective.get("future_authorization_consumed_on_first_model_load_attempt")
        is not True
        or prospective.get("retry_under_same_authorized_protocol_permitted")
        is not False
    ):
        raise ValueError("prospective one-shot boundary drifted")
    authorization = _mapping(protocol.get("authorization"), "authorization")
    if not authorization or any(
        value is not False
        for key, value in authorization.items()
        if key != "new_protocol_version_required_for_authorization"
    ):
        raise ValueError("G5 execution-preflight authorizations must remain false")
    if authorization.get("new_protocol_version_required_for_authorization") is not True:
        raise ValueError("a new authorized protocol version must remain required")
    readiness = _mapping(protocol.get("readiness_policy"), "readiness policy")
    if (
        readiness.get("valid_preflight_status") != "valid_but_blocked"
        or readiness.get("valid_preflight_is_scientific_result") is not False
        or readiness.get("execution_ready") is not False
        or readiness.get("current_blockers") != EXPECTED_BLOCKERS
        or readiness.get("pre_model_load_checks_repeated_at_execution")
        != EXPECTED_PRE_MODEL_LOAD_CHECKS
        or readiness.get(
            "authorized_protocol_must_bind_this_protocol_and_merged_validator"
        )
        is not True
    ):
        raise ValueError("G5 execution-readiness policy drifted")
    package = _mapping(protocol.get("package_contract"), "package contract")
    if (
        package.get("required_artifact_paths") != EXPECTED_PACKAGE_PATHS
        or package.get("exact_file_set_required") is not True
        or package.get("symlinks_forbidden") is not True
        or package.get("atomic_publish_required") is not True
        or package.get("manifest_written_last") is not True
        or package.get("artifact_hash_and_size_required") is not True
        or package.get("attempt_and_failure_receipts_outside_package_required")
        is not True
        or package.get("prompt_logits_and_raw_hidden_states_persisted") is not False
        or package.get("complete_cell_group_table_required") is not True
    ):
        raise ValueError("future scientific package boundary drifted")


def _verify_producer_surface(
    protocol: Mapping[str, Any], *, producer_repo_root: Path
) -> dict[str, Any]:
    binding = _mapping(
        _mapping(protocol.get("source_bindings"), "sources").get("producer"),
        "producer binding",
    )
    commit = _require_commit(binding.get("merged_commit"), "producer commit")
    source = _git_text(
        producer_repo_root,
        commit,
        "src/neural_geometry/system_resonance_g5_localization.py",
    )
    pyproject = _git_text(producer_repo_root, commit, "pyproject.toml")
    tree = ast.parse(source)
    forbidden_model_symbols = {
        "AutoModelForCausalLM",
        "AutoTokenizer",
        "from_pretrained",
        "safe_open",
        "load_file",
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name in forbidden_model_symbols:
                    raise ValueError("bound synthetic producer imports forbidden model-loading symbol")
        elif isinstance(node, ast.Name) and node.id in forbidden_model_symbols:
            raise ValueError("bound synthetic producer references forbidden model-loading symbol")
        elif isinstance(node, ast.Attribute) and node.attr in forbidden_model_symbols:
            raise ValueError("bound synthetic producer calls forbidden model-loading attribute")
    if (
        "synthetic-only G5 localization runner package" not in source
        or "It cannot load a model," not in source
        or "ng-build-system-resonance-g5-runner-conformance" not in pyproject
    ):
        raise ValueError("bound producer synthetic-only scope cannot be proven")
    if "ng-run-system-resonance-g5" in pyproject:
        raise ValueError("producer surface changed; freeze a new protocol version")
    return {
        "synthetic_conformance_entrypoint_present": True,
        "scientific_execution_entrypoint_present": False,
        "generic_kernels_present": True,
        "model_load_capable": False,
        "neural_record_generation_capable": False,
        "status": "blocked_missing_scientific_entrypoint",
    }


def _prospective_paths(
    protocol: Mapping[str, Any],
    *,
    lab_root: Path,
    producer_repo_root: Path,
    consumer_repo_root: Path,
) -> dict[str, Any]:
    prospective = _mapping(
        protocol.get("prospective_execution"), "prospective execution"
    )
    path_fields = {
        "package": "lab_relative_package_path",
        "preflight_receipt": "lab_relative_preflight_receipt_path",
        "attempt_receipt": "lab_relative_attempt_receipt_path",
        "failure_receipt": "lab_relative_failure_receipt_path",
    }
    observed: dict[str, str] = {}
    for role, field in path_fields.items():
        path = _inside(lab_root, prospective.get(field), f"prospective {role}")
        _assert_outside_repositories(
            path,
            producer_repo_root=producer_repo_root,
            consumer_repo_root=consumer_repo_root,
            label=f"prospective {role}",
        )
        if path.exists() or path.is_symlink():
            raise ValueError(f"prospective {role} already exists")
        observed[role] = prospective[field]
    return {
        "lab_relative_paths": observed,
        "all_targets_absent": True,
        "outside_git_verified": True,
        "existing_lab_artifact_data_accessed": False,
    }


def build_preflight(
    *,
    protocol_path: Path,
    consumer_repo_root: Path,
    producer_repo_root: Path,
    lab_root: Path,
) -> dict[str, Any]:
    protocol_path = protocol_path.resolve()
    consumer_repo_root = consumer_repo_root.resolve()
    producer_repo_root = producer_repo_root.resolve()
    lab_root = lab_root.resolve()
    protocol = load_json(protocol_path)
    validate_protocol_structure(protocol)

    predecessors = _mapping(protocol.get("predecessor_bindings"), "predecessors")
    verified_predecessors = {
        label: _verify_repo_artifact(
            _mapping(binding, label), repo_root=consumer_repo_root, label=label
        )
        for label, binding in predecessors.items()
    }

    sources = _mapping(protocol.get("source_bindings"), "source bindings")
    verified_sources = {
        "producer": _verify_repo_source_binding(
            _mapping(sources.get("producer"), "producer source"),
            repo_root=producer_repo_root,
            label="producer",
        ),
        "consumer": _verify_repo_source_binding(
            _mapping(sources.get("consumer"), "consumer source"),
            repo_root=consumer_repo_root,
            label="consumer",
        ),
    }
    producer_surface = _verify_producer_surface(
        protocol, producer_repo_root=producer_repo_root
    )

    design_path = _inside(
        consumer_repo_root,
        predecessors["g5_design"]["path"],
        "G5 design",
    )
    design_validation = validate_preregistration(
        protocol_path=design_path,
        repo_root=consumer_repo_root,
        producer_repo_root=producer_repo_root,
    )
    conformance_contract_path = _inside(
        consumer_repo_root,
        predecessors["g5_runner_conformance_contract"]["path"],
        "G5 conformance contract",
    )
    conformance_package_dir = (
        consumer_repo_root
        / "artifacts/reference/neural-geometry-pythia410m-g5-runner-conformance-package.v0.1"
    )
    conformance_validation = validate_runner_conformance_package(
        package_dir=conformance_package_dir,
        contract=load_json(conformance_contract_path),
        contract_path=conformance_contract_path,
        repo_root=consumer_repo_root,
        producer_repo_root=producer_repo_root,
        require_manifest_mtime=False,
    )
    if not conformance_validation.get("valid"):
        raise ValueError("G5 runner conformance did not independently validate")

    model = _mapping(protocol.get("model_binding"), "model binding")
    attestation_package_dir = (
        consumer_repo_root
        / "artifacts/reference/neural-geometry-pythia410m-model-snapshot-attestation-package.v0.1"
    )
    attestation_package = _verify_committed_package_manifest(
        attestation_package_dir,
        expected_manifest_sha256=_require_sha256(
            model.get("attestation_manifest_sha256"), "attestation manifest"
        ),
        expected_package_id=str(model.get("attestation_package_id")),
    )
    attestation_reference = load_json(
        _inside(
            consumer_repo_root,
            predecessors["model_attestation_reference"]["path"],
            "model attestation reference",
        )
    )
    model_reference = _mapping(attestation_reference.get("model"), "model reference")
    if (
        model_reference.get("repo_id") != model.get("model_id")
        or model_reference.get("revision") != model.get("revision")
        or model_reference.get("exact_file_count") != model.get("exact_file_count")
        or model_reference.get("total_size_bytes") != model.get("total_size_bytes")
    ):
        raise ValueError("model attestation reference disagrees with protocol")

    prospective_paths = _prospective_paths(
        protocol,
        lab_root=lab_root,
        producer_repo_root=producer_repo_root,
        consumer_repo_root=consumer_repo_root,
    )
    receipt_without_hash = {
        "schema_version": PREFLIGHT_SCHEMA_VERSION,
        "valid": True,
        "status": "valid_but_blocked",
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": sha256_file(protocol_path),
        "prospective_one_shot_run_id": protocol["prospective_execution"][
            "prospective_one_shot_run_id"
        ],
        "evidence_stage": "E1",
        "execution_ready": False,
        "scientific_execution_authorized": False,
        "current_blockers": EXPECTED_BLOCKERS,
        "source_bindings": verified_sources,
        "predecessor_bindings": verified_predecessors,
        "producer_execution_surface": producer_surface,
        "frozen_design": {
            "design_validation_passed": True,
            "cell_count": design_validation["measurement_cell_count"],
            "opened_group_count": design_validation["opened_prompt_groups"],
            "observation_count": design_validation["planned_observations"],
            "replication_opened": False,
            "refit_reselection_or_renormalization_permitted": False,
        },
        "runner_conformance": {
            "valid": True,
            "package_id": conformance_validation["package_id"],
            "producer_checks_passed": conformance_validation[
                "producer_required_checks_passed"
            ],
            "independent_consumer_checks_passed": conformance_validation[
                "independent_consumer_checks_passed"
            ],
            "model_loaded": False,
            "scientific_gate_evaluated": False,
            "replication_opened": False,
        },
        "model_attestation": {
            **attestation_package,
            "model_id": model["model_id"],
            "revision": model["revision"],
            "exact_model_file_count": model["exact_file_count"],
            "attested_model_bytes": model["total_size_bytes"],
            "current_cache_bytes_accessed": False,
            "fresh_cache_revalidation_required_before_model_load": True,
        },
        "prospective_paths": prospective_paths,
        "pre_model_load_checks_complete": False,
        "model_cache_accessed": False,
        "model_loaded": False,
        "neural_records_generated": False,
        "scientific_gate_evaluated": False,
        "replication_opened": False,
        "scaling_or_allometry_evaluated": False,
        "next_gate": "implement_and_conform_a_separate_scientific_producer_entrypoint_then_create_a_new_explicitly_authorized_protocol",
        "claim_classification": "valid_non_authorizing_execution_readiness_preflight_with_retained_blockers",
    }
    return {
        **receipt_without_hash,
        "receipt_sha256": canonical_sha256(receipt_without_hash),
    }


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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Validate the source-bound, non-authorizing G5 execution-readiness "
            "preflight without model or neural-record access."
        )
    )
    parser.add_argument("--protocol", type=Path, required=True)
    parser.add_argument("--consumer-repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--producer-repo-root", type=Path, required=True)
    parser.add_argument("--lab-root", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        consumer_repo_root = args.consumer_repo_root.resolve()
        producer_repo_root = args.producer_repo_root.resolve()
        receipt = build_preflight(
            protocol_path=args.protocol.resolve(),
            consumer_repo_root=consumer_repo_root,
            producer_repo_root=producer_repo_root,
            lab_root=args.lab_root.resolve(),
        )
        if args.output is not None:
            output = args.output.resolve()
            _assert_outside_repositories(
                output,
                producer_repo_root=producer_repo_root,
                consumer_repo_root=consumer_repo_root,
                label="preflight receipt",
            )
            write_json_atomic_new(output, receipt)
    except (
        OSError,
        TypeError,
        ValueError,
        json.JSONDecodeError,
        subprocess.CalledProcessError,
    ) as error:
        print(
            json.dumps(
                {
                    "schema_version": PREFLIGHT_SCHEMA_VERSION,
                    "valid": False,
                    "execution_ready": False,
                    "scientific_execution_authorized": False,
                    "model_loaded": False,
                    "replication_opened": False,
                    "error": str(error),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 1
    print(json.dumps(receipt, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
