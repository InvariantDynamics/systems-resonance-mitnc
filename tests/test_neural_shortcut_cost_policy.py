from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from system_resonance.neural_shortcut_cost_policy import (
    _validate_planning_reference,
    _validate_source_ledger,
    validate_protocol,
)

ROOT = Path(__file__).resolve().parents[1]
PRODUCER_ROOT = ROOT.parent / "neural-geometry"
PROTOCOL_PATH = (
    ROOT
    / "protocols"
    / "neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.2.json"
)
SCHEMA_PATH = ROOT / "schemas" / "neural-shortcut-trial-cost-profile.v0.2.schema.json"
PLANNING_PATH = (
    ROOT
    / "artifacts"
    / "reference"
    / "neural-geometry-pythia410m-g4-cost-planning.v0.1.json"
)
SOURCE_LEDGER_PATH = Path(
    "$NG_LAB_ROOT/system-resonance/g3r/"
    "2026-08-01-pythia410m-g3r-v0.1-hardened/cost/cost_ledger.json"
)


class NeuralShortcutCostPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.protocol = json.loads(PROTOCOL_PATH.read_text(encoding="utf-8"))
        cls.planning = json.loads(PLANNING_PATH.read_text(encoding="utf-8"))

    def validate(
        self,
        protocol: dict | None = None,
        *,
        source_ledger: Path | None = None,
    ) -> dict:
        return validate_protocol(
            self.protocol if protocol is None else protocol,
            protocol_path=PROTOCOL_PATH,
            repo_root=ROOT,
            producer_repo_root=PRODUCER_ROOT,
            source_cost_ledger_path=source_ledger,
        )

    def test_valid_correction_freezes_two_profiles_without_execution(self) -> None:
        result = self.validate()

        self.assertTrue(result["valid"])
        self.assertFalse(result["execution_authorized"])
        self.assertFalse(result["cost_planning"]["source_cost_ledger_verified"])
        self.assertEqual(
            result["cost_planning"]["selected_recurring_query_count"],
            60,
        )
        self.assertEqual(
            result["resource_profiles"],
            [
                {
                    "profile_id": "cold_start_fully_burdened_recurring_60",
                    "query_count": 60,
                },
                {
                    "profile_id": "independent_upstream_byproduct_incremental_6",
                    "query_count": 6,
                },
            ],
        )
        self.assertFalse(result["inspection_scope"]["model_loaded"])
        self.assertFalse(result["inspection_scope"]["primary_or_replication_opened"])

    @unittest.skipUnless(
        SOURCE_LEDGER_PATH.is_file(),
        "workstation-local G3R ledger is unavailable",
    )
    def test_local_source_ledger_can_be_reverified(self) -> None:
        result = self.validate(source_ledger=SOURCE_LEDGER_PATH)

        self.assertTrue(result["valid"])
        self.assertTrue(result["cost_planning"]["source_cost_ledger_verified"])
        self.assertFalse(result["execution_authorized"])

    def test_cold_start_horizon_is_preoutcome_and_arithmetically_derived(self) -> None:
        planning = self.planning
        boundary = planning["analytic_cost_boundary"]
        horizon = planning["pre_outcome_horizon_selection"]

        self.assertEqual(
            boundary["minimum_target_generation_to_six_query_baseline_ratio"],
            4.0,
        )
        self.assertFalse(boundary["six_query_fully_burdened_positive_gain_feasible"])
        self.assertEqual(horizon["candidate_query_counts"], [6, 60, 600])
        self.assertEqual(horizon["selected_recurring_query_count"], 60)
        self.assertFalse(horizon["selection_uses_shortcut_outcomes"])

    def test_protocol_rejects_posthoc_horizon_change(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["recurring_workload_contract"]["query_count"] = 600

        with self.assertRaisesRegex(ValueError, "workload arithmetic"):
            self.validate(changed)

    def test_protocol_rejects_performance_extrapolation_from_cost_horizon(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["recurring_workload_contract"][
            "performance_extrapolation_to_60_queries_forbidden"
        ] = False

        with self.assertRaisesRegex(ValueError, "safeguard"):
            self.validate(changed)

    def test_byproduct_profile_requires_all_24_independent_records(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["byproduct_eligibility_contract"][
            "eligible_training_and_calibration_group_count"
        ] = 23

        with self.assertRaisesRegex(ValueError, "allocation drifted"):
            self.validate(changed)

        changed = copy.deepcopy(self.protocol)
        changed["byproduct_eligibility_contract"][
            "groupwise_partial_eligibility_authorized"
        ] = True
        with self.assertRaisesRegex(ValueError, "partial byproduct"):
            self.validate(changed)

    def test_byproduct_zero_marginal_cost_never_hides_cold_start_cost(self) -> None:
        vector = self.protocol["cost_vector_policy"]
        eligibility = self.protocol["byproduct_eligibility_contract"]

        self.assertEqual(
            eligibility["marginal_source_acquisition_allocation_fraction"],
            0.0,
        )
        self.assertEqual(
            eligibility["cold_start_reference_allocation_fraction"],
            1.0,
        )
        self.assertTrue(vector["both_profiles_must_be_reported"])
        self.assertTrue(
            vector[
                "cold_start_profile_cannot_be_suppressed_when_byproduct_profile_is_eligible"
            ]
        )
        self.assertTrue(vector["profile_costs_cannot_be_scalar_averaged_or_blended"])

    def test_any_execution_authorization_is_rejected(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["execution_boundary"]["model_load_authorized"] = True

        with self.assertRaisesRegex(ValueError, "cannot authorize execution"):
            self.validate(changed)

    def test_candidate_language_must_name_the_resource_profile(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["profile_specific_gates"][
            "candidate_language_must_name_resource_profile"
        ] = False

        with self.assertRaisesRegex(ValueError, "resource profile"):
            self.validate(changed)

    def test_planning_reference_rejects_six_query_arithmetic_rewrite(self) -> None:
        changed = copy.deepcopy(self.planning)
        changed["analytic_cost_boundary"][
            "minimum_target_generation_to_six_query_baseline_ratio"
        ] = 1.0

        with self.assertRaisesRegex(ValueError, "six-query cost boundary"):
            _validate_planning_reference(
                changed,
                repo_root=ROOT,
                source_cost_ledger_path=None,
            )

    def test_source_ledger_rejects_cost_value_drift(self) -> None:
        observed = self.planning["observed_planning_values"]
        components = {
            "baseline_execution": observed["baseline_execution_flops_per_group"],
            "baseline_verification": observed["baseline_verification_flops_per_group"],
            "shortcut_frame_construction": observed[
                "shortcut_frame_construction_flops_per_group"
            ],
        }
        entries = []
        for group_id in ("g3r-a", "g3r-b"):
            for component, flop_estimate in components.items():
                entries.append(
                    {
                        "group_id": group_id,
                        "component": component,
                        "executed": True,
                        "flop_estimate": flop_estimate,
                    }
                )
        changed = {
            "schema_version": "sno.system_resonance_cost_ledger.v0.1",
            "estimator_version": self.planning["source"]["g3r_estimator_version"],
            "dry_run_cost_values_claim_bearing": False,
            "entries": entries,
        }
        changed["entries"][0]["flop_estimate"] += 1

        with self.assertRaisesRegex(ValueError, "baseline execution cost drift"):
            _validate_source_ledger(
                changed,
                expected_estimator=self.planning["source"]["g3r_estimator_version"],
                expected_observed=self.planning["observed_planning_values"],
            )

    def test_base_protocol_hash_drift_is_rejected(self) -> None:
        changed = copy.deepcopy(self.protocol)
        changed["base_protocol_binding"]["sha256"] = "0" * 64

        with self.assertRaisesRegex(ValueError, "base protocol hash drift"):
            self.validate(changed)

    def test_schema_is_closed_at_every_object_definition(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))

        self.assertFalse(schema["additionalProperties"])
        object_defs = [
            value for value in schema["$defs"].values() if value.get("type") == "object"
        ]
        self.assertGreaterEqual(len(object_defs), 9)
        self.assertTrue(
            all(value.get("additionalProperties") is False for value in object_defs)
        )


if __name__ == "__main__":
    unittest.main()
