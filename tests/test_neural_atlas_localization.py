from __future__ import annotations

import copy
from pathlib import Path
import unittest

from system_resonance.neural_atlas_localization import (
    EXPECTED_FINAL_TOKEN_CELLS,
    validate_preregistration,
    validate_protocol_structure,
)
from system_resonance.neural_g4_execution import load_json


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.2.json"
)
PRIMARY_PATH = (
    ROOT
    / "artifacts"
    / "reference"
    / "neural-geometry-pythia410m-g4-primary.v0.3"
    / "package"
    / "results"
    / "primary_result.json"
)
ASSIGNMENT_PATH = (
    ROOT
    / "artifacts"
    / "reference"
    / "neural-geometry-pythia410m-g4-primary.v0.3"
    / "package"
    / "split"
    / "assignment_lock.json"
)


class NeuralAtlasLocalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = load_json(PROTOCOL_PATH)
        cls.primary = load_json(PRIMARY_PATH)
        cls.assignment = load_json(ASSIGNMENT_PATH)

    def validate(self, protocol: dict[str, object]) -> dict[str, object]:
        return validate_protocol_structure(
            protocol,
            primary_result=self.primary,
            assignment_lock=self.assignment,
        )

    def test_design_is_valid_but_execution_remains_blocked(self) -> None:
        summary = self.validate(self.protocol)

        self.assertTrue(summary["valid"])
        self.assertEqual(summary["evidence_stage"], "E1")
        self.assertFalse(summary["execution_ready"])
        self.assertFalse(summary["model_access_authorized"])
        self.assertTrue(summary["fixed_map_only"])
        self.assertEqual(summary["measurement_cell_count"], 9)
        self.assertEqual(summary["planned_observations"], 270)
        self.assertFalse(summary["replication_opened"])

    def test_map_and_normalizer_are_frozen_without_refit(self) -> None:
        shortcut = self.protocol["frozen_shortcut"]

        self.assertEqual(shortcut["selected_penalty"], 1.0)
        self.assertEqual(
            shortcut["transfer_mode"], "frozen_g4_map_without_refit"
        )
        self.assertFalse(shortcut["refit_or_reselection_permitted"])
        self.assertFalse(shortcut["normalizer_refit_permitted"])

        changed = copy.deepcopy(self.protocol)
        changed["frozen_shortcut"]["normalizer_refit_permitted"] = True
        with self.assertRaisesRegex(ValueError, "fixed-map transfer"):
            self.validate(changed)

    def test_cells_separate_position_horizon_and_observer(self) -> None:
        design = self.protocol["measurement_design"]
        cells = design["final_token_neighbor_cells"]

        self.assertEqual(cells, EXPECTED_FINAL_TOKEN_CELLS)
        fixed_gap = [
            cell
            for cell in cells
            if cell["axis_id"] == "layer_position_fixed_gap_12"
        ]
        fixed_target = [
            cell
            for cell in cells
            if cell["axis_id"] == "horizon_fixed_target_layer_24"
        ]
        self.assertEqual(len(fixed_gap), 4)
        self.assertTrue(all(cell["horizon"] == 12 for cell in fixed_gap))
        self.assertEqual(len(fixed_target), 4)
        self.assertTrue(
            all(cell["target_layer_index"] == 24 for cell in fixed_target)
        )
        self.assertFalse(
            design["observer_ablation_cell"]["atlas_scope_expansion_eligible"]
        )

    def test_opened_roster_is_reused_without_opening_replication(self) -> None:
        roster = self.protocol["measurement_design"]["prompt_roster"]

        self.assertEqual(roster["opened_group_count"], 30)
        self.assertEqual(
            roster["inherited_role_counts"],
            {
                "shortcut_training": 15,
                "shortcut_calibration": 9,
                "primary_evaluation": 6,
            },
        )
        self.assertEqual(roster["sealed_replication_group_count"], 4)
        self.assertFalse(roster["replication_opened"])
        self.assertFalse(
            self.protocol["measurement_design"]["new_prompt_generalization_claim"]
        )

    def test_cell_gate_preserves_findings_without_all_cells_pass_rule(self) -> None:
        policy = self.protocol["evaluation_policy"]
        multiple = policy["multiple_cell_rule"]

        self.assertEqual(policy["macro_error_tolerance"], 0.5)
        self.assertEqual(policy["minimum_groups_within_tolerance"], 5)
        self.assertFalse(multiple["all_cells_must_pass"])
        self.assertTrue(multiple["each_cell_classified_independently"])
        self.assertFalse(multiple["familywise_null_required"])
        self.assertTrue(all(self.protocol["finding_policy"].values()))

    def test_overly_broad_or_overly_strict_interpretation_is_rejected(self) -> None:
        prompt_claim = copy.deepcopy(self.protocol)
        prompt_claim["measurement_design"]["new_prompt_generalization_claim"] = True
        with self.assertRaisesRegex(ValueError, "fresh prompt claim"):
            self.validate(prompt_claim)

        all_cells = copy.deepcopy(self.protocol)
        all_cells["evaluation_policy"]["multiple_cell_rule"][
            "all_cells_must_pass"
        ] = True
        with self.assertRaisesRegex(ValueError, "multiple-cell finding rule"):
            self.validate(all_cells)

    def test_producer_gap_and_every_authority_are_fail_closed(self) -> None:
        audit = self.protocol["producer_capability_audit"]

        self.assertFalse(audit["execution_ready"])
        self.assertTrue(audit["producer_change_required"])
        self.assertIn("missing", set(audit["capabilities"].values()))
        self.assertTrue(
            all(value is False for value in self.protocol["authorization"].values())
        )

        authorized = copy.deepcopy(self.protocol)
        authorized["authorization"]["model_load_authorized"] = True
        with self.assertRaisesRegex(ValueError, "cannot authorize"):
            self.validate(authorized)

    def test_schema_closes_every_declared_object(self) -> None:
        schema = load_json(
            ROOT
            / "schemas"
            / "neural-reducibility-localization-preregistration.v0.2.schema.json"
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
        self.assertEqual(
            schema["properties"]["protocol_id"]["const"],
            "pythia410m-g5-fixed-map-localization-preregistration.v0.2",
        )

    def test_full_producer_source_validation_when_sibling_is_available(self) -> None:
        producer_root = ROOT.parent / "neural-geometry"
        if not (producer_root / ".git").exists():
            self.skipTest("Neural Geometry sibling is unavailable")

        summary = validate_preregistration(
            protocol_path=PROTOCOL_PATH,
            repo_root=ROOT,
            producer_repo_root=producer_root,
        )

        self.assertTrue(summary["valid"])
        self.assertTrue(summary["producer_source_verified"])
        self.assertEqual(
            summary["producer_source_revision"],
            "e37499fc3d490efa1ce3774588645db0bd837679",
        )
        self.assertFalse(summary["execution_ready"])


if __name__ == "__main__":
    unittest.main()
