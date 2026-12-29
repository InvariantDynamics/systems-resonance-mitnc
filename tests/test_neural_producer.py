from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import unittest

from system_resonance.neural_producer import (
    CONTRACT_CLAIM_CLASSIFICATION,
    assign_prospective_split,
    deterministic_target_permutation,
    load_neural_producer_contract,
    validate_neural_producer_contract,
)


ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-producer-query.v0.1.json"
)


class NeuralProducerContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.record = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
        cls.result = load_neural_producer_contract(CONTRACT_PATH)

    def validate(self, record: dict[str, object]) -> dict[str, object]:
        return validate_neural_producer_contract(record, repo_root=ROOT)

    def test_contract_is_e1_and_authorizes_no_scientific_claim(self) -> None:
        validation = self.result["validation"]

        self.assertTrue(validation["valid"])
        self.assertEqual(validation["evidence_stage"], "E1")
        self.assertFalse(validation["shortcut_search_authorized"])
        self.assertFalse(validation["reducibility_claim_authorized"])
        self.assertFalse(validation["resonance_claim_authorized"])
        self.assertEqual(
            self.record["claim_classification"],
            CONTRACT_CLAIM_CLASSIFICATION,
        )

    def test_historical_payload_remains_quarantined_and_nontraining(
        self,
    ) -> None:
        payload = self.record["historical_payload"]

        self.assertEqual(
            payload["disposition_status"],
            "quarantined_exploratory_only",
        )
        self.assertFalse(payload["scientific_claim_authorized"])
        self.assertFalse(payload["retrospective_gating_authorized"])
        self.assertIn("shortcut_training", payload["prohibited_uses"])
        self.assertTrue(
            self.record["split_policy"][
                "historical_payload_excluded_from_all_prospective_splits"
            ]
        )

    def test_query_horizon_must_equal_layer_gap(self) -> None:
        invalid = deepcopy(self.record)
        invalid["reducibility_query"]["horizon"] = 11

        with self.assertRaisesRegex(ValueError, "layer gap"):
            self.validate(invalid)

    def test_query_and_target_tolerances_cannot_drift(self) -> None:
        invalid = deepcopy(self.record)
        invalid["reducibility_query"]["tolerance"] = 0.75

        with self.assertRaisesRegex(ValueError, "primary tolerance must match"):
            self.validate(invalid)

    def test_target_layer_cannot_enter_observer_inputs(self) -> None:
        invalid = deepcopy(self.record)
        invalid["observer_frame"]["accessible_fields"].append(
            "layer24_metric_vector"
        )

        with self.assertRaisesRegex(ValueError, "fields overlap"):
            self.validate(invalid)

    def test_cost_policy_keeps_all_upstream_components(self) -> None:
        primary = self.record["cost_policy"]["primary"]

        self.assertEqual(
            set(primary["baseline_components"]),
            {"execution", "verification"},
        )
        self.assertEqual(
            set(primary["shortcut_components"]),
            {
                "frame_construction",
                "training",
                "inference",
                "verification",
            },
        )
        self.assertTrue(
            self.record["cost_policy"][
                "cross_unit_scalar_combination_forbidden"
            ]
        )

    def test_missing_training_cost_is_rejected(self) -> None:
        invalid = deepcopy(self.record)
        invalid["cost_policy"]["primary"]["shortcut_components"].remove(
            "training"
        )

        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.validate(invalid)

    def test_split_assignment_is_deterministic_and_group_disjoint(self) -> None:
        split_policy = self.record["split_policy"]
        group_ids = [f"cluster-{index:04d}" for index in range(1000)]
        first = {
            group_id: assign_prospective_split(group_id, split_policy)
            for group_id in group_ids
        }
        second = {
            group_id: assign_prospective_split(group_id, split_policy)
            for group_id in reversed(group_ids)
        }

        self.assertEqual(first, second)
        self.assertEqual(
            set(first.values()),
            {
                "shortcut_training",
                "shortcut_calibration",
                "primary_evaluation",
                "replication",
            },
        )

    def test_target_permutation_is_deterministic_derangement(self) -> None:
        record_ids = ["a", "b", "c", "d", "e"]
        first = deterministic_target_permutation(record_ids, seed=73021)
        second = deterministic_target_permutation(
            list(reversed(record_ids)),
            seed=73021,
        )

        self.assertEqual(first, second)
        self.assertEqual(set(first), set(first.values()))
        self.assertTrue(all(source != target for source, target in first.items()))

    def test_control_set_includes_simple_and_destructive_baselines(self) -> None:
        controls = {
            item["control_id"]: item["kind"]
            for item in self.record["controls"]
        }

        self.assertEqual(controls["training-mean-target"], "negative")
        self.assertEqual(controls["layer12-persistence"], "baseline")
        self.assertEqual(controls["target-permutation"], "destructive")
        self.assertEqual(controls["flat-feature-no-geometry"], "ablation")

    def test_schema_is_closed_at_top_and_nested_boundaries(self) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "neural-producer-query-contract.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        for name in (
            "producerSourceBinding",
            "historicalPayload",
            "observerFrame",
            "reducibilityQuery",
            "costPolicy",
            "splitPolicy",
            "leakageFirewall",
            "findingPolicy",
        ):
            self.assertFalse(schema["$defs"][name]["additionalProperties"])


if __name__ == "__main__":
    unittest.main()
