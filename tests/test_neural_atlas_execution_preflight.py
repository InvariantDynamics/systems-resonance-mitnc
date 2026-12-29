from __future__ import annotations

import copy
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from system_resonance.neural_atlas_execution_preflight import (
    EXPECTED_BLOCKERS,
    EXPECTED_TOP_LEVEL_KEYS,
    _verify_repo_source_binding,
    build_preflight,
    load_json,
    validate_protocol_structure,
    write_json_atomic_new,
)


ROOT = Path(__file__).resolve().parents[1]
PRODUCER_ROOT = ROOT.parent / "neural-geometry"
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-g5-fixed-map-localization-execution-preflight.v0.3.json"
)


class NeuralAtlasExecutionPreflightTests(unittest.TestCase):
    def test_protocol_is_closed_non_authorizing_e1_readiness_evidence(self) -> None:
        protocol = load_json(PROTOCOL_PATH)
        validate_protocol_structure(protocol)
        self.assertEqual(set(protocol), EXPECTED_TOP_LEVEL_KEYS)
        self.assertEqual(protocol["evidence_stage_ceiling"], "E1")
        self.assertFalse(protocol["readiness_policy"]["execution_ready"])
        self.assertEqual(
            protocol["readiness_policy"]["current_blockers"], EXPECTED_BLOCKERS
        )
        self.assertTrue(
            all(
                value is False
                for key, value in protocol["authorization"].items()
                if key != "new_protocol_version_required_for_authorization"
            )
        )

    def test_schema_closes_every_declared_object(self) -> None:
        schema = load_json(
            ROOT
            / "schemas"
            / "neural-reducibility-localization-execution-preflight.v0.3.schema.json"
        )
        self.assertEqual(set(schema["required"]), EXPECTED_TOP_LEVEL_KEYS)

        def visit(value: object) -> None:
            if isinstance(value, dict):
                if value.get("type") == "object":
                    self.assertIs(value.get("additionalProperties"), False)
                for child in value.values():
                    visit(child)
            elif isinstance(value, list):
                for child in value:
                    visit(child)

        visit(schema)

    def test_full_preflight_validates_but_remains_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            receipt = build_preflight(
                protocol_path=PROTOCOL_PATH,
                consumer_repo_root=ROOT,
                producer_repo_root=PRODUCER_ROOT,
                lab_root=Path(directory),
            )
        self.assertTrue(receipt["valid"])
        self.assertEqual(receipt["status"], "valid_but_blocked")
        self.assertFalse(receipt["execution_ready"])
        self.assertFalse(receipt["scientific_execution_authorized"])
        self.assertEqual(receipt["current_blockers"], EXPECTED_BLOCKERS)
        self.assertEqual(receipt["frozen_design"]["cell_count"], 9)
        self.assertEqual(receipt["frozen_design"]["opened_group_count"], 30)
        self.assertEqual(receipt["frozen_design"]["observation_count"], 270)
        self.assertEqual(receipt["runner_conformance"]["producer_checks_passed"], 13)
        self.assertEqual(
            receipt["runner_conformance"]["independent_consumer_checks_passed"],
            15,
        )
        self.assertFalse(receipt["model_attestation"]["current_cache_bytes_accessed"])
        self.assertFalse(receipt["model_loaded"])
        self.assertFalse(receipt["neural_records_generated"])
        self.assertFalse(receipt["scientific_gate_evaluated"])
        self.assertFalse(receipt["replication_opened"])
        self.assertFalse(receipt["scaling_or_allometry_evaluated"])

    def test_pretending_execution_is_ready_fails_closed(self) -> None:
        protocol = load_json(PROTOCOL_PATH)
        changed = copy.deepcopy(protocol)
        changed["readiness_policy"]["execution_ready"] = True
        with self.assertRaisesRegex(ValueError, "readiness policy drifted"):
            validate_protocol_structure(changed)

    def test_any_execution_authorization_fails_closed(self) -> None:
        protocol = load_json(PROTOCOL_PATH)
        for flag in (
            "execution_authorized",
            "model_load_authorized",
            "record_generation_authorized",
            "localization_measurement_authorized",
            "replication_authorized",
        ):
            with self.subTest(flag=flag):
                changed = copy.deepcopy(protocol)
                changed["authorization"][flag] = True
                with self.assertRaisesRegex(ValueError, "authorizations must remain false"):
                    validate_protocol_structure(changed)

    def test_refit_or_all_cells_gate_drift_fails_closed(self) -> None:
        protocol = load_json(PROTOCOL_PATH)
        for field in (
            "refit_reselection_or_renormalization_permitted",
            "all_cells_must_pass",
            "empirical_scaling_or_allometry_evaluated",
        ):
            with self.subTest(field=field):
                changed = copy.deepcopy(protocol)
                changed["frozen_measurement"][field] = True
                with self.assertRaisesRegex(ValueError, "measurement design drifted"):
                    validate_protocol_structure(changed)

    def test_producer_source_hash_drift_fails_immutable_revision_check(self) -> None:
        protocol = load_json(PROTOCOL_PATH)
        binding = copy.deepcopy(protocol["source_bindings"]["producer"])
        binding["source_files"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "merged source hash drifted"):
            _verify_repo_source_binding(
                binding,
                repo_root=PRODUCER_ROOT,
                label="producer",
            )

    def test_existing_prospective_target_fails_before_any_model_access(self) -> None:
        protocol = load_json(PROTOCOL_PATH)
        relative = protocol["prospective_execution"]["lab_relative_package_path"]
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / relative
            target.mkdir(parents=True)
            with self.assertRaisesRegex(ValueError, "prospective package already exists"):
                build_preflight(
                    protocol_path=PROTOCOL_PATH,
                    consumer_repo_root=ROOT,
                    producer_repo_root=PRODUCER_ROOT,
                    lab_root=Path(directory),
                )

    def test_receipt_is_atomic_and_no_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "receipt.json"
            write_json_atomic_new(path, {"valid": True})
            self.assertEqual(json.loads(path.read_text()), {"valid": True})
            with self.assertRaises(FileExistsError):
                write_json_atomic_new(path, {"valid": False})

    def test_bound_consumer_never_imports_model_runtime(self) -> None:
        protocol = load_json(PROTOCOL_PATH)
        commit = protocol["source_bindings"]["consumer"]["merged_commit"]
        source = subprocess.run(
            [
                "git",
                "show",
                f"{commit}:src/system_resonance/neural_atlas_runner_conformance.py",
            ],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertNotIn("import torch", source)
        self.assertNotIn("import transformers", source)
        self.assertNotIn("from neural_geometry", source)


if __name__ == "__main__":
    unittest.main()
