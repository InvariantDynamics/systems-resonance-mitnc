from __future__ import annotations

import json
import unittest
from pathlib import Path

from system_resonance.experiment_ladder import load_experiment_ladder

ROOT = Path(__file__).resolve().parents[1]
LADDER_PATH = ROOT / "protocols" / "system-resonance-validation-trajectory.v0.7.json"


class ReducibilityFirstTrajectoryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.record = json.loads(LADDER_PATH.read_text(encoding="utf-8"))
        cls.summary = load_experiment_ladder(LADDER_PATH)
        cls.by_id = {stage["stage_id"]: stage for stage in cls.record["stages"]}

    def test_ladder_routes_to_reducibility_atlas_admission(self) -> None:
        self.assertTrue(self.summary["valid"])
        self.assertEqual(self.summary["stage_count"], 10)
        self.assertEqual(self.summary["next_recommended_stage_id"], "G5")
        self.assertEqual(
            self.summary["next_recommended_stage_title"],
            "Reducibility pocket atlas admission",
        )

    def test_completed_contract_is_e1_not_scientific_evidence(self) -> None:
        contract = self.by_id["G1"]

        self.assertEqual(contract["result_status"], "instrument_validated")
        self.assertEqual(contract["evidence_stage_ceiling"], "E1")
        self.assertIn(
            "no scientific reducibility evidence",
            contract["retained_findings"][1],
        )

    def test_neural_producer_contract_is_e1_and_non_claim_bearing(self) -> None:
        contract = self.by_id["G2"]

        self.assertEqual(contract["lifecycle_state"], "completed")
        self.assertEqual(contract["result_status"], "instrument_validated")
        self.assertEqual(contract["evidence_stage_ceiling"], "E1")
        self.assertEqual(
            contract["promotion_gate"]["claim_disposition"],
            "bounded_support",
        )
        self.assertIn(
            "historical payload remains quarantined",
            " ".join(contract["retained_findings"]),
        )
        self.assertIn(
            "contains a reducibility pocket",
            contract["claims_not_supported"][0],
        )

    def test_retrospective_adapter_preserves_blocking_negative_result(
        self,
    ) -> None:
        adapter = self.by_id["G3"]

        self.assertEqual(adapter["lifecycle_state"], "completed")
        self.assertEqual(adapter["result_status"], "negative_result")
        self.assertEqual(adapter["evidence_stage_ceiling"], "E1")
        self.assertEqual(adapter["promotion_gate"]["status"], "failed")
        self.assertEqual(
            adapter["promotion_gate"]["claim_disposition"],
            "blocked",
        )
        retained = " ".join(adapter["retained_findings"])
        self.assertIn("Thirteen required compatibility checks failed", retained)
        self.assertIn("no activation tensor data", retained)

    def test_shortcut_trial_depends_on_producer_repair(self) -> None:
        repair = self.by_id["G3R"]
        trial = self.by_id["G4"]

        self.assertEqual(repair["depends_on"], ["G3"])
        self.assertEqual(repair["lifecycle_state"], "completed")
        self.assertEqual(repair["result_status"], "instrument_validated")
        self.assertEqual(repair["evidence_stage_ceiling"], "E1")
        self.assertEqual(repair["promotion_gate"]["status"], "passed")
        self.assertEqual(
            repair["promotion_gate"]["claim_disposition"],
            "bounded_support",
        )
        self.assertEqual(trial["depends_on"], ["G3R"])
        self.assertIn(
            "does not show that a shortcut exists",
            " ".join(repair["retained_findings"]),
        )

    def test_shortcut_trial_retains_bounded_positive_primary(self) -> None:
        trial = self.by_id["G4"]

        self.assertEqual(trial["lifecycle_state"], "completed")
        self.assertEqual(trial["result_status"], "confirmatory_pass")
        self.assertEqual(trial["promotion_gate"]["status"], "passed")
        self.assertEqual(
            trial["promotion_gate"]["claim_disposition"],
            "bounded_support",
        )
        self.assertIn(
            "protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.3.json",
            trial["artifact_refs"],
        )
        self.assertIn(
            "artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/reference.json",
            trial["artifact_refs"],
        )
        self.assertIn(
            "v0.3 is consumed",
            " ".join(trial["stop_or_revise"]),
        )
        self.assertIn(
            "macro error 0.49943623132091625",
            " ".join(trial["retained_findings"]),
        )
        self.assertIn(
            "one retained group RMSE of 1.2889467644094368",
            " ".join(trial["retained_findings"]),
        )
        self.assertIn(
            "candidate pocket of computational reducibility",
            trial["promotion_gate"]["supported_claim"],
        )
        retained = " ".join(trial["retained_findings"])
        self.assertIn("upstream-byproduct profile remained unavailable", retained)
        self.assertIn("All four replication groups remained unopened", retained)

    def test_history_preserves_measurement_semantics_nullification(self) -> None:
        retained = " ".join(self.by_id["G0"]["retained_findings"])

        self.assertIn("G6", retained)
        self.assertIn("nullified", retained)
        self.assertIn(
            "Any v0.1 certificate outcome established a resonance episode.",
            self.by_id["G0"]["claims_not_supported"],
        )

    def test_episode_qualification_requires_atlas_admission(self) -> None:
        atlas_admission = self.by_id["G5"]
        episode = self.by_id["G6"]

        self.assertEqual(episode["depends_on"], ["G5"])
        self.assertIn(
            "positive ReducibilityAtlasEntry",
            atlas_admission["promotion_gate"]["pass_conditions"][0],
        )
        self.assertIn(
            "supported reducibility",
            episode["promotion_gate"]["pass_conditions"][0],
        )

    def test_atlas_stage_has_readiness_artifacts_without_execution_authority(
        self,
    ) -> None:
        atlas = self.by_id["G5"]

        self.assertEqual(atlas["lifecycle_state"], "planned")
        self.assertEqual(atlas["result_status"], "not_run")
        self.assertIn(
            "protocols/neural-geometry-pythia410m-g5-atlas-admission-readiness.v0.1.json",
            atlas["artifact_refs"],
        )
        self.assertIn(
            "system-resonance-validate-neural-atlas-admission",
            atlas["validation_commands"][0],
        )
        self.assertIn(
            "protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.2.json",
            atlas["artifact_refs"],
        )
        self.assertIn(
            "system-resonance-validate-neural-atlas-localization",
            atlas["validation_commands"][1],
        )
        self.assertIn(
            "protocols/neural-geometry-pythia410m-g5-runner-conformance.v0.1.json",
            atlas["artifact_refs"],
        )
        self.assertIn(
            "system-resonance-validate-neural-atlas-runner-conformance",
            atlas["validation_commands"][2],
        )
        self.assertIn(
            "protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution-preflight.v0.3.json",
            atlas["artifact_refs"],
        )
        self.assertIn(
            "system-resonance-validate-neural-atlas-execution-preflight",
            atlas["validation_commands"][3],
        )
        retained = " ".join(atlas["retained_findings"])
        self.assertIn("exact-scope G4 candidate remains", retained)
        self.assertIn("negative neighbors", retained)
        self.assertIn("single passing neighbor", retained)
        self.assertIn("13 producer checks", retained)
        self.assertIn("15 independent-consumer checks", retained)
        self.assertIn("valid but blocked", retained)
        stopped = " ".join(atlas["stop_or_revise"])
        self.assertIn("Do not open the G4 replication split", stopped)
        self.assertIn("upstream repository", stopped)
        self.assertIn("scientific producer entrypoint", stopped)

    def test_no_pre_atlas_stage_claims_a_resonance_episode(self) -> None:
        for stage_id in (
            "G0",
            "G1",
            "G2",
            "G3",
            "G3R",
            "G4",
            "G5",
        ):
            stage = self.by_id[stage_id]
            claim_text = stage["promotion_gate"]["supported_claim"]
            self.assertNotIn(
                "resonance episode exists",
                claim_text.lower(),
                stage_id,
            )

    def test_allometry_remains_last_and_not_tested(self) -> None:
        allometry = self.by_id["G8"]

        self.assertEqual(allometry["study_role"], "allometry_test")
        self.assertEqual(allometry["result_status"], "not_run")
        self.assertEqual(
            self.summary["scale_status"],
            {
                "computational": "current_runner_only",
                "physical_similarity": "not_tested",
                "allometry": "not_tested",
            },
        )


if __name__ == "__main__":
    unittest.main()
