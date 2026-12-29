from __future__ import annotations

import copy
import json
from pathlib import Path
import unittest

import numpy as np

from system_resonance.neural_g4_execution import (
    independently_analyze,
    independently_build_cost,
    load_json,
    numerically_equivalent_analysis,
    sha256_file,
    validate_execution_package,
    validate_protocol_structure,
)


def _records() -> list[dict[str, object]]:
    rng = np.random.default_rng(20260801)
    inputs = rng.standard_normal((30, 4))
    coefficient = np.array(
        [
            [0.8, -0.2, 0.4, 0.1],
            [-0.3, 0.7, 0.2, -0.5],
            [0.5, 0.1, -0.6, 0.3],
            [0.2, -0.4, 0.3, 0.9],
        ]
    )
    targets = np.array([0.15, -0.25, 0.35, 0.05]) + inputs @ coefficient
    flat = np.random.default_rng(20260802).standard_normal((30, 4))
    roles = ["shortcut_training"] * 15 + ["shortcut_calibration"] * 9 + ["primary_evaluation"] * 6
    return [
        {
            "role": role,
            "input_vector": inputs[index].tolist(),
            "target_vector": targets[index].tolist(),
            "direct_replay_vector_max_absolute_error": 0.0,
            "flat_feature_vector": flat[index].tolist(),
            "baseline_total_flops": 19_046_006_784,
            "shortcut_frame_flops": 7_168,
        }
        for index, role in enumerate(roles)
    ]


def _protocol() -> dict[str, object]:
    return {
        "schema_version": "neural-shortcut-trial-execution.v0.3",
        "protocol_id": "pythia410m-g4-affine-ridge-shortcut-trial.v0.3",
        "contract_status": "one_shot_primary_execution_authorized",
        "evidence_stage": "E1",
        "evidence_stage_ceiling": "E2",
        "authorization": {
            "authorized_by": "Zac Nickens",
            "one_shot_run_id": "pythia410m-g4-primary-fixture",
            "execution_authorized": True,
            "model_load_authorized": True,
            "data_generation_authorized": True,
            "shortcut_training_authorized": True,
            "primary_evaluation_authorized": True,
            "explicit_one_shot_primary_authorization": True,
            "authorization_consumed_on_model_load_attempt": True,
            "replication_authorized": False,
            "retry_under_same_protocol_authorized": False,
        },
        "frozen_design": {
            "roster_group_count": 34,
            "generated_group_count": 30,
            "primary_group_count": 6,
            "replication_group_count": 4,
            "replication_opened": False,
            "penalty_grid": [0.000001, 0.0001, 0.01, 1.0, 100.0],
            "primary_tolerance": 0.5,
            "minimum_primary_groups_within_tolerance": 5,
            "target_permutation_seed": 73021,
        },
        "resource_profile_binding": {
            "cold_start_query_count": 60,
            "byproduct_profile_status": "unavailable_g4_requested_generation",
            "both_profiles_must_be_reported": True,
            "profile_blending_forbidden": True,
        },
    }


class NeuralG4ExecutionTests(unittest.TestCase):
    def test_independent_affine_replay_and_cost_profiles(self) -> None:
        records = _records()
        result = independently_analyze(records)
        cost = independently_build_cost(records, result)
        self.assertIs(result["primary_gate"]["predictive_shortcut_passed"], True)
        self.assertIs(cost["cold_start_profile_passed"], True)
        self.assertIs(cost["byproduct_profile_available"], False)

    def test_protocol_forbids_replication_and_retry(self) -> None:
        protocol = _protocol()
        validate_protocol_structure(protocol)
        changed = copy.deepcopy(protocol)
        changed["authorization"]["replication_authorized"] = True  # type: ignore[index]
        with self.assertRaisesRegex(ValueError, "forbidden"):
            validate_protocol_structure(changed)

    def test_execution_schema_is_closed_at_every_object_definition(self) -> None:
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schemas/neural-shortcut-trial-execution.v0.3.schema.json").read_text()
        )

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

    def test_v03_protocol_binds_merged_sources_and_frozen_predecessors(self) -> None:
        root = Path(__file__).resolve().parents[1]
        protocol_path = root / "protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.3.json"
        protocol = load_json(protocol_path)
        validate_protocol_structure(protocol)
        schema = load_json(
            root / "schemas/neural-shortcut-trial-execution.v0.3.schema.json"
        )
        self.assertEqual(set(protocol), set(schema["required"]))
        self.assertEqual(
            protocol["source_bindings"]["producer"]["merged_commit"],
            "9339a31c012e8f34692290c00570efdaf54591c5",
        )
        self.assertEqual(
            protocol["source_bindings"]["consumer"]["merged_commit"],
            "f423a90fc45bfdac283ed91c1fd947bc885e900e",
        )
        for binding in protocol["predecessor_bindings"].values():
            self.assertEqual(sha256_file(root / binding["path"]), binding["sha256"])
        self.assertFalse(protocol["authorization"]["replication_authorized"])
        self.assertFalse(
            protocol["authorization"]["retry_under_same_protocol_authorized"]
        )

    def test_committed_primary_reference_replays_independently(self) -> None:
        root = Path(__file__).resolve().parents[1]
        reference_root = (
            root
            / "artifacts"
            / "reference"
            / "neural-geometry-pythia410m-g4-primary.v0.3"
        )
        protocol_path = (
            root
            / "protocols"
            / "neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.3.json"
        )

        result = validate_execution_package(
            package_dir=reference_root / "package",
            protocol_path=protocol_path,
            require_manifest_mtime=False,
        )

        self.assertTrue(result["valid"])
        self.assertTrue(result["scientific_gate_passed"])
        self.assertEqual(
            result["finding"],
            "candidate_reducibility_cold_start_recurring_60",
        )
        self.assertFalse(result["replication_opened"])
        self.assertEqual(
            result["manifest_mtime_policy"],
            "not_recoverable_from_git_checkout",
        )

    def test_committed_reference_hashes_bind_packages_and_receipts(self) -> None:
        root = Path(__file__).resolve().parents[1]
        reference_root = (
            root
            / "artifacts"
            / "reference"
            / "neural-geometry-pythia410m-g4-primary.v0.3"
        )
        reference = load_json(reference_root / "reference.json")

        self.assertEqual(
            sha256_file(reference_root / "package" / "package_manifest.json"),
            reference["execution"]["package_manifest_sha256"],
        )
        for receipt in reference["receipts"].values():
            self.assertEqual(
                sha256_file(root / receipt["path"]),
                receipt["sha256"],
            )

        for dependency in reference["preflight_dependencies"].values():
            package_dir = root / dependency["path"]
            manifest = load_json(package_dir / "package_manifest.json")
            self.assertEqual(
                sha256_file(package_dir / "package_manifest.json"),
                dependency["manifest_sha256"],
            )
            for artifact in manifest["artifacts"].values():
                artifact_path = package_dir / artifact["path"]
                self.assertEqual(sha256_file(artifact_path), artifact["sha256"])
                self.assertEqual(
                    artifact_path.stat().st_size,
                    artifact["size_bytes"],
                )

    def test_analysis_replay_tolerates_only_backend_roundoff(self) -> None:
        observed = {
            "macro_error": 0.49943623132091625,
            "group_errors": [0.1, 1.2889467644094368],
            "passed": True,
            "count": 5,
            "label": "candidate_reducibility_cold_start_recurring_60",
        }
        roundoff_only = copy.deepcopy(observed)
        roundoff_only["macro_error"] += 2e-13
        self.assertTrue(numerically_equivalent_analysis(roundoff_only, observed))

        material_drift = copy.deepcopy(observed)
        material_drift["macro_error"] += 1e-9
        self.assertFalse(numerically_equivalent_analysis(material_drift, observed))

        disposition_drift = copy.deepcopy(observed)
        disposition_drift["passed"] = False
        self.assertFalse(numerically_equivalent_analysis(disposition_drift, observed))


if __name__ == "__main__":
    unittest.main()
