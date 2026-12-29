"""Reducibility-first contracts for System Resonance episodes.

The canonical reducibility semantics remain owned by the sibling
``structural-observability`` repository. This module is a hash-bound
compatibility adapter. It does not redefine global computational
irreducibility or admit new reducibility-atlas entries.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from enum import Enum
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
from typing import Any, Mapping

from .contracts import (
    CertificateDecision,
    CertificateEvaluation,
    EvidenceStage,
    MetricEstimate,
    ResonanceCertificate,
    ResonanceThresholds,
    evaluate_certificate,
)


REDUCIBILITY_GAIN_UNIT = "dimensionless_log_cost_ratio"
REDUCIBILITY_GAIN_METHOD = (
    "observer_relative_computational_reducibility_gain"
)
EPISODE_SCHEMA_VERSION = "resonance-episode.v0.1"
EPISODE_CLAIM_CLASSIFICATION = (
    "resonance_episode_candidate_not_general_system_resonance"
)

_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_GIT_REVISION = re.compile(r"^[0-9a-f]{40}(?:[0-9a-f]{24})?$")
_ATLAS_ENTRY_KEYS = {
    "entry_id",
    "trial_id",
    "system_id",
    "frame_id",
    "query_id",
    "region_spec",
    "horizon",
    "tolerance",
    "error_metric",
    "cost_unit",
    "shortcut_gain_log",
    "coverage",
    "claim_status",
    "validity_scope",
    "evidence_artifact",
}
_REFERENCE_KEYS = {
    "binding_id",
    "source_repository",
    "source_revision",
    "source_schema_id",
    "source_schema_sha256",
    "atlas_entry_sha256",
    "entry_id",
    "trial_id",
    "system_id",
    "frame_id",
    "query_id",
    "region_spec",
    "horizon",
    "tolerance",
    "error_metric",
    "cost_unit",
    "shortcut_gain_log",
    "coverage",
    "claim_status",
    "validity_scope",
    "evidence_artifact",
    "source_evidence_stage",
}
_BINDING_KEYS = {
    "schema_version",
    "binding_id",
    "binding_status",
    "claim_classification",
    "source_repository",
    "source_revision",
    "source_files",
    "accepted_atlas_schema",
    "accepted_claim_statuses",
    "maximum_source_evidence_stage",
    "binding_policy",
    "claims_not_supported",
}
_EPISODE_KEYS = {
    "schema_version",
    "episode_id",
    "claim_classification",
    "reducibility_atlas_reference",
    "ordered_axis",
    "certificate",
    "validity_scope",
    "provenance",
    "limitations",
}
_CERTIFICATE_KEYS = {
    "task_gain",
    "dissipation",
    "intervention_burden",
    "component_stress",
    "return_probability",
    "recovery_cost",
    "structural_observability",
    "boundary_confidence",
    "evidence_stage",
    "validity_scope",
    "context",
}
_METRIC_KEYS = {"value", "lower", "upper", "unit", "method"}
_AXIS_KEYS = {
    "kind",
    "unit",
    "start",
    "end",
    "observation_count",
}
_PROVENANCE_KEYS = {
    "protocol_id",
    "producer",
    "source_record_ids",
    "artifact_hashes",
}
_POSITIVE_STATUSES = {
    "candidate_reducibility",
    "supported_reducibility",
}
_AXIS_KINDS = {
    "actual_time",
    "layer_index",
    "token_index",
    "checkpoint",
    "training_step",
    "intervention_step",
    "graph_region_sequence",
}
_EVIDENCE_ORDER = {
    EvidenceStage.E0: 0,
    EvidenceStage.E1: 1,
    EvidenceStage.E2: 2,
    EvidenceStage.E3: 3,
    EvidenceStage.E4: 4,
    EvidenceStage.E5: 5,
}


class EpisodeDecision(str, Enum):
    """Claim disposition after the reducibility and certificate gates."""

    RESONANCE_EPISODE_CANDIDATE = "resonance_episode_candidate"
    CANDIDATE_REDUCIBILITY_ONLY = "candidate_reducibility_only"
    NOT_A_CANDIDATE = "not_a_candidate_under_declared_protocol"
    ABSTAIN = "abstain_due_to_threshold_uncertainty"


@dataclass(frozen=True)
class ReducibilityAtlasReference:
    """A hash-bound summary of one positive upstream atlas entry."""

    binding_id: str
    source_repository: str
    source_revision: str
    source_schema_id: str
    source_schema_sha256: str
    atlas_entry_sha256: str
    entry_id: str
    trial_id: str
    system_id: str
    frame_id: str
    query_id: str
    region_spec: Mapping[str, Any]
    horizon: int
    tolerance: float
    error_metric: str
    cost_unit: str
    shortcut_gain_log: float
    coverage: float
    claim_status: str
    validity_scope: str
    evidence_artifact: str
    source_evidence_stage: EvidenceStage

    def __post_init__(self) -> None:
        for name in (
            "binding_id",
            "source_repository",
            "source_schema_id",
            "entry_id",
            "trial_id",
            "system_id",
            "frame_id",
            "query_id",
            "error_metric",
            "cost_unit",
            "validity_scope",
            "evidence_artifact",
        ):
            _require_text(name, getattr(self, name))
        if not _GIT_REVISION.fullmatch(self.source_revision):
            raise ValueError("source_revision must be a Git commit hash")
        for name in ("source_schema_sha256", "atlas_entry_sha256"):
            _require_sha256(name, getattr(self, name))
        if not self.region_spec:
            raise ValueError("region_spec must be a non-empty mapping")
        if self.horizon < 1:
            raise ValueError("horizon must be at least 1")
        _require_nonnegative("tolerance", self.tolerance)
        if not math.isfinite(self.shortcut_gain_log):
            raise ValueError("shortcut_gain_log must be finite")
        if self.shortcut_gain_log <= 0:
            raise ValueError(
                "a resonance episode requires positive shortcut gain"
            )
        _require_probability("coverage", self.coverage)
        if self.claim_status not in _POSITIVE_STATUSES:
            raise ValueError(
                "a resonance episode requires a positive atlas status"
            )

    @classmethod
    def from_record(
        cls,
        record: Mapping[str, Any],
    ) -> "ReducibilityAtlasReference":
        _require_exact_keys(record, _REFERENCE_KEYS, "atlas reference")
        horizon = _integer(record["horizon"], "horizon")
        return cls(
            binding_id=_text(record["binding_id"], "binding_id"),
            source_repository=_text(
                record["source_repository"],
                "source_repository",
            ),
            source_revision=_text(
                record["source_revision"],
                "source_revision",
            ),
            source_schema_id=_text(
                record["source_schema_id"],
                "source_schema_id",
            ),
            source_schema_sha256=_text(
                record["source_schema_sha256"],
                "source_schema_sha256",
            ),
            atlas_entry_sha256=_text(
                record["atlas_entry_sha256"],
                "atlas_entry_sha256",
            ),
            entry_id=_text(record["entry_id"], "entry_id"),
            trial_id=_text(record["trial_id"], "trial_id"),
            system_id=_text(record["system_id"], "system_id"),
            frame_id=_text(record["frame_id"], "frame_id"),
            query_id=_text(record["query_id"], "query_id"),
            region_spec=_mapping(record["region_spec"], "region_spec"),
            horizon=horizon,
            tolerance=_number(record["tolerance"], "tolerance"),
            error_metric=_text(record["error_metric"], "error_metric"),
            cost_unit=_text(record["cost_unit"], "cost_unit"),
            shortcut_gain_log=_number(
                record["shortcut_gain_log"],
                "shortcut_gain_log",
            ),
            coverage=_number(record["coverage"], "coverage"),
            claim_status=_text(record["claim_status"], "claim_status"),
            validity_scope=_text(
                record["validity_scope"],
                "validity_scope",
            ),
            evidence_artifact=_text(
                record["evidence_artifact"],
                "evidence_artifact",
            ),
            source_evidence_stage=EvidenceStage(
                record["source_evidence_stage"]
            ),
        )

    def to_record(self) -> dict[str, Any]:
        return {
            "binding_id": self.binding_id,
            "source_repository": self.source_repository,
            "source_revision": self.source_revision,
            "source_schema_id": self.source_schema_id,
            "source_schema_sha256": self.source_schema_sha256,
            "atlas_entry_sha256": self.atlas_entry_sha256,
            "entry_id": self.entry_id,
            "trial_id": self.trial_id,
            "system_id": self.system_id,
            "frame_id": self.frame_id,
            "query_id": self.query_id,
            "region_spec": dict(self.region_spec),
            "horizon": self.horizon,
            "tolerance": self.tolerance,
            "error_metric": self.error_metric,
            "cost_unit": self.cost_unit,
            "shortcut_gain_log": self.shortcut_gain_log,
            "coverage": self.coverage,
            "claim_status": self.claim_status,
            "validity_scope": self.validity_scope,
            "evidence_artifact": self.evidence_artifact,
            "source_evidence_stage": self.source_evidence_stage.value,
        }


@dataclass(frozen=True)
class OrderedAxis:
    """The declared order over which a reducibility pocket is observed."""

    kind: str
    unit: str
    start: float
    end: float
    observation_count: int

    def __post_init__(self) -> None:
        if self.kind not in _AXIS_KINDS:
            raise ValueError(
                f"ordered axis kind must be one of {sorted(_AXIS_KINDS)}"
            )
        _require_text("axis unit", self.unit)
        for name in ("start", "end"):
            if not math.isfinite(getattr(self, name)):
                raise ValueError(f"axis {name} must be finite")
        if self.end <= self.start:
            raise ValueError("axis end must be greater than start")
        if self.observation_count < 2:
            raise ValueError("an episode requires at least two observations")

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> "OrderedAxis":
        _require_exact_keys(record, _AXIS_KEYS, "ordered_axis")
        observation_count = _integer(
            record["observation_count"],
            "observation_count",
        )
        return cls(
            kind=_text(record["kind"], "ordered_axis.kind"),
            unit=_text(record["unit"], "ordered_axis.unit"),
            start=_number(record["start"], "ordered_axis.start"),
            end=_number(record["end"], "ordered_axis.end"),
            observation_count=observation_count,
        )

    def to_record(self) -> dict[str, Any]:
        return {
            "kind": self.kind,
            "unit": self.unit,
            "start": self.start,
            "end": self.end,
            "observation_count": self.observation_count,
        }


@dataclass(frozen=True)
class ResonanceEpisode:
    """A bounded episode that qualifies one positive reducibility pocket."""

    episode_id: str
    reducibility_atlas_reference: ReducibilityAtlasReference
    ordered_axis: OrderedAxis
    certificate: ResonanceCertificate
    validity_scope: str
    provenance: Mapping[str, Any]
    limitations: tuple[str, ...]
    claim_classification: str = EPISODE_CLAIM_CLASSIFICATION
    schema_version: str = EPISODE_SCHEMA_VERSION

    def __post_init__(self) -> None:
        _require_text("episode_id", self.episode_id)
        _require_text("validity_scope", self.validity_scope)
        if self.schema_version != EPISODE_SCHEMA_VERSION:
            raise ValueError("unsupported resonance episode schema")
        if self.claim_classification != EPISODE_CLAIM_CLASSIFICATION:
            raise ValueError("invalid resonance episode claim classification")
        _validate_provenance(self.provenance)
        if not self.limitations or any(
            not isinstance(item, str) or not item.strip()
            for item in self.limitations
        ):
            raise ValueError("limitations must contain non-empty strings")
        reference = self.reducibility_atlas_reference
        if (
            _EVIDENCE_ORDER[self.certificate.evidence_stage]
            > _EVIDENCE_ORDER[reference.source_evidence_stage]
        ):
            raise ValueError(
                "episode evidence stage cannot exceed reducibility evidence"
            )
        task_gain = self.certificate.task_gain
        if task_gain.unit != REDUCIBILITY_GAIN_UNIT:
            raise ValueError(
                "task_gain must use the computational reducibility unit"
            )
        if task_gain.method != REDUCIBILITY_GAIN_METHOD:
            raise ValueError(
                "task_gain must be bound to computational reducibility gain"
            )
        if not math.isclose(
            task_gain.value,
            reference.shortcut_gain_log,
            rel_tol=0.0,
            abs_tol=1e-12,
        ):
            raise ValueError(
                "task_gain value must equal the bound shortcut gain"
            )
        if not (
            task_gain.lower
            <= reference.shortcut_gain_log
            <= task_gain.upper
        ):
            raise ValueError(
                "task_gain interval must contain the bound shortcut gain"
            )
        required_context = {
            "reducibility_atlas_entry_id": reference.entry_id,
            "reducibility_trial_id": reference.trial_id,
            "system_id": reference.system_id,
            "frame_id": reference.frame_id,
            "query_id": reference.query_id,
        }
        for key, expected in required_context.items():
            if self.certificate.context.get(key) != expected:
                raise ValueError(
                    f"certificate context {key} must match atlas reference"
                )

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> "ResonanceEpisode":
        _require_exact_keys(record, _EPISODE_KEYS, "resonance episode")
        limitations = record["limitations"]
        if not isinstance(limitations, list):
            raise ValueError("limitations must be a list")
        return cls(
            schema_version=_text(
                record["schema_version"],
                "schema_version",
            ),
            episode_id=_text(record["episode_id"], "episode_id"),
            claim_classification=_text(
                record["claim_classification"],
                "claim_classification",
            ),
            reducibility_atlas_reference=(
                ReducibilityAtlasReference.from_record(
                    _mapping(
                        record["reducibility_atlas_reference"],
                        "reducibility_atlas_reference",
                    )
                )
            ),
            ordered_axis=OrderedAxis.from_record(
                _mapping(record["ordered_axis"], "ordered_axis")
            ),
            certificate=_certificate_from_record(
                _mapping(record["certificate"], "certificate")
            ),
            validity_scope=_text(
                record["validity_scope"],
                "validity_scope",
            ),
            provenance=_mapping(record["provenance"], "provenance"),
            limitations=tuple(limitations),
        )

    def to_record(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "episode_id": self.episode_id,
            "claim_classification": self.claim_classification,
            "reducibility_atlas_reference": (
                self.reducibility_atlas_reference.to_record()
            ),
            "ordered_axis": self.ordered_axis.to_record(),
            "certificate": self.certificate.to_record(),
            "validity_scope": self.validity_scope,
            "provenance": dict(self.provenance),
            "limitations": list(self.limitations),
        }


@dataclass(frozen=True)
class ResonanceEpisodeEvaluation:
    decision: EpisodeDecision
    claim_label: str
    certificate_evaluation: CertificateEvaluation
    reducibility_claim_status: str

    def to_record(self) -> dict[str, Any]:
        return {
            "decision": self.decision.value,
            "claim_label": self.claim_label,
            "reducibility_claim_status": self.reducibility_claim_status,
            "certificate_evaluation": (
                self.certificate_evaluation.to_record()
            ),
        }


def evaluate_resonance_episode(
    episode: ResonanceEpisode,
    thresholds: ResonanceThresholds,
) -> ResonanceEpisodeEvaluation:
    """Evaluate the certificate only after positive reducibility is bound."""

    certificate_evaluation = evaluate_certificate(
        episode.certificate,
        thresholds,
    )
    if certificate_evaluation.decision is CertificateDecision.THRESHOLD_FAIL:
        decision = EpisodeDecision.NOT_A_CANDIDATE
        claim_label = "reducibility_pocket_present_but_qualification_failed"
    elif certificate_evaluation.decision is CertificateDecision.ABSTAIN:
        decision = EpisodeDecision.ABSTAIN
        claim_label = "reducibility_pocket_present_but_episode_uncertain"
    elif (
        episode.reducibility_atlas_reference.claim_status
        == "supported_reducibility"
    ):
        decision = EpisodeDecision.RESONANCE_EPISODE_CANDIDATE
        claim_label = (
            "bounded_resonance_episode_candidate_under_declared_protocol"
        )
    else:
        decision = EpisodeDecision.CANDIDATE_REDUCIBILITY_ONLY
        claim_label = "episode_blocked_pending_supported_reducibility"
    return ResonanceEpisodeEvaluation(
        decision=decision,
        claim_label=claim_label,
        certificate_evaluation=certificate_evaluation,
        reducibility_claim_status=(
            episode.reducibility_atlas_reference.claim_status
        ),
    )


def load_reducibility_binding(
    path: Path,
    *,
    source_repo_root: Path | None = None,
) -> dict[str, Any]:
    """Load a source binding and optionally verify the pinned sibling files."""

    record = json.loads(path.read_text(encoding="utf-8"))
    binding = _mapping(record, "reducibility binding")
    _require_exact_keys(binding, _BINDING_KEYS, "reducibility binding")
    if (
        binding["schema_version"]
        != "system-resonance.reducibility-source-binding.v0.1"
    ):
        raise ValueError("unsupported reducibility binding schema")
    if binding["binding_status"] != "compatibility_binding_not_canonicalization":
        raise ValueError("invalid reducibility binding status")
    if (
        binding["claim_classification"]
        != "source_contract_binding_not_reducibility_evidence"
    ):
        raise ValueError("binding cannot classify itself as evidence")
    for name in ("binding_id", "source_repository"):
        _text(binding[name], name)
    source_revision = _text(
        binding["source_revision"],
        "source_revision",
    )
    if not _GIT_REVISION.fullmatch(source_revision):
        raise ValueError("source_revision must be a Git commit hash")
    accepted = _mapping(
        binding["accepted_atlas_schema"],
        "accepted_atlas_schema",
    )
    _require_exact_keys(
        accepted,
        {"schema_id", "path", "sha256"},
        "accepted_atlas_schema",
    )
    accepted_schema_id = _text(accepted["schema_id"], "accepted schema id")
    if not accepted_schema_id.startswith("https://"):
        raise ValueError("accepted schema id must be an HTTPS identifier")
    accepted_path = _safe_relative_path(
        _text(accepted["path"], "accepted schema path")
    )
    accepted_sha256 = _text(
        accepted["sha256"],
        "accepted schema sha256",
    )
    _require_sha256("accepted schema sha256", accepted_sha256)
    statuses = binding["accepted_claim_statuses"]
    if not isinstance(statuses, list) or set(statuses) != _POSITIVE_STATUSES:
        raise ValueError("binding must accept exactly the positive statuses")
    maximum_source_evidence_stage = EvidenceStage(
        binding["maximum_source_evidence_stage"]
    )
    if maximum_source_evidence_stage is not EvidenceStage.E1:
        raise ValueError(
            "the v0.1 source binding must remain capped at E1"
        )
    policy = _mapping(binding["binding_policy"], "binding_policy")
    expected_policy = {
        "upstream_contract_reference_only",
        "upstream_schema_not_forked",
        "positive_atlas_entry_required",
        "task_gain_bound_to_shortcut_gain",
        "missing_or_negative_entry_blocks_episode",
        "failed_shortcut_search_not_global_irreducibility",
    }
    _require_exact_keys(policy, expected_policy, "binding_policy")
    if not all(value is True for value in policy.values()):
        raise ValueError("every reducibility binding safeguard must be true")
    source_files = binding["source_files"]
    if not isinstance(source_files, list) or len(source_files) < 3:
        raise ValueError("binding requires at least three source files")
    seen_paths = set()
    seen_roles = set()
    canonical_schema_source: Mapping[str, Any] | None = None
    for index, value in enumerate(source_files):
        source_file = _mapping(value, f"source_files[{index}]")
        _require_exact_keys(
            source_file,
            {"role", "path", "sha256"},
            f"source_files[{index}]",
        )
        role = _text(source_file["role"], "source file role")
        if role in seen_roles:
            raise ValueError("source file roles must be unique")
        seen_roles.add(role)
        relative_path = _safe_relative_path(
            _text(source_file["path"], "source file path")
        )
        if relative_path in seen_paths:
            raise ValueError("source file paths must be unique")
        seen_paths.add(relative_path)
        digest = _text(source_file["sha256"], "source file sha256")
        _require_sha256("source file sha256", digest)
        if role == "canonical_atlas_entry_schema":
            canonical_schema_source = source_file
    required_roles = {
        "canonical_atlas_entry_schema",
        "formal_reducibility_specification",
        "typed_reducibility_implementation",
    }
    if seen_roles != required_roles:
        raise ValueError(
            "binding source roles must be exactly "
            f"{sorted(required_roles)}"
        )
    if (
        canonical_schema_source is None
        or canonical_schema_source["path"] != accepted_path
        or canonical_schema_source["sha256"] != accepted_sha256
    ):
        raise ValueError(
            "accepted atlas schema must match the canonical source file"
        )
    claims = binding["claims_not_supported"]
    if (
        not isinstance(claims, list)
        or not claims
        or any(not isinstance(claim, str) or not claim.strip() for claim in claims)
    ):
        raise ValueError("binding must declare unsupported claims")
    if source_repo_root is not None:
        _verify_source_binding(binding, source_repo_root)
    return dict(binding)


def atlas_reference_from_entry(
    entry: Mapping[str, Any],
    *,
    binding: Mapping[str, Any],
    source_evidence_stage: EvidenceStage,
) -> ReducibilityAtlasReference:
    """Bind a positive upstream atlas entry without redefining its schema."""

    _require_exact_keys(entry, _ATLAS_ENTRY_KEYS, "reducibility atlas entry")
    claim_status = _text(entry["claim_status"], "claim_status")
    if claim_status not in set(binding["accepted_claim_statuses"]):
        raise ValueError(
            "only positive reducibility atlas entries can bind an episode"
    )
    horizon = _integer(entry["horizon"], "horizon")
    maximum_source_evidence_stage = EvidenceStage(
        binding["maximum_source_evidence_stage"]
    )
    if (
        _EVIDENCE_ORDER[source_evidence_stage]
        > _EVIDENCE_ORDER[maximum_source_evidence_stage]
    ):
        raise ValueError(
            "source evidence stage exceeds the binding ceiling"
        )
    accepted = _mapping(
        binding["accepted_atlas_schema"],
        "accepted_atlas_schema",
    )
    return ReducibilityAtlasReference(
        binding_id=_text(binding["binding_id"], "binding_id"),
        source_repository=_text(
            binding["source_repository"],
            "source_repository",
        ),
        source_revision=_text(
            binding["source_revision"],
            "source_revision",
        ),
        source_schema_id=_text(
            accepted["schema_id"],
            "accepted schema id",
        ),
        source_schema_sha256=_text(
            accepted["sha256"],
            "accepted schema sha256",
        ),
        atlas_entry_sha256=canonical_sha256(entry),
        entry_id=_text(entry["entry_id"], "entry_id"),
        trial_id=_text(entry["trial_id"], "trial_id"),
        system_id=_text(entry["system_id"], "system_id"),
        frame_id=_text(entry["frame_id"], "frame_id"),
        query_id=_text(entry["query_id"], "query_id"),
        region_spec=_mapping(entry["region_spec"], "region_spec"),
        horizon=horizon,
        tolerance=_number(entry["tolerance"], "tolerance"),
        error_metric=_text(entry["error_metric"], "error_metric"),
        cost_unit=_text(entry["cost_unit"], "cost_unit"),
        shortcut_gain_log=_number(
            entry["shortcut_gain_log"],
            "shortcut_gain_log",
        ),
        coverage=_number(entry["coverage"], "coverage"),
        claim_status=claim_status,
        validity_scope=_text(entry["validity_scope"], "validity_scope"),
        evidence_artifact=_text(
            entry["evidence_artifact"],
            "evidence_artifact",
        ),
        source_evidence_stage=source_evidence_stage,
    )


def validate_episode_record(
    record: Mapping[str, Any],
    *,
    binding: Mapping[str, Any],
    atlas_entry: Mapping[str, Any],
) -> dict[str, Any]:
    """Validate an episode and prove its reference against the source entry."""

    episode = ResonanceEpisode.from_record(record)
    reference = episode.reducibility_atlas_reference
    expected_reference = atlas_reference_from_entry(
        atlas_entry,
        binding=binding,
        source_evidence_stage=reference.source_evidence_stage,
    )
    if reference.to_record() != expected_reference.to_record():
        raise ValueError(
            "episode reducibility reference does not match atlas entry"
        )
    return {
        "record_type": "resonance-episode-validation.v0.1",
        "valid": True,
        "episode_id": episode.episode_id,
        "atlas_entry_id": reference.entry_id,
        "atlas_entry_sha256": reference.atlas_entry_sha256,
        "reducibility_claim_status": reference.claim_status,
        "source_evidence_stage": reference.source_evidence_stage.value,
        "claim_classification": episode.claim_classification,
        "general_system_resonance_claim_authorized": False,
    }


def canonical_sha256(record: Mapping[str, Any]) -> str:
    encoded = json.dumps(
        record,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _verify_source_binding(
    binding: Mapping[str, Any],
    source_repo_root: Path,
) -> None:
    root = source_repo_root.expanduser().resolve()
    if not root.is_dir():
        raise ValueError("source repository root does not exist")
    for value in binding["source_files"]:
        source_file = _mapping(value, "source file")
        relative_path = _safe_relative_path(str(source_file["path"]))
        path = (root / relative_path).resolve()
        try:
            path.relative_to(root)
        except ValueError as error:
            raise ValueError("source file escapes source repository") from error
        if not path.is_file():
            raise ValueError(f"missing bound source file: {relative_path}")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != source_file["sha256"]:
            raise ValueError(f"bound source file hash mismatch: {relative_path}")
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError) as error:
        raise ValueError("cannot verify source Git revision") from error
    if result.stdout.strip() != binding["source_revision"]:
        raise ValueError("source Git revision does not match binding")


def _certificate_from_record(
    record: Mapping[str, Any],
) -> ResonanceCertificate:
    _require_exact_keys(record, _CERTIFICATE_KEYS, "certificate")
    stress = _mapping(record["component_stress"], "component_stress")
    if not stress:
        raise ValueError("component_stress must not be empty")
    return ResonanceCertificate(
        task_gain=_metric_from_record(record["task_gain"], "task_gain"),
        dissipation=_metric_from_record(
            record["dissipation"],
            "dissipation",
        ),
        intervention_burden=_metric_from_record(
            record["intervention_burden"],
            "intervention_burden",
        ),
        component_stress={
            str(name): _metric_from_record(value, f"component_stress.{name}")
            for name, value in stress.items()
        },
        return_probability=_metric_from_record(
            record["return_probability"],
            "return_probability",
        ),
        recovery_cost=_metric_from_record(
            record["recovery_cost"],
            "recovery_cost",
        ),
        structural_observability=_metric_from_record(
            record["structural_observability"],
            "structural_observability",
        ),
        boundary_confidence=_metric_from_record(
            record["boundary_confidence"],
            "boundary_confidence",
        ),
        evidence_stage=EvidenceStage(record["evidence_stage"]),
        validity_scope=_text(
            record["validity_scope"],
            "certificate validity_scope",
        ),
        context=_mapping(record["context"], "certificate context"),
    )


def _metric_from_record(value: Any, label: str) -> MetricEstimate:
    record = _mapping(value, label)
    _require_exact_keys(record, _METRIC_KEYS, label)
    return MetricEstimate(
        value=_number(record["value"], f"{label}.value"),
        lower=_number(record["lower"], f"{label}.lower"),
        upper=_number(record["upper"], f"{label}.upper"),
        unit=_text(record["unit"], f"{label}.unit"),
        method=_text(record["method"], f"{label}.method"),
    )


def _validate_provenance(provenance: Mapping[str, Any]) -> None:
    _require_exact_keys(provenance, _PROVENANCE_KEYS, "provenance")
    for name in ("protocol_id", "producer"):
        _require_text(name, str(provenance[name]))
    source_record_ids = provenance["source_record_ids"]
    if (
        not isinstance(source_record_ids, list)
        or not source_record_ids
        or any(not isinstance(item, str) or not item for item in source_record_ids)
    ):
        raise ValueError("source_record_ids must contain non-empty strings")
    artifact_hashes = _mapping(
        provenance["artifact_hashes"],
        "artifact_hashes",
    )
    if not artifact_hashes:
        raise ValueError("artifact_hashes must not be empty")
    for name, digest in artifact_hashes.items():
        _require_text("artifact name", str(name))
        _require_sha256(f"artifact hash {name}", str(digest))


def _safe_relative_path(value: str) -> str:
    path = Path(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError("source file path must be repository-relative")
    return path.as_posix()


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be an object")
    return value


def _require_exact_keys(
    record: Mapping[str, Any],
    expected: set[str],
    label: str,
) -> None:
    missing = expected - set(record)
    extra = set(record) - expected
    if missing or extra:
        raise ValueError(
            f"{label} keys mismatch; "
            f"missing={sorted(missing)}, extra={sorted(extra)}"
        )


def _require_text(name: str, value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


def _text(value: Any, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    return value


def _require_sha256(name: str, value: str) -> None:
    if not _SHA256.fullmatch(value):
        raise ValueError(f"{name} must be a lowercase SHA-256")


def _require_nonnegative(name: str, value: float) -> None:
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and nonnegative")


def _require_probability(name: str, value: float) -> None:
    if not math.isfinite(value) or not 0 <= value <= 1:
        raise ValueError(f"{name} must be between zero and one")


def _integer(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{name} must be an integer")
    return value


def _number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a number")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{name} must be finite")
    return result


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Validate the reducibility source binding and an optional "
            "resonance episode."
        )
    )
    parser.add_argument("--binding", required=True, type=Path)
    parser.add_argument("--source-repo-root", type=Path)
    parser.add_argument("--atlas-entry", type=Path)
    parser.add_argument("--episode", type=Path)
    args = parser.parse_args(argv)
    if (args.atlas_entry is None) != (args.episode is None):
        parser.error("--atlas-entry and --episode must be supplied together")
    try:
        binding = load_reducibility_binding(
            args.binding,
            source_repo_root=args.source_repo_root,
        )
        result: dict[str, Any] = {
            "record_type": "reducibility-source-binding-validation.v0.1",
            "valid": True,
            "binding_id": binding["binding_id"],
            "source_revision": binding["source_revision"],
            "source_files_verified": args.source_repo_root is not None,
        }
        if args.episode is not None and args.atlas_entry is not None:
            episode = _mapping(
                json.loads(args.episode.read_text(encoding="utf-8")),
                "episode",
            )
            atlas_entry = _mapping(
                json.loads(args.atlas_entry.read_text(encoding="utf-8")),
                "atlas entry",
            )
            result["episode_validation"] = validate_episode_record(
                episode,
                binding=binding,
                atlas_entry=atlas_entry,
            )
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(
            json.dumps(
                {
                    "record_type": (
                        "reducibility-source-binding-validation.v0.1"
                    ),
                    "valid": False,
                    "error": str(error),
                },
                indent=2,
                sort_keys=True,
            )
        )
        raise SystemExit(1) from error
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
