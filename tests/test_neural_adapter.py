from __future__ import annotations

from copy import deepcopy
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import struct
import tempfile
import unittest

from system_resonance.neural_adapter import (
    PROTOCOL_CLAIM_CLASSIFICATION,
    load_neural_adapter_protocol,
    main,
    run_neural_adapter_feasibility,
    validate_neural_adapter_protocol,
)


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-retrospective-adapter.v0.1.json"
)


def _write_safetensors_header(path: Path) -> None:
    header: dict[str, object] = {"__metadata__": {}}
    for layer in (12, 24):
        for role in ("source", "distance_unit"):
            header[f"months_v0__layer_{layer}__{role}_final_token"] = {
                "dtype": "F32",
                "shape": [1, 1024],
                "data_offsets": [0, 0],
            }
    payload = json.dumps(header, separators=(",", ":")).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(struct.pack("<Q", len(payload)) + payload)


def _write_payload(lab_root: Path) -> Path:
    payload = lab_root / "runs" / "pythia410m-counterfactual-payload"
    (payload / "behavior").mkdir(parents=True)
    (payload / "metrics").mkdir(parents=True)
    _write_safetensors_header(
        payload / "activations" / "final_token_layers_12_24.safetensors"
    )
    plan = {
        "run_manifest_id": "run_manifest_cyclic_weekday_month_contract_v0",
        "split_manifest_id": "split_cyclic_weekday_month_v0",
        "model_ref": {
            "model_key": "pythia410m",
            "model_id": "EleutherAI/pythia-410m-deduped",
            "model_revision": (
                "c4fc8d586d62df497f1f9b69d66d3ca419992d3e"
            ),
        },
        "frame_policy": {
            "layer_indices": [12, 24],
            "token_position": "final_token",
        },
        "artifact_policy": {},
    }
    (payload / "cyclic_benchmark_execution_plan.json").write_text(
        json.dumps(plan),
        encoding="utf-8",
    )
    summary = {
        "run_id": "cyclic_payload_e3331a9e828868f2",
        "run_manifest_id": "run_manifest_cyclic_weekday_month_contract_v0",
        "activation_tensor_count": 4,
        "behavior_row_count": 1,
        "prompt_set_count": 1,
        "prompt_text_persisted": False,
        "artifacts": {},
    }
    (payload / "payload_run_summary.json").write_text(
        json.dumps(summary),
        encoding="utf-8",
    )
    behavior = {
        "schema_version": "behavior.v0",
        "prompt_id": "months-v0-0001",
        "prompt_set_id": "months_v0",
        "prompt_text_persisted": False,
        "top_tokens": [
            {"token_id": 1, "token_text": "x", "probability": 0.5}
        ],
    }
    (
        payload / "behavior" / "final_token_layers_12_24.jsonl"
    ).write_text(json.dumps(behavior) + "\n", encoding="utf-8")
    entry = {
        "layer_index": 12,
        "state_shape": [1, 1024],
        "source_state_shape": [1, 1024],
    }
    metric = {
        "metric_families": [
            "projection_shadow",
            "structural_observability",
            "local_geometry_distortion",
            "observer_metric_error",
        ],
        "distance_summaries_by_prompt_set": {
            "months_v0": [entry, {**entry, "layer_index": 24}]
        },
    }
    (payload / "metrics" / "metric_bundle.json").write_text(
        json.dumps(metric),
        encoding="utf-8",
    )
    return payload


class NeuralAdapterProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.record = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
        cls.loaded = load_neural_adapter_protocol(PROTOCOL_PATH)

    def validate(self, record: dict[str, object]) -> dict[str, object]:
        return validate_neural_adapter_protocol(record, repo_root=ROOT)

    def run_fixture(self) -> dict[str, object]:
        with tempfile.TemporaryDirectory() as directory:
            lab_root = Path(directory)
            _write_payload(lab_root)
            return run_neural_adapter_feasibility(
                PROTOCOL_PATH,
                lab_root=lab_root,
            )

    def test_protocol_is_e1_and_non_claim_bearing(self) -> None:
        self.assertEqual(self.record["evidence_stage"], "E1")
        self.assertEqual(
            self.record["claim_classification"],
            PROTOCOL_CLAIM_CLASSIFICATION,
        )
        self.assertEqual(
            self.record["contract_status"],
            "retrospective_structure_audit_not_preregistered_claim_test",
        )

    def test_partial_compatibility_blocks_promotion(self) -> None:
        result = self.run_fixture()

        self.assertTrue(result["valid_execution"])
        self.assertEqual(
            result["compatibility_status"],
            "partially_compatible_requires_producer_repair",
        )
        self.assertFalse(result["promotion_gate_passed"])
        self.assertEqual(result["exit_code"], 2)
        self.assertGreater(result["required_failure_count"], 0)

    def test_read_attestation_excludes_tensor_data_and_value_analysis(
        self,
    ) -> None:
        attestation = self.run_fixture()["read_attestation"]

        self.assertGreater(attestation["safetensors_header_bytes_read"], 8)
        self.assertFalse(attestation["activation_tensor_data_read"])
        self.assertFalse(attestation["metric_or_behavior_values_evaluated"])
        self.assertFalse(attestation["payload_files_rehashed"])
        self.assertFalse(attestation["payload_files_modified"])
        self.assertFalse(attestation["raw_payload_values_emitted"])

    def test_fixture_preserves_mappable_structure_and_blocking_gaps(
        self,
    ) -> None:
        result = self.run_fixture()
        inventory = result["structural_inventory"]

        self.assertEqual(inventory["activation_layers"], [12, 24])
        self.assertEqual(inventory["activation_hidden_widths"], [1024])
        self.assertEqual(inventory["behavior_row_count"], 1)
        self.assertEqual(
            inventory["metric_families"],
            [
                "projection_shadow",
                "structural_observability",
                "local_geometry_distortion",
                "observer_metric_error",
            ],
        )
        failures = set(result["required_failures"])
        self.assertIn("stable-group-id", failures)
        self.assertIn("explicit-layer24-four-metric-target", failures)
        self.assertIn("full-sequence-layer12-replay-state", failures)
        self.assertIn("flop-cost-ledger", failures)

    def test_no_scientific_or_shortcut_authority_is_emitted(self) -> None:
        result = self.run_fixture()

        for key in (
            "scientific_claim_authorized",
            "shortcut_search_authorized",
            "reducibility_claim_authorized",
            "resonance_claim_authorized",
            "scaling_claim_authorized",
        ):
            self.assertFalse(result[key], key)
        generation = result["prospective_generation_specification"]
        self.assertTrue(generation["dry_run_only"])
        self.assertFalse(generation["shortcut_training_authorized"])
        self.assertFalse(generation["scientific_gating_authorized"])

    def test_weakened_read_guard_is_rejected(self) -> None:
        invalid = deepcopy(self.record)
        invalid["read_policy"]["payload_file_rehash_forbidden"] = False

        with self.assertRaisesRegex(ValueError, "read-policy safeguard"):
            self.validate(invalid)

    def test_source_contract_hash_drift_is_rejected(self) -> None:
        invalid = deepcopy(self.record)
        invalid["source_query_contract"]["sha256"] = "0" * 64

        with self.assertRaisesRegex(ValueError, "source query contract hash"):
            self.validate(invalid)

    def test_missing_payload_file_fails_execution(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            lab_root = Path(directory)
            payload = _write_payload(lab_root)
            (
                payload / "behavior" / "final_token_layers_12_24.jsonl"
            ).unlink()

            with self.assertRaisesRegex(ValueError, "missing G3 payload file"):
                run_neural_adapter_feasibility(
                    PROTOCOL_PATH,
                    lab_root=lab_root,
                )

    def test_schema_is_closed_at_important_boundaries(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "neural-retrospective-adapter-protocol.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        for name in (
            "sourceQueryContract",
            "payloadBinding",
            "inspection",
            "readPolicy",
            "compatibilityRequirements",
            "decisionPolicy",
            "findingPolicy",
        ):
            self.assertFalse(schema["$defs"][name]["additionalProperties"])

    def test_cli_uses_exit_two_for_completed_blocking_finding(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            lab_root = Path(directory)
            _write_payload(lab_root)
            output = io.StringIO()
            with redirect_stdout(output):
                exit_code = main(
                    [
                        "--protocol",
                        str(PROTOCOL_PATH),
                        "--lab-root",
                        str(lab_root),
                    ]
                )

        self.assertEqual(exit_code, 2)
        emitted = json.loads(output.getvalue())
        self.assertTrue(emitted["valid_execution"])
        self.assertFalse(emitted["promotion_gate_passed"])


if __name__ == "__main__":
    unittest.main()
