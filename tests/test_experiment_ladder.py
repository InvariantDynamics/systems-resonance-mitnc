from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import unittest

from system_resonance.experiment_ladder import (
    load_experiment_ladder,
    validate_experiment_ladder,
)


ROOT = Path(__file__).resolve().parents[1]
LADDER_PATH = (
    ROOT
    / "protocols"
    / "system-resonance-validation-trajectory.v0.1.json"
)


class ExperimentLadderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.record = json.loads(LADDER_PATH.read_text(encoding="utf-8"))
        cls.summary = load_experiment_ladder(LADDER_PATH)

    def test_ladder_validates_and_names_the_next_falsification_gate(self) -> None:
        self.assertTrue(self.summary["valid"])
        self.assertEqual(self.summary["stage_count"], 14)
        self.assertEqual(
            self.summary["next_recommended_stage_id"],
            "G7",
        )
        self.assertEqual(
            self.summary["next_recommended_stage_title"],
            "Boundary-strip and coordinate-sensitivity challenge",
        )

    def test_scale_claims_remain_blocked(self) -> None:
        self.assertEqual(
            self.summary["scale_status"],
            {
                "computational": "current_runner_only",
                "physical_similarity": "not_tested",
                "allometry": "not_tested",
            },
        )
        allometry = next(
            stage
            for stage in self.record["stages"]
            if stage["study_role"] == "allometry_test"
        )
        self.assertEqual(allometry["result_status"], "not_run")
        self.assertEqual(
            allometry["promotion_gate"]["claim_disposition"],
            "blocked",
        )

    def test_failed_gate_preserves_findings_without_supporting_claim(self) -> None:
        failed = next(
            stage
            for stage in self.record["stages"]
            if stage["stage_id"] == "G3"
        )

        self.assertEqual(failed["promotion_gate"]["status"], "failed")
        self.assertEqual(
            failed["promotion_gate"]["claim_disposition"],
            "blocked",
        )
        self.assertEqual(failed["promotion_gate"]["supported_claim"], "")
        self.assertGreaterEqual(len(failed["retained_findings"]), 2)
        self.assertTrue(
            self.record["finding_policy"][
                "allow_exploratory_followups_after_gate_failure"
            ]
        )

    def test_completed_stages_reference_present_artifacts(self) -> None:
        completed = [
            stage
            for stage in self.record["stages"]
            if stage["lifecycle_state"] == "completed"
        ]

        self.assertEqual(len(completed), 7)
        for stage in completed:
            self.assertTrue(stage["artifact_refs"])
            self.assertTrue(stage["validation_commands"])
            for artifact_ref in stage["artifact_refs"]:
                self.assertTrue((ROOT / artifact_ref).exists(), artifact_ref)

    def test_dependency_order_drift_is_rejected(self) -> None:
        invalid = deepcopy(self.record)
        invalid["stages"][6]["depends_on"] = ["G7"]

        with self.assertRaisesRegex(ValueError, "must be earlier"):
            validate_experiment_ladder(invalid, repo_root=ROOT)

    def test_unrun_gate_cannot_claim_bounded_support(self) -> None:
        invalid = deepcopy(self.record)
        gate = invalid["stages"][7]["promotion_gate"]
        gate["claim_disposition"] = "bounded_support"
        gate["supported_claim"] = "Premature claim"

        with self.assertRaisesRegex(
            ValueError,
            "bounded support requires a passed gate",
        ):
            validate_experiment_ladder(invalid, repo_root=ROOT)

    def test_g6_preserves_the_nullification_as_a_negative_result(self) -> None:
        stage = next(
            stage
            for stage in self.record["stages"]
            if stage["stage_id"] == "G6"
        )

        self.assertEqual(stage["result_status"], "negative_result")
        self.assertEqual(stage["promotion_gate"]["status"], "failed")
        self.assertEqual(
            stage["promotion_gate"]["claim_disposition"],
            "blocked",
        )
        self.assertEqual(stage["promotion_gate"]["supported_claim"], "")
        self.assertIn(
            "unique safety value",
            stage["claims_not_supported"][0],
        )

    def test_unknown_control_kind_is_rejected_without_schema_runtime(
        self,
    ) -> None:
        invalid = deepcopy(self.record)
        invalid["stages"][6]["controls"][0]["kind"] = "attractive_story"

        with self.assertRaisesRegex(ValueError, "must be one of"):
            validate_experiment_ladder(invalid, repo_root=ROOT)

    def test_completed_artifact_cannot_escape_repository(self) -> None:
        invalid = deepcopy(self.record)
        invalid["stages"][0]["artifact_refs"] = [
            "../neural-geometry/README.md"
        ]

        with self.assertRaisesRegex(ValueError, "escapes repository"):
            validate_experiment_ladder(invalid, repo_root=ROOT)

    def test_schema_is_closed_and_carries_finding_and_scale_controls(
        self,
    ) -> None:
        schema = json.loads(
            (
                ROOT
                / "schemas"
                / "experiment-ladder.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        self.assertIn("finding_policy", schema["required"])
        self.assertIn("scaling_policy", schema["required"])
        self.assertFalse(schema["$defs"]["stage"]["additionalProperties"])
        self.assertIn(
            "retained_findings",
            schema["$defs"]["stage"]["required"],
        )
        self.assertIn(
            "falsifiers",
            schema["$defs"]["stage"]["required"],
        )


if __name__ == "__main__":
    unittest.main()
