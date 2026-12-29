from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import tempfile
import unittest
from pathlib import Path

from system_resonance.neural_model_snapshot_attestation import (
    VERIFICATION_SCHEMA_VERSION,
    independently_inspect_snapshot,
    load_json,
    validate_contract,
    validate_package,
)


ROOT = Path(__file__).resolve().parents[1]
PRODUCER_ROOT = ROOT.parent / "neural-geometry"
CONTRACT_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-model-snapshot-attestation.v0.1.json"
)
SCHEMA_PATH = ROOT / "schemas" / "neural-model-snapshot-attestation.v0.1.schema.json"
PRODUCER_MODULE_PATH = (
    PRODUCER_ROOT
    / "src"
    / "neural_geometry"
    / "system_resonance_model_snapshot_attestation.py"
)


def _load_producer_module():
    spec = importlib.util.spec_from_file_location(
        "neural_geometry_model_snapshot_attestation_test_producer",
        PRODUCER_MODULE_PATH,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Neural Geometry attestation producer")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PRODUCER = _load_producer_module()


class NeuralModelSnapshotAttestationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.contract = load_json(CONTRACT_PATH)
        self.temporary = tempfile.TemporaryDirectory()
        self.temp_root = Path(self.temporary.name)
        self.cache_root = self.temp_root / "cache"
        identity = self.contract["snapshot_identity"]
        self.model_cache = self.cache_root / identity["cache_repo_directory"]
        self.blobs = self.model_cache / "blobs"
        self.snapshot = self.model_cache / "snapshots" / identity["revision"]
        self.blobs.mkdir(parents=True)
        self.snapshot.mkdir(parents=True)
        self.targets: dict[str, Path] = {}
        for index, item in enumerate(identity["exact_files"]):
            relative = item["path"]
            content = f"opaque-test-bytes-{index}-{relative}".encode()
            digest = hashlib.sha256(content).hexdigest()
            blob_id = digest if relative in {"model.safetensors", "pytorch_model.bin"} else hashlib.sha1(content).hexdigest()
            target = self.blobs / blob_id
            target.write_bytes(content)
            os.symlink(Path("../../blobs") / blob_id, self.snapshot / relative)
            self.targets[relative] = target
        self.package_dir = self.temp_root / "package"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def fake_verifier(self, cache_root, contract, executable):
        del cache_root, executable
        identity = contract["snapshot_identity"]
        return {
            "schema_version": VERIFICATION_SCHEMA_VERSION,
            "status": "pass",
            "verifier": "huggingface_hub_cli",
            "verifier_version": "test-double",
            "repo_type": identity["repo_type"],
            "repo_id": identity["repo_id"],
            "revision": identity["revision"],
            "checked_file_count": 8,
            "fail_on_missing_files": True,
            "fail_on_extra_files": True,
            "command_template": "hf cache verify <REPO_ID> --revision <REVISION> --cache-dir <CACHE_ROOT> --fail-on-missing-files --fail-on-extra-files --format json",
            "raw_stdout_sha256": "0" * 64,
            "cache_path_persisted": False,
        }

    def build_package(self) -> None:
        PRODUCER.build_attestation_package(
            repo_root=PRODUCER_ROOT,
            consumer_repo_root=ROOT,
            contract_path=CONTRACT_PATH,
            cache_root=self.cache_root,
            output_dir=self.package_dir,
            verifier=self.fake_verifier,
        )

    def test_contract_is_e1_and_does_not_authorize_g4(self) -> None:
        result = validate_contract(
            self.contract,
            contract_path=CONTRACT_PATH,
            repo_root=ROOT,
        )
        self.assertTrue(result["valid"])
        self.assertEqual(self.contract["evidence_stage_ceiling"], "E1")
        self.assertFalse(self.contract["execution_readiness"]["g4_execution_authorized"])

    def test_schema_closes_every_declared_object_boundary(self) -> None:
        schema = load_json(SCHEMA_PATH)

        def walk(value):
            if isinstance(value, dict):
                if value.get("type") == "object":
                    self.assertIs(
                        value.get("additionalProperties"),
                        False,
                        msg=f"open object schema: {value}",
                    )
                for child in value.values():
                    walk(child)
            elif isinstance(value, list):
                for child in value:
                    walk(child)

        walk(schema)

    def test_producer_and_independent_consumer_rehash_exact_package(self) -> None:
        self.build_package()
        def independent_verifier(cache_root, contract, executable):
            receipt = self.fake_verifier(cache_root, contract, executable)
            receipt["verifier_version"] = "independent-test-double"
            return receipt

        result = validate_package(
            package_dir=self.package_dir,
            cache_root=self.cache_root,
            contract=self.contract,
            contract_path=CONTRACT_PATH,
            repo_root=ROOT,
            verifier=independent_verifier,
        )
        self.assertTrue(result["valid"])
        self.assertEqual(result["exact_file_count"], 8)
        self.assertFalse(result["model_loaded"])
        self.assertFalse(result["g4_execution_authorized"])
        self.assertEqual(result["producer_verifier_version"], "test-double")
        self.assertEqual(result["consumer_verifier_version"], "independent-test-double")

    def test_byte_mutation_is_rejected_by_independent_rehash(self) -> None:
        self.build_package()
        self.targets["config.json"].write_bytes(b"mutated-after-attestation")
        with self.assertRaisesRegex(ValueError, "byte rehash"):
            validate_package(
                package_dir=self.package_dir,
                cache_root=self.cache_root,
                contract=self.contract,
                contract_path=CONTRACT_PATH,
                repo_root=ROOT,
                verifier=self.fake_verifier,
            )

    def test_missing_or_extra_snapshot_entry_is_rejected(self) -> None:
        (self.snapshot / "unexpected.txt").symlink_to(
            Path("../../blobs") / self.targets["README.md"].name
        )
        with self.assertRaisesRegex(ValueError, "roster"):
            independently_inspect_snapshot(self.cache_root, self.contract)

    def test_symlink_escape_is_rejected_before_hashing(self) -> None:
        escaped = self.temp_root / "escaped.bin"
        escaped.write_bytes(b"outside")
        link = self.snapshot / "config.json"
        link.unlink()
        link.symlink_to(escaped)
        with self.assertRaisesRegex(ValueError, "symlink escape"):
            independently_inspect_snapshot(self.cache_root, self.contract)

    def test_official_verifier_failure_prevents_package_publication(self) -> None:
        def failing_verifier(cache_root, contract, executable):
            del cache_root, contract, executable
            raise ValueError("official verifier rejected cache")

        with self.assertRaisesRegex(ValueError, "official verifier"):
            PRODUCER.build_attestation_package(
                repo_root=PRODUCER_ROOT,
                consumer_repo_root=ROOT,
                contract_path=CONTRACT_PATH,
                cache_root=self.cache_root,
                output_dir=self.package_dir,
                verifier=failing_verifier,
            )
        self.assertFalse(self.package_dir.exists())

    def test_contract_drift_is_rejected(self) -> None:
        changed = copy.deepcopy(self.contract)
        changed["attestation_boundary"]["model_load_authorized"] = True
        changed_path = self.temp_root / "changed-contract.json"
        changed_path.write_text(json.dumps(changed), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "contract hash drifted"):
            validate_contract(changed, contract_path=changed_path, repo_root=ROOT)


if __name__ == "__main__":
    unittest.main()
