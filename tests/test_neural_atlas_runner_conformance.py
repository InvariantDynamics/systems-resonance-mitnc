from __future__ import annotations

import ast
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from system_resonance.neural_atlas_runner_conformance import (
    CONSUMER_CHECK_IDS,
    EXPECTED_CONTRACT_SHA256,
    PACKAGE_PATHS,
    PRODUCER_CHECK_IDS,
    PRODUCER_REVISION,
    package_symlinks,
    validate_contract,
    validate_package,
)
from system_resonance.neural_g4_execution import load_json, sha256_file


ROOT = Path(__file__).resolve().parents[1]
PRODUCER_ROOT = ROOT.parent / "neural-geometry"
CONTRACT_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-g5-runner-conformance.v0.1.json"
)
SCHEMA_PATH = (
    ROOT
    / "schemas"
    / "neural-localization-runner-conformance.v0.1.schema.json"
)
REFERENCE_PACKAGE = (
    ROOT
    / "artifacts"
    / "reference"
    / "neural-geometry-pythia410m-g5-runner-conformance-package.v0.1"
)
REFERENCE_RECEIPT = (
    ROOT
    / "artifacts"
    / "reference"
    / "neural-geometry-pythia410m-g5-runner-conformance.v0.1.json"
)


def _rehash(package: Path, role: str) -> None:
    artifact_path = package / PACKAGE_PATHS[role]
    manifest_path = package / "package_manifest.json"
    manifest = load_json(manifest_path)
    manifest["artifacts"][role]["sha256"] = sha256_file(artifact_path)
    manifest["artifacts"][role]["size_bytes"] = artifact_path.stat().st_size
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


class NeuralAtlasRunnerConformanceTests(unittest.TestCase):
    def _validate(self, package: Path) -> dict:
        return validate_package(
            package_dir=package,
            contract=load_json(CONTRACT_PATH),
            contract_path=CONTRACT_PATH,
            repo_root=ROOT,
            producer_repo_root=PRODUCER_ROOT,
            require_manifest_mtime=False,
        )

    def _copy_reference(self, root: Path) -> Path:
        target = root / "package"
        shutil.copytree(REFERENCE_PACKAGE, target)
        return target

    def test_contract_binds_merged_producer_and_keeps_execution_false(self) -> None:
        summary = validate_contract(
            load_json(CONTRACT_PATH),
            contract_path=CONTRACT_PATH,
            repo_root=ROOT,
            producer_repo_root=PRODUCER_ROOT,
        )

        self.assertTrue(summary["valid"])
        self.assertEqual(summary["contract_sha256"], EXPECTED_CONTRACT_SHA256)
        self.assertEqual(summary["producer_source_revision"], PRODUCER_REVISION)
        self.assertFalse(summary["g5_scientific_execution_authorized"])
        self.assertEqual(len(summary["assignment_lock"]["assignments"]), 34)

        reachable = subprocess.run(
            ["git", "merge-base", "--is-ancestor", PRODUCER_REVISION, "origin/main"],
            cwd=PRODUCER_ROOT,
            check=False,
        )
        self.assertEqual(reachable.returncode, 0)

    def test_reference_package_passes_full_independent_replay(self) -> None:
        result = self._validate(REFERENCE_PACKAGE)

        self.assertTrue(result["valid"])
        self.assertEqual(result["cell_count"], 9)
        self.assertEqual(result["record_count"], 270)
        self.assertEqual(
            result["producer_required_checks_passed"], len(PRODUCER_CHECK_IDS)
        )
        self.assertEqual(
            result["independent_consumer_checks_passed"], len(CONSUMER_CHECK_IDS)
        )
        self.assertFalse(result["model_loaded"])
        self.assertFalse(result["scientific_gate_evaluated"])
        self.assertFalse(result["replication_opened"])
        self.assertFalse(result["g5_scientific_execution_authorized"])

    def test_reference_receipt_binds_contract_schema_package_and_false_authority(self) -> None:
        receipt = load_json(REFERENCE_RECEIPT)
        bindings = receipt["bindings"]

        self.assertEqual(bindings["contract"]["sha256"], sha256_file(CONTRACT_PATH))
        self.assertEqual(bindings["schema"]["sha256"], sha256_file(SCHEMA_PATH))
        self.assertEqual(
            bindings["reference_package"]["manifest_sha256"],
            sha256_file(REFERENCE_PACKAGE / "package_manifest.json"),
        )
        self.assertEqual(
            bindings["reference_package"]["total_file_bytes"],
            sum(path.stat().st_size for path in REFERENCE_PACKAGE.rglob("*") if path.is_file()),
        )
        self.assertEqual(bindings["producer_revision"], PRODUCER_REVISION)
        self.assertFalse(receipt["stop_condition"]["model_load_authorized"])
        self.assertFalse(receipt["stop_condition"]["localization_measurement_authorized"])
        self.assertFalse(receipt["stop_condition"]["replication_authorized"])

    def test_rehashed_fixture_tampering_fails_deterministic_reconstruction(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            package = self._copy_reference(Path(raw))
            fixture_path = package / PACKAGE_PATHS["fixture"]
            fixture = load_json(fixture_path)
            fixture["records"][0]["input_vector"][0] += 0.25
            fixture_path.write_text(
                json.dumps(fixture, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            _rehash(package, "fixture")

            with self.assertRaisesRegex(ValueError, "deterministic fixture"):
                self._validate(package)

    def test_rehashed_result_tampering_fails_independent_replay(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            package = self._copy_reference(Path(raw))
            result_path = package / PACKAGE_PATHS["cell_results"]
            result = load_json(result_path)
            result["cell_results"][0]["candidate_error"]["macro_error"] += 0.25
            result_path.write_text(
                json.dumps(result, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            _rehash(package, "cell_results")

            with self.assertRaisesRegex(ValueError, "fixed-map result replay"):
                self._validate(package)

    def test_rehashed_cost_tampering_fails_independent_replay(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            package = self._copy_reference(Path(raw))
            cost_path = package / PACKAGE_PATHS["cost_ledger"]
            cost = load_json(cost_path)
            cost["cell_profiles"][0]["baseline_flop_estimate"] += 0.25
            cost_path.write_text(
                json.dumps(cost, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            _rehash(package, "cost_ledger")

            with self.assertRaisesRegex(ValueError, "cell-cost replay"):
                self._validate(package)

    def test_rehashed_provenance_cannot_change_bound_producer_commit(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            package = self._copy_reference(Path(raw))
            provenance_path = package / PACKAGE_PATHS["provenance"]
            provenance = load_json(provenance_path)
            provenance["producer_commit"] = "0" * 40
            provenance_path.write_text(
                json.dumps(provenance, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            _rehash(package, "provenance")

            with self.assertRaisesRegex(ValueError, "provenance boundary"):
                self._validate(package)

    def test_extra_files_and_symlinks_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            package = self._copy_reference(Path(raw))
            extra = package / "extra.json"
            extra.write_text("{}\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "file set is not exact"):
                self._validate(package)

        with tempfile.TemporaryDirectory() as raw:
            package = self._copy_reference(Path(raw))
            link = package / "manifest-link"
            link.symlink_to(package / "package_manifest.json")
            self.assertEqual(package_symlinks(package), ["manifest-link"])
            with self.assertRaisesRegex(ValueError, "contains symlinks"):
                self._validate(package)

    def test_schema_closes_every_declared_object(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

        def visit(value: object) -> None:
            if isinstance(value, dict):
                if value.get("type") == "object":
                    self.assertIs(
                        value.get("additionalProperties"),
                        False,
                        msg=f"open object schema: {value.get('title', value)}",
                    )
                for child in value.values():
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)

        visit(schema)
        self.assertEqual(
            schema["properties"]["contract_id"]["const"],
            "pythia410m-g5-fixed-map-localization-runner-conformance.v0.1",
        )

    def test_consumer_source_never_imports_neural_geometry_or_model_runtime(self) -> None:
        source = (
            ROOT / "src/system_resonance/neural_atlas_runner_conformance.py"
        ).read_text(encoding="utf-8")
        tree = ast.parse(source)
        imported_modules = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        } | {
            node.module or ""
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        }

        self.assertFalse(any(name.startswith("neural_geometry") for name in imported_modules))
        self.assertNotIn("torch", imported_modules)
        self.assertNotIn("transformers", imported_modules)
        self.assertNotIn("from_pretrained", source)


if __name__ == "__main__":
    unittest.main()
