from __future__ import annotations

import copy
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from system_resonance.neural_shortcut_trial import (
    build_prompt_roster,
    build_split_assignments,
    canonical_sha256,
    validate_protocol,
)


ROOT = Path(__file__).resolve().parents[1]
PRODUCER_ROOT = ROOT.parent / "neural-geometry"
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.1.json"
)
SCHEMA_PATH = (
    ROOT
    / "schemas"
    / "neural-shortcut-trial-preregistration.v0.1.schema.json"
)


class NeuralShortcutTrialTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))

    def validate(self, protocol: dict | None = None, producer_root: Path = PRODUCER_ROOT) -> dict:
        return validate_protocol(
            self.protocol if protocol is None else protocol,
            protocol_path=PROTOCOL_PATH,
            repo_root=ROOT,
            producer_repo_root=producer_root,
        )

    def test_valid_preregistration_freezes_roster_and_remains_blocked(self) -> None:
        result = self.validate()

        self.assertTrue(result["valid"])
        self.assertFalse(result["execution_authorized"])
        self.assertEqual(result["execution_readiness"], "blocked")
        self.assertEqual(result["roster"]["group_count"], 34)
        self.assertEqual(
            result["split_assignment"]["role_counts"],
            {
                "shortcut_training": 15,
                "shortcut_calibration": 9,
                "primary_evaluation": 6,
                "replication": 4,
            },
        )
        self.assertEqual(len(result["readiness_blockers"]), 6)
        self.assertEqual(
            result["design_findings"][
                "six_query_full_cost_gate_feasibility"
            ],
            "structurally_unreachable_under_v0.1_fully_burdened_six_query_accounting",
        )
        self.assertTrue(
            result["design_findings"][
                "predictive_and_break_even_findings_retained"
            ]
        )
        self.assertFalse(result["inspection_scope"]["model_loaded"])
        self.assertFalse(result["inspection_scope"]["primary_or_replication_opened"])

    def test_roster_and_assignment_digests_are_deterministic(self) -> None:
        excluded = {"weekdays_v0", "weekdays_shuffled_labels_v0"}
        first = build_prompt_roster(PRODUCER_ROOT, excluded)
        second = build_prompt_roster(PRODUCER_ROOT, excluded)
        assignments = build_split_assignments(
            first,
            split_salt="systems-resonance-pythia410m-g2-v0.1",
        )

        self.assertEqual(first, second)
        self.assertEqual(
            canonical_sha256(first),
            "24aa358a64c3ecc93b122f8fc835e49dd290ace5bde6931d3a8d831b1eff5c86",
        )
        self.assertEqual(
            canonical_sha256(assignments),
            "c51a704d4938b93cb4a51b9c24ead37aab84dc4007f41ddfb4d9c47bc15062d7",
        )

    def test_g3r_reserved_groups_are_absent_from_all_g4_roles(self) -> None:
        result = self.validate()
        every_heldout_group = (
            result["split_assignment"]["primary_group_ids"]
            + result["split_assignment"]["replication_group_ids"]
        )

        self.assertFalse(any(group.endswith("__weekdays_v0") for group in every_heldout_group))
        self.assertFalse(any(group.endswith("__weekdays_shuffled_labels_v0") for group in every_heldout_group))
        self.assertEqual(
            result["roster"]["excluded_prompt_set_ids"],
            ["weekdays_shuffled_labels_v0", "weekdays_v0"],
        )

    def test_protocol_rejects_any_execution_authorization(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["execution_boundary"]["execution_authorized"] = True

        with self.assertRaisesRegex(ValueError, "cannot authorize execution"):
            self.validate(changed)

    def test_protocol_rejects_filled_bindings_without_new_version(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["execution_boundary"]["required_clean_merged_producer_commit"] = "a" * 40

        with self.assertRaisesRegex(ValueError, "new protocol version"):
            self.validate(changed)

    def test_protocol_rejects_reserved_group_reuse(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["dataset_roster"]["excluded_prompt_set_ids"] = [
            "weekdays_v0",
            "months_v0",
        ]

        with self.assertRaisesRegex(ValueError, "reserved IDs"):
            self.validate(changed)

    def test_protocol_rejects_prompt_roster_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            producer = Path(temporary) / "neural-geometry"
            target = producer / "protocols" / "prompt_sets"
            shutil.copytree(PRODUCER_ROOT / "protocols" / "prompt_sets", target)
            path = target / "letters_v0.json"
            prompt_set = json.loads(path.read_text(encoding="utf-8"))
            prompt_set["description"] = f"{prompt_set['description']} drift"
            path.write_text(json.dumps(prompt_set, indent=2) + "\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "roster content drift"):
                self.validate(producer_root=producer)

    def test_protocol_rejects_tolerance_or_coverage_weakening(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["evaluation_contract"]["primary_tolerance"] = 1.0

        with self.assertRaisesRegex(ValueError, "tolerance"):
            self.validate(changed)

        changed = copy.deepcopy(self.protocol)
        changed["evaluation_contract"]["minimum_primary_groups_within_tolerance"] = 4
        with self.assertRaisesRegex(ValueError, "coverage"):
            self.validate(changed)

    def test_protocol_counts_training_target_generation_as_shortcut_cost(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["cost_contract"]["training_and_calibration_target_generation_must_be_counted"] = False

        with self.assertRaisesRegex(ValueError, "target generation cost"):
            self.validate(changed)

        changed = copy.deepcopy(self.protocol)
        changed["cost_contract"]["shortcut_fixed_components"] = [
            "ridge fitting for every frozen penalty"
        ]
        with self.assertRaisesRegex(ValueError, "omits target generation"):
            self.validate(changed)

    def test_known_six_query_cost_impossibility_is_not_hidden(self) -> None:
        cost = self.protocol["cost_contract"]
        evaluation = self.protocol["evaluation_contract"]
        policy = self.protocol["finding_policy"]

        self.assertEqual(
            cost["primary_cost_gate_feasibility"],
            "structurally_unreachable_under_v0.1_fully_burdened_six_query_accounting",
        )
        self.assertEqual(
            cost["minimum_training_target_generation_to_primary_baseline_ratio"],
            4.0,
        )
        self.assertIn("Predictive shortcut", evaluation["amortizable_shortcut_gate"])
        self.assertTrue(
            policy["predictive_and_break_even_findings_survive_primary_cost_failure"]
        )

        changed = copy.deepcopy(self.protocol)
        changed["cost_contract"]["primary_cost_gate_feasibility"] = "unknown"
        with self.assertRaisesRegex(ValueError, "infeasibility"):
            self.validate(changed)

    def test_flat_feature_ablation_limits_interpretation_not_finding_retention(self) -> None:
        finding_policy = self.protocol["finding_policy"]
        disposition = self.protocol["baselines_and_controls"]["flat_feature_ablation"]["required_disposition"]

        self.assertTrue(finding_policy["flat_ablation_failure_blocks_geometry_interpretation_only"])
        self.assertIn("does not erase a valid generic shortcut", disposition)

        changed = copy.deepcopy(self.protocol)
        changed["baselines_and_controls"]["flat_feature_ablation"]["required_disposition"] = (
            "equivalence invalidates every finding"
        )
        with self.assertRaisesRegex(ValueError, "interpretive-only"):
            self.validate(changed)

    def test_failure_taxonomy_does_not_conflate_no_shortcut_with_irreducibility(self) -> None:
        policy = self.protocol["finding_policy"]

        self.assertIn("no_observed_shortcut", policy["outcome_taxonomy"])
        self.assertIn("predictive_shortcut_only", policy["outcome_taxonomy"])
        self.assertIn("amortizable_shortcut_candidate", policy["outcome_taxonomy"])
        self.assertIn("cost_limited_at_primary_horizon", policy["outcome_taxonomy"])
        self.assertIn("execution_invalid", policy["outcome_taxonomy"])
        self.assertTrue(policy["failed_trial_not_global_irreducibility"])

    def test_schema_is_closed_at_every_object_definition(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

        self.assertFalse(schema["additionalProperties"])
        object_defs = [
            value
            for value in schema["$defs"].values()
            if value.get("type") == "object"
        ]
        self.assertGreaterEqual(len(object_defs), 20)
        self.assertTrue(all(value.get("additionalProperties") is False for value in object_defs))


if __name__ == "__main__":
    unittest.main()
