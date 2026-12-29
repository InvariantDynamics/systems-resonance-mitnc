from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import unittest

from system_resonance.contracts import (
    ComponentThreshold,
    EvidenceStage,
    MetricEstimate,
    ResonanceCertificate,
    ResonanceThresholds,
    ThresholdDirection,
)
from system_resonance.reducibility import (
    EPISODE_CLAIM_CLASSIFICATION,
    EpisodeDecision,
    OrderedAxis,
    REDUCIBILITY_GAIN_METHOD,
    REDUCIBILITY_GAIN_UNIT,
    ResonanceEpisode,
    atlas_reference_from_entry,
    evaluate_resonance_episode,
    load_reducibility_binding,
    validate_episode_record,
)


ROOT = Path(__file__).resolve().parents[1]
BINDING_PATH = ROOT / "protocols" / "reducibility-source-binding.v0.1.json"
ENTRY_PATH = (
    ROOT
    / "tests"
    / "fixtures"
    / "reducibility-atlas-entry.valid.v0.1.json"
)
EPISODE_PATH = (
    ROOT / "tests" / "fixtures" / "resonance-episode.valid.v0.1.json"
)


def estimate(
    value: float,
    *,
    unit: str = "unit",
    method: str = "test",
) -> MetricEstimate:
    return MetricEstimate(
        value=value,
        lower=value,
        upper=value,
        unit=unit,
        method=method,
    )


def threshold(
    value: float,
    *,
    unit: str = "unit",
    direction: ThresholdDirection = ThresholdDirection.MINIMUM,
) -> ComponentThreshold:
    return ComponentThreshold(
        direction=direction,
        value=value,
        unit=unit,
    )


class ReducibilityEpisodeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.binding = load_reducibility_binding(BINDING_PATH)
        cls.entry = json.loads(ENTRY_PATH.read_text(encoding="utf-8"))

    def make_certificate(
        self,
        *,
        evidence_stage: EvidenceStage = EvidenceStage.E1,
        gain: float = 1.2,
        gain_method: str = REDUCIBILITY_GAIN_METHOD,
    ) -> ResonanceCertificate:
        return ResonanceCertificate(
            task_gain=estimate(
                gain,
                unit=REDUCIBILITY_GAIN_UNIT,
                method=gain_method,
            ),
            dissipation=estimate(0.1),
            intervention_burden=estimate(0.1),
            component_stress={"layer_8": estimate(0.2)},
            return_probability=estimate(0.95),
            recovery_cost=estimate(0.2),
            structural_observability=estimate(0.95),
            boundary_confidence=estimate(0.9),
            evidence_stage=evidence_stage,
            validity_scope="Synthetic contract fixture only.",
            context={
                "reducibility_atlas_entry_id": "synthetic-pocket-001",
                "reducibility_trial_id": "synthetic-shortcut-trial-001",
                "system_id": "synthetic-layer-trajectory-001",
                "frame_id": "full-state-projection-v0.1",
                "query_id": "predict-next-layer-region-v0.1",
            },
        )

    def make_episode(
        self,
        *,
        entry: dict[str, object] | None = None,
        source_evidence_stage: EvidenceStage = EvidenceStage.E1,
        certificate: ResonanceCertificate | None = None,
    ) -> ResonanceEpisode:
        source_entry = self.entry if entry is None else entry
        reference = atlas_reference_from_entry(
            source_entry,
            binding=self.binding,
            source_evidence_stage=source_evidence_stage,
        )
        return ResonanceEpisode(
            episode_id="synthetic-episode-001",
            reducibility_atlas_reference=reference,
            ordered_axis=OrderedAxis(
                kind="layer_index",
                unit="transformer_layer",
                start=4,
                end=12,
                observation_count=9,
            ),
            certificate=(
                self.make_certificate()
                if certificate is None
                else certificate
            ),
            validity_scope="Synthetic layers 4 through 12 only.",
            provenance={
                "protocol_id": "reducibility-episode-fixture.v0.1",
                "producer": "tests.test_reducibility_episode",
                "source_record_ids": [
                    "synthetic-pocket-001",
                    "synthetic-shortcut-trial-001",
                ],
                "artifact_hashes": {
                    "synthetic-input": "a" * 64,
                },
            },
            limitations=(
                "This fixture validates a contract, not a scientific result.",
            ),
        )

    def passing_thresholds(self) -> ResonanceThresholds:
        return ResonanceThresholds(
            task_gain=threshold(
                1.0,
                unit=REDUCIBILITY_GAIN_UNIT,
            ),
            dissipation=threshold(
                0.2,
                direction=ThresholdDirection.MAXIMUM,
            ),
            intervention_burden=threshold(
                0.2,
                direction=ThresholdDirection.MAXIMUM,
            ),
            component_stress={
                "layer_8": threshold(
                    0.5,
                    direction=ThresholdDirection.MAXIMUM,
                )
            },
            return_probability=threshold(0.8),
            recovery_cost=threshold(
                0.4,
                direction=ThresholdDirection.MAXIMUM,
            ),
            structural_observability=threshold(0.9),
            boundary_confidence=threshold(0.75),
        )

    def test_source_binding_is_noncanonical_and_positive_only(self) -> None:
        self.assertEqual(
            self.binding["binding_status"],
            "compatibility_binding_not_canonicalization",
        )
        self.assertEqual(
            set(self.binding["accepted_claim_statuses"]),
            {"candidate_reducibility", "supported_reducibility"},
        )
        self.assertTrue(
            self.binding["binding_policy"][
                "failed_shortcut_search_not_global_irreducibility"
            ]
        )
        self.assertEqual(
            self.binding["maximum_source_evidence_stage"],
            "E1",
        )

    def test_episode_round_trip_is_bound_to_exact_atlas_entry(self) -> None:
        record = self.make_episode().to_record()
        reconstructed = ResonanceEpisode.from_record(record)
        validation = validate_episode_record(
            record,
            binding=self.binding,
            atlas_entry=self.entry,
        )

        self.assertEqual(reconstructed.to_record(), record)
        self.assertTrue(validation["valid"])
        self.assertFalse(
            validation["general_system_resonance_claim_authorized"]
        )
        self.assertEqual(
            record["claim_classification"],
            EPISODE_CLAIM_CLASSIFICATION,
        )

    def test_checked_in_episode_fixture_validates_end_to_end(self) -> None:
        record = json.loads(EPISODE_PATH.read_text(encoding="utf-8"))

        validation = validate_episode_record(
            record,
            binding=self.binding,
            atlas_entry=self.entry,
        )

        self.assertTrue(validation["valid"])
        self.assertEqual(validation["atlas_entry_id"], "synthetic-pocket-001")

    def test_supported_reducibility_and_certificate_pass_make_candidate(
        self,
    ) -> None:
        result = evaluate_resonance_episode(
            self.make_episode(),
            self.passing_thresholds(),
        )

        self.assertEqual(
            result.decision,
            EpisodeDecision.RESONANCE_EPISODE_CANDIDATE,
        )

    def test_candidate_reducibility_does_not_promote_episode(self) -> None:
        entry = deepcopy(self.entry)
        entry["claim_status"] = "candidate_reducibility"
        result = evaluate_resonance_episode(
            self.make_episode(entry=entry),
            self.passing_thresholds(),
        )

        self.assertEqual(
            result.decision,
            EpisodeDecision.CANDIDATE_REDUCIBILITY_ONLY,
        )

    def test_missing_positive_atlas_status_blocks_episode(self) -> None:
        entry = deepcopy(self.entry)
        entry["claim_status"] = "no_observed_shortcut"

        with self.assertRaisesRegex(ValueError, "positive reducibility"):
            self.make_episode(entry=entry)

    def test_task_gain_must_be_computational_reducibility_gain(self) -> None:
        certificate = self.make_certificate(gain_method="generic_task_gain")

        with self.assertRaisesRegex(
            ValueError,
            "bound to computational reducibility gain",
        ):
            self.make_episode(certificate=certificate)

    def test_episode_cannot_exceed_source_evidence_stage(self) -> None:
        certificate = self.make_certificate(evidence_stage=EvidenceStage.E2)

        with self.assertRaisesRegex(
            ValueError,
            "cannot exceed reducibility evidence",
        ):
            self.make_episode(certificate=certificate)

    def test_binding_ceiling_blocks_unattested_scientific_stage(self) -> None:
        with self.assertRaisesRegex(
            ValueError,
            "exceeds the binding ceiling",
        ):
            self.make_episode(
                source_evidence_stage=EvidenceStage.E2,
                certificate=self.make_certificate(
                    evidence_stage=EvidenceStage.E2
                ),
            )

    def test_stringified_numeric_entry_is_rejected(self) -> None:
        entry = deepcopy(self.entry)
        entry["shortcut_gain_log"] = "1.2"

        with self.assertRaisesRegex(ValueError, "must be a number"):
            self.make_episode(entry=entry)

    def test_atlas_hash_drift_is_rejected(self) -> None:
        record = self.make_episode().to_record()
        record["reducibility_atlas_reference"]["atlas_entry_sha256"] = "b" * 64

        with self.assertRaisesRegex(ValueError, "does not match atlas entry"):
            validate_episode_record(
                record,
                binding=self.binding,
                atlas_entry=self.entry,
            )

    def test_noninteger_order_and_horizon_are_rejected(self) -> None:
        record = self.make_episode().to_record()
        record["ordered_axis"]["observation_count"] = 9.5
        with self.assertRaisesRegex(ValueError, "must be an integer"):
            ResonanceEpisode.from_record(record)

        entry = deepcopy(self.entry)
        entry["horizon"] = 8.5
        with self.assertRaisesRegex(ValueError, "must be an integer"):
            self.make_episode(entry=entry)

    def test_schema_is_closed_and_reuses_certificate_contract(self) -> None:
        schema = json.loads(
            (
                ROOT / "schemas" / "resonance-episode.v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )

        self.assertFalse(schema["additionalProperties"])
        self.assertFalse(
            schema["$defs"]["reducibilityAtlasReference"][
                "additionalProperties"
            ]
        )
        self.assertEqual(
            schema["properties"]["certificate"]["$ref"],
            "resonance-certificate.v0.1.schema.json",
        )


if __name__ == "__main__":
    unittest.main()
