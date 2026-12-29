from __future__ import annotations

import argparse
import copy
import importlib.util
import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from system_resonance.neural_shortcut_runner_conformance import (
    PACKAGE_PATHS,
    independently_recompute_cost,
    load_json,
    package_symlinks,
    sha256_file,
    validate_contract,
    validate_package,
)

ROOT = Path(__file__).resolve().parents[1]
PRODUCER_ROOT = ROOT.parent / "neural-geometry"
CONTRACT_PATH = (
    ROOT / "protocols" / "neural-geometry-pythia410m-g4-runner-conformance.v0.1.json"
)
SCHEMA_PATH = ROOT / "schemas" / "neural-shortcut-runner-conformance.v0.1.schema.json"
PRODUCER_MODULE_PATH = (
    PRODUCER_ROOT / "src" / "neural_geometry" / "system_resonance_g4_conformance.py"
)


def load_producer_module():
    spec = importlib.util.spec_from_file_location(
        "neural_geometry_g4_conformance_test_producer", PRODUCER_MODULE_PATH
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("unable to load Neural Geometry conformance producer")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PRODUCER = load_producer_module()


class NeuralShortcutRunnerConformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))

    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.package = Path(self.temporary.name) / "package"

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def build(self) -> None:
        with redirect_stdout(io.StringIO()):
            PRODUCER.build_package(
                argparse.Namespace(
                    repo_root=PRODUCER_ROOT,
                    consumer_repo_root=ROOT,
                    contract=CONTRACT_PATH,
                    output_dir=self.package,
                )
            )

    def validate(self, contract: dict | None = None) -> dict:
        return validate_package(
            package_dir=self.package,
            contract=self.contract if contract is None else contract,
            contract_path=CONTRACT_PATH,
            repo_root=ROOT,
            producer_repo_root=PRODUCER_ROOT,
        )

    def rebind_artifact(self, role: str) -> None:
        path = self.package / PACKAGE_PATHS[role]
        manifest_path = self.package / "package_manifest.json"
        manifest = load_json(manifest_path)
        manifest["artifacts"][role]["sha256"] = sha256_file(path)
        manifest["artifacts"][role]["size_bytes"] = path.stat().st_size
        manifest_path.write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    def test_contract_is_e1_and_keeps_g4_execution_blocked(self) -> None:
        result = validate_contract(
            self.contract,
            contract_path=CONTRACT_PATH,
            repo_root=ROOT,
            producer_repo_root=PRODUCER_ROOT,
        )

        self.assertTrue(result["valid"])
        self.assertTrue(result["bound_cost_policy_valid"])
        self.assertFalse(result["g4_execution_authorized"])

    def test_contract_hash_drift_requires_a_new_version(self) -> None:
        changed_path = Path(self.temporary.name) / "contract.json"
        changed_path.write_text(CONTRACT_PATH.read_text(encoding="utf-8") + "\n")

        with self.assertRaisesRegex(ValueError, "contract hash drifted"):
            validate_contract(
                self.contract,
                contract_path=changed_path,
                repo_root=ROOT,
                producer_repo_root=PRODUCER_ROOT,
            )

    def test_independent_consumer_replays_producer_package(self) -> None:
        self.build()
        result = self.validate()

        self.assertTrue(result["valid"])
        self.assertTrue(result["independent_numeric_replay_passed"])
        self.assertTrue(result["dual_profile_cost_emission_passed"])
        self.assertEqual(result["producer_required_checks_passed"], 13)
        self.assertFalse(result["g4_execution_authorized"])
        self.assertEqual(len(result["remaining_readiness_blockers"]), 6)
        self.assertFalse(result["inspection_scope"]["model_loaded"])
        self.assertFalse(result["inspection_scope"]["primary_or_replication_opened"])

    def test_independent_consumer_rejects_rehashed_numeric_tampering(self) -> None:
        self.build()
        result_path = self.package / PACKAGE_PATHS["runner_result"]
        result = load_json(result_path)
        result["candidate"]["selected_coefficients"][0][0] += 0.1
        result_path.write_text(
            json.dumps(result, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        self.rebind_artifact("runner_result")

        with self.assertRaisesRegex(ValueError, "independent synthetic runner replay"):
            self.validate()

    def test_independent_consumer_rejects_suppressed_cost_profile(self) -> None:
        self.build()
        cost_path = self.package / PACKAGE_PATHS["cost_ledger"]
        cost = load_json(cost_path)
        cost["resource_profiles"].pop(0)
        cost_path.write_text(
            json.dumps(cost, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        self.rebind_artifact("cost_ledger")

        with self.assertRaisesRegex(ValueError, "independent cost-formula replay"):
            self.validate()

    def test_independent_consumer_rejects_neural_payload_marker(self) -> None:
        self.build()
        fixture_path = self.package / PACKAGE_PATHS["fixture"]
        fixture = load_json(fixture_path)
        fixture["rows"][0]["prompt_text"] = "forbidden even in a synthetic package"
        fixture_path.write_text(
            json.dumps(fixture, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        self.rebind_artifact("fixture")

        with self.assertRaisesRegex(ValueError, "payload boundary"):
            self.validate()

    def test_contract_rejects_model_or_primary_authorization(self) -> None:
        for flag in ("model_load_authorized", "primary_evaluation_authorized"):
            changed = copy.deepcopy(self.contract)
            changed["conformance_boundary"][flag] = True
            with self.assertRaisesRegex(ValueError, "synthetic-only boundary"):
                validate_contract(
                    changed,
                    contract_path=CONTRACT_PATH,
                    repo_root=ROOT,
                    producer_repo_root=PRODUCER_ROOT,
                )

    def test_cost_formula_replay_keeps_byproduct_unavailable(self) -> None:
        cost = independently_recompute_cost(self.contract)

        self.assertTrue(cost["both_profiles_reported"])
        self.assertFalse(cost["profiles_blended"])
        self.assertTrue(cost["source_acquisition_cost_unresolved"])
        self.assertFalse(cost["synthetic_costs_claim_bearing"])
        self.assertEqual(
            cost["resource_profiles"][1]["eligibility_status"],
            "unavailable_not_adjudicated",
        )
        self.assertTrue(
            all(
                profile["shortcut_gain"] is None
                for profile in cost["resource_profiles"]
            )
        )

    def test_symlink_is_rejected_before_package_content_read(self) -> None:
        outside = Path(self.temporary.name) / "outside.json"
        outside.write_text('{"secret": true}\n', encoding="utf-8")
        self.package.mkdir()
        (self.package / "package_manifest.json").symlink_to(outside)

        self.assertEqual(package_symlinks(self.package), ["package_manifest.json"])
        with self.assertRaisesRegex(ValueError, "rejected before content read"):
            self.validate()

    def test_schema_is_closed_at_every_object_definition(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

        self.assertFalse(schema["additionalProperties"])
        object_defs = [
            value for value in schema["$defs"].values() if value.get("type") == "object"
        ]
        self.assertGreaterEqual(len(object_defs), 10)
        self.assertTrue(
            all(value.get("additionalProperties") is False for value in object_defs)
        )


if __name__ == "__main__":
    unittest.main()
