from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import pytest

from system_resonance.neural_g5_v04 import EXPECTED_CELL_IDS
from system_resonance.neural_g5_v04_execution import (
    CONSUMER_REQUIRED_CHECK_IDS,
    EXECUTION_V04_PROTOCOL_ID,
    PACKAGE_ARTIFACT_PATHS,
    PREFLIGHT_RECEIPT_SCHEMA,
    RETIRED_CHECK_IDS,
    build_g5_v04_consumer_preflight_receipt,
    main,
    validate_g5_v04_consumer_preflight_receipt,
    validate_g5_v04_execution_consumer_protocol,
    validate_g5_v04_scientific_package,
    _load_opened_group_ids,
    _sha256_file,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    REPO_ROOT
    / "protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.4.json"
)


def _load_protocol() -> dict:
    return json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))


def _load_design() -> dict:
    return json.loads(
        (
            REPO_ROOT
            / "protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.4.json"
        ).read_text(encoding="utf-8")
    )


def _opened_group_ids() -> list[str]:
    return _load_opened_group_ids(REPO_ROOT, _load_design())


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def _build_records(group_ids: list[str]) -> list[dict]:
    records: list[dict] = []
    for cell_id in EXPECTED_CELL_IDS:
        for group_id in group_ids:
            records.append(
                {
                    "schema_version": "sno.system_resonance_g5_cell_group_record.v0.1",
                    "cell_id": cell_id,
                    "group_id": group_id,
                    "role": "primary_evaluation",
                    "source_token_position": "final_token",
                    "direct_replay_fidelity_passed": True,
                    "direct_replay_vector_max_absolute_error": 0.0,
                    "candidate": {"nrmse": 0.4},
                    "controls": {
                        "layer_persistence": 0.64,
                        "training_mean": 1.07,
                        "flat_feature_ablation": 1.28,
                        "target_permutation": 0.81,
                    },
                }
            )
    return records


def _build_package(package_dir: Path, *, mutate=None) -> Path:
    protocol = _load_protocol()
    group_ids = _opened_group_ids()
    records = _build_records(group_ids)
    cell_results = {
        "schema_version": "sno.system_resonance_g5_cell_results.v0.1",
        "every_cell_reported": True,
        "cell_results": [
            {
                "cell_id": cell_id,
                "candidate": {"macro_nrmse": 0.42},
                "controls": {
                    "layer_persistence": 0.64,
                    "training_mean": 1.07,
                    "flat_feature_ablation": 1.28,
                    "target_permutation": 0.81,
                },
            }
            for cell_id in EXPECTED_CELL_IDS
        ],
    }
    cost_ledger = {
        "schema_version": "sno.system_resonance_g5_cell_cost_ledger.v0.1",
        "cell_count": 9,
        "cells": [],
    }
    checks = {
        "schema_version": "sno.system_resonance_g5_scientific_checks.v0.1",
        "required_check_ids": list(CONSUMER_REQUIRED_CHECK_IDS),
        "checks": [
            {"check_id": check_id, "status": "pass"}
            for check_id in CONSUMER_REQUIRED_CHECK_IDS
        ],
        "all_required_checks_passed": True,
        "scientific_gate_evaluated": True,
        "replication_opened": False,
    }
    measurement_lock = {
        "schema_version": "sno.system_resonance_g5_measurement_lock.v0.1",
        "locked_before_model_load": True,
        "replication_authorized": False,
        "g4_map_refit": False,
    }
    provenance = {
        "schema_version": "sno.system_resonance_g5_provenance.v0.1",
        "one_shot_run_id": "pythia410m-g5-localization-20261224-v0.4",
        "protocol_sha256": "a" * 64,
        "consumer_binding_sha256": _sha256_file(PROTOCOL_PATH),
        "preflight_receipt_sha256": "b" * 64,
        "producer_commit": "215f786b1f8049b3750e499a289161492c4514f7",
        "consumer_commit": "0" * 40,
        "scientific_execution_authorized": True,
        "replication_opened": False,
        "g4_map_refit": False,
    }
    telemetry = {
        "schema_version": "sno.system_resonance_g5_scientific_telemetry.v0.1",
        "causal_lm_logits_materialized": False,
        "raw_prompts_logits_or_hidden_states_persisted": False,
        "replication_group_count_opened": 0,
    }

    payloads = {
        "execution/measurement_lock.json": measurement_lock,
        "results/cell_results.json": cell_results,
        "cost/cell_cost_ledger.json": cost_ledger,
        "conformance/checks.json": checks,
        "provenance/provenance.json": provenance,
        "operations/telemetry.json": telemetry,
    }
    if mutate:
        mutate(records, payloads)

    _write_jsonl(package_dir / "records/cell_group_records.jsonl", records)
    for rel_path, payload in payloads.items():
        _write_json(package_dir / rel_path, payload)

    artifacts = {}
    for rel_path in PACKAGE_ARTIFACT_PATHS:
        file_path = package_dir / rel_path
        artifacts[rel_path] = {
            "sha256": hashlib.sha256(file_path.read_bytes()).hexdigest(),
            "size_bytes": file_path.stat().st_size,
        }
    manifest = {
        "schema_version": "sno.system_resonance_g5_scientific_manifest.v0.1",
        "package_schema_version": "sno.system_resonance_g5_scientific_package.v0.1",
        "package_id": "g5-v04-consumer-test-package",
        "protocol_id": EXECUTION_V04_PROTOCOL_ID,
        "protocol_sha256": "a" * 64,
        "one_shot_run_id": "pythia410m-g5-localization-20261224-v0.4",
        "record_count": 234,
        "cell_count": 9,
        "complete": True,
        "atomic_publish": True,
        "manifest_written_last": True,
        "authorization_consumed": True,
        "replication_opened": False,
        "retry_under_same_protocol_authorized": False,
        "evidence_stage": "E2",
        "claims_not_supported": protocol["claims_not_supported"],
        "artifacts": artifacts,
    }
    _write_json(package_dir / "package_manifest.json", manifest)
    return package_dir


def test_execution_consumer_protocol_validates_fail_closed() -> None:
    report = validate_g5_v04_execution_consumer_protocol(_load_protocol(), repo_root=REPO_ROOT)
    assert report["valid"] is True
    assert report["protocol_id"] == EXECUTION_V04_PROTOCOL_ID
    assert report["status"] == (
        "valid_but_blocked_pending_producer_reconciliation_and_owner_one_shot_authorization"
    )
    assert report["opened_group_count"] == 26
    assert report["measurement_cell_count"] == 9
    assert report["observation_count"] == 234
    assert report["sealed_replication_group_count"] == 4
    assert report["producer_files_verified"] is False
    assert report["producer_git_ancestry_verified"] is False
    assert report["required_check_id_count"] == 16
    assert report["reconciliation_item_ids"] == [
        "authorization-arming",
        "design-protocol-identity",
        "record-roster-v04",
        "retired-readiness-predecessor",
    ]
    assert report["design_revalidation"]["valid"] is True
    assert report["design_revalidation"]["status"] == (
        "valid_but_blocked_pending_one_shot_authorization"
    )
    assert report["execution_authorized"] is False


def test_execution_consumer_protocol_rejection_paths() -> None:
    base = _load_protocol()

    self_auth = copy.deepcopy(base)
    self_auth["authorization"]["execution_authorized"] = True
    with pytest.raises(ValueError, match="keep all authorization flags set to false"):
        validate_g5_v04_execution_consumer_protocol(self_auth, repo_root=REPO_ROOT)

    armed_top_level = copy.deepcopy(base)
    armed_top_level["execution_authorized"] = True
    with pytest.raises(ValueError, match="keep execution_authorized false"):
        validate_g5_v04_execution_consumer_protocol(armed_top_level, repo_root=REPO_ROOT)

    retired_bound = copy.deepcopy(base)
    retired_bound["model_binding"]["legacy_readiness"] = (
        "pythia410m-g5-fixed-map-localization-execution-preflight.v0.3"
    )
    with pytest.raises(ValueError, match="retired v0.2/v0.3 identifiers"):
        validate_g5_v04_execution_consumer_protocol(retired_bound, repo_root=REPO_ROOT)

    bad_design_hash = copy.deepcopy(base)
    bad_design_hash["predecessor_bindings"]["design_preregistration"]["file_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="design preregistration file_sha256 mismatch"):
        validate_g5_v04_execution_consumer_protocol(bad_design_hash, repo_root=REPO_ROOT)

    missing_reconciliation = copy.deepcopy(base)
    missing_reconciliation["producer_reconciliation"]["items"] = [
        item
        for item in missing_reconciliation["producer_reconciliation"]["items"]
        if item["item_id"] != "record-roster-v04"
    ]
    with pytest.raises(ValueError, match="reconciliation item set drifted"):
        validate_g5_v04_execution_consumer_protocol(missing_reconciliation, repo_root=REPO_ROOT)

    retired_checks = copy.deepcopy(base)
    retired_checks["package_contract"]["required_check_ids_v04"] = [
        RETIRED_CHECK_IDS[0] if check_id == "opened-twentysix-group-roster" else check_id
        for check_id in retired_checks["package_contract"]["required_check_ids_v04"]
    ]
    with pytest.raises(ValueError, match="package contract drifted"):
        validate_g5_v04_execution_consumer_protocol(retired_checks, repo_root=REPO_ROOT)

    roster_drift = copy.deepcopy(base)
    roster_drift["frozen_measurement"]["observation_count"] = 270
    with pytest.raises(ValueError, match="frozen measurement roster drifted"):
        validate_g5_v04_execution_consumer_protocol(roster_drift, repo_root=REPO_ROOT)


def test_producer_digest_verification_with_fixture_checkout(tmp_path: Path) -> None:
    protocol = copy.deepcopy(_load_protocol())
    producer_root = tmp_path / "producer"
    files = {
        "src/neural_geometry/system_resonance_g5_execution.py": b"fake producer entrypoint\n",
        "tests/test_system_resonance_g5_execution.py": b"fake producer tests\n",
    }
    digests = {}
    for rel_path, content in files.items():
        file_path = producer_root / rel_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_bytes(content)
        digests[rel_path] = hashlib.sha256(content).hexdigest()
    protocol["source_bindings"]["producer"]["roles"]["g5_scientific_execution_entrypoint"][
        "file_sha256"
    ] = digests["src/neural_geometry/system_resonance_g5_execution.py"]
    protocol["source_bindings"]["producer"]["roles"]["g5_entrypoint_tests"][
        "file_sha256"
    ] = digests["tests/test_system_resonance_g5_execution.py"]

    report = validate_g5_v04_execution_consumer_protocol(
        protocol, repo_root=REPO_ROOT, producer_repo_root=producer_root
    )
    assert report["producer_files_verified"] is True
    assert report["producer_git_ancestry_verified"] is False

    (producer_root / "tests/test_system_resonance_g5_execution.py").write_bytes(b"tampered\n")
    with pytest.raises(ValueError, match="producer file digest drifted"):
        validate_g5_v04_execution_consumer_protocol(
            protocol, repo_root=REPO_ROOT, producer_repo_root=producer_root
        )


def test_consumer_preflight_receipt_round_trip_and_rejections(tmp_path: Path) -> None:
    protocol = _load_protocol()
    package_dir = tmp_path / "package"
    attempt = tmp_path / "attempt.json"
    failure = tmp_path / "failure.json"
    receipt = build_g5_v04_consumer_preflight_receipt(
        protocol,
        repo_root=REPO_ROOT,
        package_dir=package_dir,
        attempt_receipt=attempt,
        failure_receipt=failure,
        protocol_path=PROTOCOL_PATH,
    )
    assert receipt["schema_version"] == PREFLIGHT_RECEIPT_SCHEMA
    assert receipt["execution_ready"] is False
    assert receipt["scientific_execution_authorized"] is False
    assert receipt["producer_files_verified"] is False

    report = validate_g5_v04_consumer_preflight_receipt(receipt, protocol=protocol)
    assert report["valid"] is True
    assert report["receipt_sha256"] == receipt["receipt_sha256"]

    self_auth = copy.deepcopy(receipt)
    self_auth["scientific_execution_authorized"] = True
    with pytest.raises(ValueError, match="preflight receipt is invalid"):
        validate_g5_v04_consumer_preflight_receipt(self_auth, protocol=protocol)

    tampered = copy.deepcopy(receipt)
    tampered["package_dir"] = str(tmp_path / "other")
    with pytest.raises(ValueError, match="receipt hash drifted"):
        validate_g5_v04_consumer_preflight_receipt(tampered, protocol=protocol)

    relative = copy.deepcopy(receipt)
    relative["attempt_receipt"] = "attempt.json"
    with pytest.raises(ValueError, match="receipt hash drifted|attempt_receipt is invalid"):
        validate_g5_v04_consumer_preflight_receipt(relative, protocol=protocol)

    package_dir.mkdir(parents=True)
    with pytest.raises(ValueError, match="must be absent before execution"):
        build_g5_v04_consumer_preflight_receipt(
            protocol,
            repo_root=REPO_ROOT,
            package_dir=package_dir,
            attempt_receipt=tmp_path / "a2.json",
            failure_receipt=tmp_path / "f2.json",
            protocol_path=PROTOCOL_PATH,
        )


def test_scientific_package_structural_replay_accepts_well_formed(tmp_path: Path) -> None:
    package_dir = _build_package(tmp_path / "package")
    report = validate_g5_v04_scientific_package(
        package_dir, protocol=_load_protocol(), repo_root=REPO_ROOT
    )
    assert report["valid"] is True
    assert report["record_count"] == 234
    assert report["group_count"] == 26
    assert report["cell_count"] == 9
    assert report["replication_opened"] is False
    assert report["metric_replay"] == "deferred_to_reconciled_producer_replay_validator"


def test_scientific_package_rejection_paths(tmp_path: Path) -> None:
    protocol = _load_protocol()

    def build_with(mutate) -> Path:
        return _build_package(tmp_path / "pkg", mutate=mutate)

    def reject(mutate, match: str) -> None:
        for stale in tmp_path.glob("pkg"):
            import shutil

            shutil.rmtree(stale)
        package_dir = build_with(mutate)
        with pytest.raises(ValueError, match=match):
            validate_g5_v04_scientific_package(package_dir, protocol=protocol, repo_root=REPO_ROOT)

    reject(
        lambda records, payloads: records.pop(),
        "exactly 234 records",
    )
    reject(
        lambda records, payloads: records[0].update({"prompt_text": "Monday"}),
        "forbidden raw payload",
    )
    reject(
        lambda records, payloads: records[0].update({"role": "replication"}),
        "sealed replication",
    )
    reject(
        lambda records, payloads: payloads["conformance/checks.json"]["checks"].append(
            {"check_id": "opened-thirty-group-roster", "status": "pass"}
        ),
        "retired v0.3 roster checks",
    )
    reject(
        lambda records, payloads: payloads["conformance/checks.json"]["checks"][6].update(
            {"status": "fail"}
        ),
        "must all pass",
    )
    reject(
        lambda records, payloads: payloads["provenance/provenance.json"].update(
            {"protocol_sha256": _sha256_file(PROTOCOL_PATH)}
        ),
        "blocked consumer binding",
    )
    reject(
        lambda records, payloads: payloads["provenance/provenance.json"].update(
            {"consumer_binding_sha256": "0" * 64}
        ),
        "reference this consumer binding",
    )
    reject(
        lambda records, payloads: payloads["provenance/provenance.json"].update(
            {"g4_map_refit": True}
        ),
        "must not refit",
    )
    reject(
        lambda records, payloads: payloads["operations/telemetry.json"].update(
            {"replication_group_count_opened": 1}
        ),
        "telemetry boundary drifted",
    )


def test_scientific_package_manifest_rejections(tmp_path: Path) -> None:
    protocol = _load_protocol()

    package_dir = _build_package(tmp_path / "pkg270")
    manifest_path = package_dir / "package_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["record_count"] = 270
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with pytest.raises(ValueError, match="manifest boundary drifted"):
        validate_g5_v04_scientific_package(package_dir, protocol=protocol, repo_root=REPO_ROOT)

    package_dir = _build_package(tmp_path / "pkg_tampered")
    records_path = package_dir / "records/cell_group_records.jsonl"
    rows = [json.loads(line) for line in records_path.read_text(encoding="utf-8").splitlines()]
    rows[0]["candidate"]["nrmse"] = 0.41
    records_path.write_text(
        "".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="artifact binding failed"):
        validate_g5_v04_scientific_package(package_dir, protocol=protocol, repo_root=REPO_ROOT)


def test_cli_validate_protocol(capsys) -> None:  # type: ignore[no-untyped-def]
    rc = main(["--repo-root", str(REPO_ROOT)])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["valid"] is True
    assert out["execution_authorized"] is False
    assert out["status"].startswith("valid_but_blocked")
