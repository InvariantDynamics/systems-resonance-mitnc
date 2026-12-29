"""Independently validate a Neural Geometry model-snapshot attestation.

This consumer rehashes every live cache blob and reruns the official Hub cache
verification.  It treats all snapshot files as opaque bytes and never imports
the producer, deserializes weights, instantiates a tokenizer, or opens G4 data.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any


CONTRACT_SCHEMA_VERSION = "neural-model-snapshot-attestation.v0.1"
EXPECTED_CONTRACT_SHA256 = (
    "3ca6bc4f9e411a943704d6547352f31c6a2e0c1b8bca702400f19687d8252f5a"
)
PACKAGE_SCHEMA_VERSION = "sno.system_resonance_model_snapshot_attestation_package.v0.1"
MANIFEST_SCHEMA_VERSION = "sno.system_resonance_model_snapshot_attestation_manifest.v0.1"
ATTESTATION_SCHEMA_VERSION = "sno.system_resonance_model_snapshot_attestation.v0.1"
VERIFICATION_SCHEMA_VERSION = "sno.huggingface_cache_verification_receipt.v0.1"
CHECKS_SCHEMA_VERSION = "sno.system_resonance_model_snapshot_attestation_checks.v0.1"
TELEMETRY_SCHEMA_VERSION = "sno.system_resonance_model_snapshot_attestation_telemetry.v0.1"
VALIDATION_SCHEMA_VERSION = "system-resonance-neural-model-snapshot-attestation-validation.v0.1"

PACKAGE_PATHS = {
    "snapshot_attestation": "snapshot/attestation.json",
    "official_verification": "verification/huggingface_cache_verify.json",
    "checks": "conformance/checks.json",
    "telemetry": "operations/telemetry.json",
}
EXPECTED_PROTOCOL_BINDINGS = {
    "base_trial": (
        "pythia410m-g4-affine-ridge-shortcut-trial.v0.1",
        "protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.1.json",
        "70d6c86fa7a418b7cabd9c66f8405b89b026164f6a19d794ab5a18495faf90bb",
    ),
    "cost_policy": (
        "pythia410m-g4-affine-ridge-shortcut-trial.v0.2",
        "protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.2.json",
        "5c9520d3935b94dda7f980a1dfe2cbfe8bc4e55ab379c3fee05d8de5bb9215f5",
    ),
    "runner_conformance": (
        "pythia410m-g4-affine-ridge-runner-conformance.v0.1",
        "protocols/neural-geometry-pythia410m-g4-runner-conformance.v0.1.json",
        "f4d70935d53781316073a3c4921f16d0c174a699fb5c9eb223db1a2b213bacff",
    ),
}
EXPECTED_SNAPSHOT_FILES = {
    ".gitattributes": "repository_metadata",
    "README.md": "model_card",
    "config.json": "model_configuration",
    "model.safetensors": "model_weights_safetensors",
    "pytorch_model.bin": "model_weights_pytorch",
    "special_tokens_map.json": "tokenizer_special_tokens",
    "tokenizer.json": "tokenizer_definition",
    "tokenizer_config.json": "tokenizer_configuration",
}
REQUIRED_CHECK_IDS = [
    "protocol-bindings",
    "exact-snapshot-roster",
    "cache-symlink-containment",
    "complete-streaming-sha256",
    "stable-file-identity",
    "lfs-content-address-match",
    "official-hub-verification",
    "exact-complete-package",
    "no-model-deserialization",
    "no-g4-data-access",
    "telemetry-separation",
]

OfficialVerifier = Callable[[Path, Mapping[str, Any], str], dict[str, Any]]


def canonical_json_sha256(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"expected JSON object: {path}")
    return value


def _inside(root: Path, relative: str, label: str) -> Path:
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError as error:
        raise ValueError(f"{label} escapes repository root") from error
    return candidate


def validate_contract(
    contract: Mapping[str, Any],
    *,
    contract_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    contract_sha = sha256_file(contract_path)
    if contract_sha != EXPECTED_CONTRACT_SHA256:
        raise ValueError("model snapshot attestation contract hash drifted")
    if (
        contract.get("schema_version") != CONTRACT_SCHEMA_VERSION
        or contract.get("contract_id")
        != "pythia410m-g4-model-snapshot-attestation.v0.1"
        or contract.get("contract_status") != "preregistered_read_only_attestation"
        or contract.get("evidence_stage") != "E1"
        or contract.get("evidence_stage_ceiling") != "E1"
        or contract.get("claim_classification")
        != "model_snapshot_byte_identity_and_provenance_only_not_model_behavior_or_reducibility_evidence"
    ):
        raise ValueError("model snapshot contract identity or claim boundary drifted")
    bindings = contract.get("protocol_bindings")
    if not isinstance(bindings, Mapping) or set(bindings) != set(EXPECTED_PROTOCOL_BINDINGS):
        raise ValueError("model snapshot protocol binding set drifted")
    for role, expected in EXPECTED_PROTOCOL_BINDINGS.items():
        item = bindings.get(role)
        if not isinstance(item, Mapping) or (
            item.get("protocol_id"),
            item.get("path"),
            item.get("sha256"),
        ) != expected:
            raise ValueError(f"model snapshot protocol binding drifted: {role}")
        source = _inside(repo_root, expected[1], f"protocol binding {role}")
        if not source.is_file() or sha256_file(source) != expected[2]:
            raise ValueError(f"model snapshot protocol source hash mismatch: {role}")
    identity = contract.get("snapshot_identity")
    if not isinstance(identity, Mapping) or (
        identity.get("provider") != "huggingface_hub"
        or identity.get("repo_type") != "model"
        or identity.get("repo_id") != "EleutherAI/pythia-410m-deduped"
        or identity.get("revision") != "c4fc8d586d62df497f1f9b69d66d3ca419992d3e"
        or identity.get("cache_repo_directory")
        != "models--EleutherAI--pythia-410m-deduped"
    ):
        raise ValueError("model snapshot identity drifted")
    exact_files = identity.get("exact_files")
    if not isinstance(exact_files, list) or {
        item.get("path"): item.get("role")
        for item in exact_files
        if isinstance(item, Mapping)
    } != EXPECTED_SNAPSHOT_FILES:
        raise ValueError("model snapshot file contract drifted")
    boundary = contract.get("attestation_boundary")
    forbidden = {
        "model_load_authorized",
        "weight_deserialization_authorized",
        "tokenizer_instantiation_authorized",
        "inference_authorized",
        "g4_record_generation_authorized",
        "shortcut_training_authorized",
        "primary_or_replication_access_authorized",
    }
    if (
        not isinstance(boundary, Mapping)
        or boundary.get("cached_snapshot_byte_reads_authorized") is not True
        or boundary.get("network_metadata_verification_authorized") is not True
        or any(boundary.get(key) is not False for key in forbidden)
    ):
        raise ValueError("model snapshot attestation boundary drifted")
    verification = contract.get("official_verification_contract")
    if not isinstance(verification, Mapping) or (
        verification.get("verifier") != "huggingface_hub_cli"
        or verification.get("command") != "hf cache verify"
        or verification.get("output_format") != "json"
        or verification.get("fail_on_missing_files") is not True
        or verification.get("fail_on_extra_files") is not True
        or verification.get("expected_checked_file_count") != 8
        or verification.get("rerun_by_independent_consumer") is not True
    ):
        raise ValueError("official verifier contract drifted")
    package = contract.get("package_contract")
    if not isinstance(package, Mapping) or (
        package.get("artifacts") != PACKAGE_PATHS
        or package.get("manifest_path") != "package_manifest.json"
        or package.get("required_check_ids") != REQUIRED_CHECK_IDS
    ):
        raise ValueError("model snapshot package contract drifted")
    readiness = contract.get("execution_readiness")
    if not isinstance(readiness, Mapping) or (
        readiness.get("model_snapshot_byte_attestation_authorized") is not True
        or readiness.get("g4_execution_authorized") is not False
    ):
        raise ValueError("model snapshot execution boundary drifted")
    return {"valid": True, "contract_sha256": contract_sha}


def run_huggingface_verifier(
    cache_root: Path,
    contract: Mapping[str, Any],
    executable: str = "hf",
) -> dict[str, Any]:
    identity = contract["snapshot_identity"]
    command = [
        executable,
        "cache",
        "verify",
        identity["repo_id"],
        "--revision",
        identity["revision"],
        "--cache-dir",
        str(cache_root),
        "--fail-on-missing-files",
        "--fail-on-extra-files",
        "--format",
        "json",
    ]
    completed = subprocess.run(command, capture_output=True, text=True, timeout=120, check=False)
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        raise ValueError(f"independent official Hub verification failed: {detail}")
    try:
        raw = json.loads(completed.stdout)
    except json.JSONDecodeError as error:
        raise ValueError("independent official Hub verifier did not return JSON") from error
    snapshot_root = (
        cache_root
        / identity["cache_repo_directory"]
        / "snapshots"
        / identity["revision"]
    ).resolve()
    if (
        not isinstance(raw, Mapping)
        or raw.get("repo_id") != identity["repo_id"]
        or raw.get("repo_type") != identity["repo_type"]
        or raw.get("checked") != 8
        or Path(str(raw.get("path", ""))).resolve() != snapshot_root
    ):
        raise ValueError("independent official Hub verification result drifted")
    version_run = subprocess.run(
        [executable, "--version"], capture_output=True, text=True, timeout=30, check=False
    )
    version = version_run.stdout.strip() if version_run.returncode == 0 else "unavailable"
    return {
        "schema_version": VERIFICATION_SCHEMA_VERSION,
        "status": "pass",
        "verifier": "huggingface_hub_cli",
        "verifier_version": version,
        "repo_type": identity["repo_type"],
        "repo_id": identity["repo_id"],
        "revision": identity["revision"],
        "checked_file_count": raw["checked"],
        "fail_on_missing_files": True,
        "fail_on_extra_files": True,
        "command_template": "hf cache verify <REPO_ID> --revision <REVISION> --cache-dir <CACHE_ROOT> --fail-on-missing-files --fail-on-extra-files --format json",
        "raw_stdout_sha256": hashlib.sha256(completed.stdout.encode()).hexdigest(),
        "cache_path_persisted": False,
    }


def independently_inspect_snapshot(
    cache_root: Path, contract: Mapping[str, Any]
) -> dict[str, Any]:
    identity = contract["snapshot_identity"]
    model_cache_root = (cache_root / identity["cache_repo_directory"]).resolve()
    snapshot_root = model_cache_root / "snapshots" / identity["revision"]
    blobs_root = (model_cache_root / "blobs").resolve()
    if not snapshot_root.is_dir() or snapshot_root.is_symlink():
        raise ValueError("independent inspection found a missing or symlinked snapshot root")
    if not blobs_root.is_dir() or blobs_root.is_symlink():
        raise ValueError("independent inspection found a missing or symlinked blobs root")
    if {path.name for path in snapshot_root.iterdir()} != set(EXPECTED_SNAPSHOT_FILES):
        raise ValueError("independent snapshot roster is not exact")
    files: list[dict[str, Any]] = []
    for relative, role in EXPECTED_SNAPSHOT_FILES.items():
        link = snapshot_root / relative
        if not link.is_symlink():
            raise ValueError(f"independent inspection found a non-symlink entry: {relative}")
        target = link.resolve(strict=True)
        try:
            target.relative_to(blobs_root)
        except ValueError as error:
            raise ValueError(f"independent inspection found a symlink escape: {relative}") from error
        if not target.is_file() or target.is_symlink():
            raise ValueError(f"independent inspection found a non-file blob: {relative}")
        before = target.stat()
        digest = sha256_file(target)
        after = target.stat()
        if (
            before.st_dev,
            before.st_ino,
            before.st_size,
            before.st_mtime_ns,
        ) != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise ValueError(f"independent inspection observed a changing blob: {relative}")
        blob_id = target.name
        is_sha256_blob = len(blob_id) == 64 and all(c in "0123456789abcdef" for c in blob_id)
        if is_sha256_blob and digest != blob_id:
            raise ValueError(f"independent LFS content-address check failed: {relative}")
        files.append(
            {
                "path": relative,
                "role": role,
                "storage": "huggingface_cache_symlink",
                "blob_id": blob_id,
                "blob_id_kind": "lfs_sha256" if is_sha256_blob else "git_object_id",
                "lfs_content_address_match": True if is_sha256_blob else None,
                "size_bytes": after.st_size,
                "sha256": digest,
                "stable_identity_while_hashed": True,
                "symlink_target_beneath_blobs_directory": True,
            }
        )
    files.sort(key=lambda item: item["path"])
    return {
        "schema_version": ATTESTATION_SCHEMA_VERSION,
        "repo_type": identity["repo_type"],
        "repo_id": identity["repo_id"],
        "revision": identity["revision"],
        "files": files,
        "exact_file_count": len(files),
        "total_size_bytes": sum(item["size_bytes"] for item in files),
        "roster_sha256": canonical_json_sha256(files),
        "hash_algorithm": "sha256",
        "all_files_stream_hashed": True,
        "all_file_identities_stable": True,
        "all_cache_symlinks_contained": True,
        "all_lfs_content_addresses_matched": True,
        "model_loaded": False,
        "weights_deserialized": False,
        "tokenizer_instantiated": False,
        "inference_executed": False,
        "g4_records_accessed_or_generated": False,
    }


def _package_symlinks(package_dir: Path) -> list[str]:
    found: list[str] = []
    for root, directory_names, file_names in os.walk(package_dir, followlinks=False):
        root_path = Path(root)
        for name in (*directory_names, *file_names):
            path = root_path / name
            if path.is_symlink():
                found.append(path.relative_to(package_dir).as_posix())
    return sorted(found)


def _verification_semantics(receipt: Mapping[str, Any]) -> dict[str, Any]:
    """Compare verification meaning while retaining each environment's CLI version."""
    return {key: value for key, value in receipt.items() if key != "verifier_version"}


def validate_package(
    *,
    package_dir: Path,
    cache_root: Path,
    contract: Mapping[str, Any],
    contract_path: Path,
    repo_root: Path,
    verifier: OfficialVerifier = run_huggingface_verifier,
    verifier_executable: str = "hf",
    require_manifest_mtime: bool = True,
) -> dict[str, Any]:
    package_dir = package_dir.resolve()
    if _package_symlinks(package_dir):
        raise ValueError("independent consumer rejected package symlinks before content read")
    contract_validation = validate_contract(
        contract,
        contract_path=contract_path,
        repo_root=repo_root,
    )
    expected_files = set(PACKAGE_PATHS.values()) | {"package_manifest.json"}
    observed_files = {
        path.relative_to(package_dir).as_posix()
        for path in package_dir.rglob("*")
        if path.is_file()
    }
    if observed_files != expected_files:
        raise ValueError("independent consumer found an inexact package file set")
    manifest_path = package_dir / "package_manifest.json"
    manifest = load_json(manifest_path)
    if (
        manifest.get("schema_version") != MANIFEST_SCHEMA_VERSION
        or manifest.get("package_schema_version") != PACKAGE_SCHEMA_VERSION
        or manifest.get("contract_id") != contract["contract_id"]
        or manifest.get("contract_sha256") != contract_validation["contract_sha256"]
        or manifest.get("complete") is not True
        or manifest.get("atomic_publish") is not True
        or manifest.get("manifest_written_last") is not True
        or manifest.get("model_loaded") is not False
        or manifest.get("weights_deserialized") is not False
        or manifest.get("g4_execution_authorized") is not False
    ):
        raise ValueError("independent consumer found manifest boundary drift")
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, Mapping) or set(artifacts) != set(PACKAGE_PATHS):
        raise ValueError("independent consumer found an incomplete artifact map")
    for role, relative in PACKAGE_PATHS.items():
        item = artifacts.get(role)
        path = package_dir / relative
        if not isinstance(item, Mapping) or (
            item.get("path") != relative
            or item.get("sha256") != sha256_file(path)
            or item.get("size_bytes") != path.stat().st_size
        ):
            raise ValueError(f"independent package artifact binding failed: {role}")
    if require_manifest_mtime:
        if not all(
            manifest_path.stat().st_mtime_ns
            >= (package_dir / path).stat().st_mtime_ns
            for path in PACKAGE_PATHS.values()
        ):
            raise ValueError("independent consumer found a non-terminal manifest")

    recorded_attestation = load_json(package_dir / PACKAGE_PATHS["snapshot_attestation"])
    live_attestation = independently_inspect_snapshot(cache_root, contract)
    if canonical_json_sha256(recorded_attestation) != canonical_json_sha256(live_attestation):
        raise ValueError("independent byte rehash does not match recorded attestation")
    recorded_verification = load_json(package_dir / PACKAGE_PATHS["official_verification"])
    live_verification = verifier(cache_root, contract, verifier_executable)
    if canonical_json_sha256(_verification_semantics(recorded_verification)) != canonical_json_sha256(
        _verification_semantics(live_verification)
    ):
        raise ValueError("independent official Hub verification replay mismatch")
    checks = load_json(package_dir / PACKAGE_PATHS["checks"])
    if (
        checks.get("schema_version") != CHECKS_SCHEMA_VERSION
        or checks.get("required_check_ids") != REQUIRED_CHECK_IDS
        or [item.get("check_id") for item in checks.get("checks", [])] != REQUIRED_CHECK_IDS
        or any(item.get("status") != "pass" for item in checks.get("checks", []))
        or checks.get("all_required_checks_passed") is not True
        or checks.get("model_loaded") is not False
        or checks.get("weights_deserialized") is not False
        or checks.get("g4_execution_authorized") is not False
    ):
        raise ValueError("independent consumer rejected producer checks")
    telemetry = load_json(package_dir / PACKAGE_PATHS["telemetry"])
    if (
        telemetry.get("schema_version") != TELEMETRY_SCHEMA_VERSION
        or telemetry.get("model_loaded") is not False
        or telemetry.get("weights_deserialized") is not False
        or telemetry.get("tokenizer_instantiated") is not False
        or telemetry.get("inference_executed") is not False
        or telemetry.get("g4_records_accessed_or_generated") is not False
        or telemetry.get("raw_model_bytes_persisted_in_package") is not False
        or telemetry.get("cache_path_persisted") is not False
    ):
        raise ValueError("independent consumer rejected telemetry boundary drift")
    return {
        "schema_version": VALIDATION_SCHEMA_VERSION,
        "valid": True,
        "package_id": manifest["package_id"],
        "contract_id": contract["contract_id"],
        "contract_sha256": contract_validation["contract_sha256"],
        "exact_file_count": live_attestation["exact_file_count"],
        "total_size_bytes": live_attestation["total_size_bytes"],
        "roster_sha256": live_attestation["roster_sha256"],
        "official_hub_verification_passed": True,
        "producer_verifier_version": recorded_verification["verifier_version"],
        "consumer_verifier_version": live_verification["verifier_version"],
        "all_snapshot_bytes_independently_rehashed": True,
        "model_loaded": False,
        "weights_deserialized": False,
        "g4_execution_authorized": False,
        "manifest_mtime_policy": (
            "required_live_package"
            if require_manifest_mtime
            else "not_recoverable_from_git_checkout"
        ),
        "remaining_readiness_blockers": contract["execution_readiness"][
            "remaining_blockers_after_valid_attestation"
        ],
        "claim_boundary": "E1 byte identity and provenance only; no model behavior, neural shortcut, reducibility, resonance, transfer, scaling, or allometry evidence",
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Independently validate a model snapshot byte-attestation package."
    )
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--cache-root", type=Path, required=True)
    parser.add_argument("--package-dir", type=Path, required=True)
    parser.add_argument("--verifier-executable", default="hf")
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
            cache_root=args.cache_root,
            contract=load_json(contract_path),
            contract_path=contract_path,
            repo_root=repo_root,
            verifier_executable=args.verifier_executable,
            require_manifest_mtime=not args.git_reference,
        )
    except (OSError, TypeError, ValueError, json.JSONDecodeError) as error:
        print(
            json.dumps(
                {
                    "schema_version": VALIDATION_SCHEMA_VERSION,
                    "valid": False,
                    "model_loaded": False,
                    "weights_deserialized": False,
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
