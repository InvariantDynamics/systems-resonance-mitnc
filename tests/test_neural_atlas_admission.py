from __future__ import annotations

import copy
import hashlib
from pathlib import Path
import subprocess
import unittest

from system_resonance.neural_atlas_admission import (
    validate_admission_readiness,
    validate_protocol_structure,
)
from system_resonance.neural_g4_execution import load_json, sha256_file


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-g5-atlas-admission-readiness.v0.1.json"
)
RESULT_PATH = (
    ROOT
    / "artifacts"
    / "reference"
    / "neural-geometry-pythia410m-g4-primary.v0.3"
    / "package"
    / "results"
    / "primary_result.json"
)
COST_PATH = (
    ROOT
    / "artifacts"
    / "reference"
    / "neural-geometry-pythia410m-g4-primary.v0.3"
    / "package"
    / "cost"
    / "cost_ledger.json"
)


class NeuralAtlasAdmissionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = load_json(PROTOCOL_PATH)
        cls.result = load_json(RESULT_PATH)
        cls.cost = load_json(COST_PATH)

    def validate(self, protocol: dict[str, object]) -> dict[str, object]:
        return validate_protocol_structure(
            protocol,
            primary_result=self.result,
            cost_ledger=self.cost,
        )

    def test_readiness_contract_retains_candidate_without_admitting_it(self) -> None:
        summary = self.validate(self.protocol)

        self.assertTrue(summary["valid"])
        self.assertEqual(summary["evidence_stage"], "E1")
        self.assertEqual(summary["evidence_stage_ceiling"], "E2")
        self.assertEqual(
            summary["candidate_claim_status"], "candidate_reducibility"
        )
        self.assertFalse(summary["upstream_admitted"])
        self.assertFalse(summary["replication_opened"])
        self.assertFalse(summary["model_access_authorized"])

    def test_candidate_entry_is_exactly_derived_from_g4(self) -> None:
        entry = self.protocol["candidate_entry_proposal"]["entry"]
        cold_profile = self.cost["resource_profiles"][0]

        self.assertEqual(
            entry["shortcut_gain_log"], cold_profile["shortcut_gain"]
        )
        self.assertEqual(entry["coverage"], 5 / 6)
        self.assertEqual(entry["horizon"], 12)
        self.assertEqual(entry["tolerance"], 0.5)
        self.assertEqual(entry["cost_unit"], "flop_estimate")
        self.assertEqual(entry["claim_status"], "candidate_reducibility")
        self.assertIn("one outlier is retained", entry["validity_scope"])
        self.assertFalse(entry["region_spec"]["replication_opened"])

    def test_localization_separates_position_from_horizon(self) -> None:
        axes = {
            axis["axis_id"]: axis
            for axis in self.protocol["localization_design"]["ordered_axes"]
        }
        fixed_gap = axes["layer_position_fixed_gap_12"]["cells"]
        fixed_target = axes["horizon_fixed_target_layer_24"]["cells"]

        self.assertTrue(all(cell["horizon"] == 12 for cell in fixed_gap))
        self.assertTrue(
            all(cell["target_layer_index"] == 24 for cell in fixed_target)
        )
        unique_cells = {
            (cell["source_layer_index"], cell["target_layer_index"])
            for axis in axes.values()
            for cell in axis["cells"]
        }
        self.assertEqual(len(unique_cells), 9)
        self.assertIn((12, 24), unique_cells)

    def test_finding_policy_does_not_erase_nonpromoted_results(self) -> None:
        policy = self.protocol["finding_policy"]
        rules = self.protocol["localization_design"]["admission_rules"]

        self.assertTrue(all(policy.values()))
        self.assertTrue(all(rules.values()))
        self.assertTrue(rules["single_cell_candidate_allowed"])
        self.assertTrue(
            rules["exact_g4_candidate_retained_on_localization_failure"]
        )
        self.assertTrue(rules["negative_and_uncertain_boundaries_required"])

    def test_every_execution_and_external_mutation_authority_is_false(self) -> None:
        self.assertTrue(
            all(value is False for value in self.protocol["authorization"].values())
        )
        self.assertEqual(
            self.protocol["promotion_gate"]["g5_scientific_gate_status"],
            "not_run",
        )
        self.assertEqual(
            self.protocol["promotion_gate"]["claim_disposition"], "blocked"
        )

    def test_authorization_or_claim_upgrade_is_rejected(self) -> None:
        authorized = copy.deepcopy(self.protocol)
        authorized["authorization"]["model_load_authorized"] = True
        with self.assertRaisesRegex(ValueError, "cannot authorize"):
            self.validate(authorized)

        upgraded = copy.deepcopy(self.protocol)
        upgraded["candidate_entry_proposal"]["entry"][
            "claim_status"
        ] = "supported_reducibility"
        with self.assertRaisesRegex(ValueError, "must remain candidate"):
            self.validate(upgraded)

    def test_gain_coverage_and_axis_drift_are_rejected(self) -> None:
        gain_drift = copy.deepcopy(self.protocol)
        gain_drift["candidate_entry_proposal"]["entry"][
            "shortcut_gain_log"
        ] += 0.000001
        with self.assertRaisesRegex(ValueError, "gain or coverage"):
            self.validate(gain_drift)

        coverage_drift = copy.deepcopy(self.protocol)
        coverage_drift["candidate_entry_proposal"]["entry"]["coverage"] = 1.0
        with self.assertRaisesRegex(ValueError, "gain or coverage"):
            self.validate(coverage_drift)

        axis_drift = copy.deepcopy(self.protocol)
        axis_drift["localization_design"]["ordered_axes"][0]["cells"][0][
            "horizon"
        ] = 11
        with self.assertRaisesRegex(ValueError, "layer gap"):
            self.validate(axis_drift)

    def test_schema_is_closed_and_references_upstream_entry(self) -> None:
        schema = load_json(
            ROOT
            / "schemas"
            / "neural-reducibility-atlas-admission.v0.1.schema.json"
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
            schema["$defs"]["candidateProposal"]["properties"]["entry"]["$ref"],
            "https://structural-observability.local/schema/"
            "reducibility-atlas-entry.v0.1.json",
        )

    def test_source_bindings_match_merged_evidence_files(self) -> None:
        binding = self.protocol["source_bindings"]["systems_resonance"]
        self.assertEqual(
            binding["evidence_commit"],
            "cd8867fe8ceaf310240894c8d85ea2edff5e0a6b",
        )
        for artifact in binding["artifacts"]:
            self.assertEqual(
                sha256_file(ROOT / artifact["path"]), artifact["sha256"]
            )
            committed_bytes = subprocess.run(
                [
                    "git",
                    "show",
                    f"{binding['evidence_commit']}:{artifact['path']}",
                ],
                cwd=ROOT,
                check=True,
                capture_output=True,
            ).stdout
            self.assertEqual(
                hashlib.sha256(committed_bytes).hexdigest(),
                artifact["sha256"],
            )

    def test_full_cross_repository_validation_when_sibling_is_available(self) -> None:
        source_root = ROOT.parent / "structural-observability"
        if not (source_root / ".git").exists():
            self.skipTest("Structural Observability sibling is unavailable")

        summary = validate_admission_readiness(
            protocol_path=PROTOCOL_PATH,
            repo_root=ROOT,
            source_repo_root=source_root,
        )

        self.assertTrue(summary["valid"])
        self.assertTrue(summary["g4_package_replay_valid"])
        self.assertEqual(
            summary["structural_observability_source_revision"],
            "84b5361bc7391972f28c716e065d3ec550b2be75",
        )
        self.assertFalse(summary["upstream_admitted"])


if __name__ == "__main__":
    unittest.main()
