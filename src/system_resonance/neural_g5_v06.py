"""Fail-closed G5 v0.6 fixed-map localization preregistration & replay preflight validator.

Permanently blocks retired v0.2/v0.3 G5 bindings (which bound to invalidated G4 v0.3),
replays the confirmatory G4 v0.4 Pythia-410M receipt and metadata records to verify the
exact frozen 5x4 formal-v1 affine-ridge map and train-only median/IQR normalizer digests,
enforces the cross-split prompt-text firewall and G3R/duplicate exclusions, verifies
explicit carry-forward of the G4 v0.4 structured-subgroup nRMSE caveat (0.604975), and
keeps execution fail-closed (`execution_authorized = false`) pending separate owner
one-shot authorization.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any, Mapping

import numpy as np

from system_resonance.neural_g4_v04 import (
    _fit_normalizer,
    _fit_ridge,
    assert_cross_split_prompt_uniqueness,
    validate_g4_v04_confirmatory_receipt,
)


G5_V06_SCHEMA_VERSION = "neural-reducibility-localization-preregistration.v0.6"
G5_V06_PROTOCOL_ID = "pythia410m-g5-fixed-map-localization-preregistration.v0.6"
CONSUMED_V05_DESIGN_ID = "pythia410m-g5-fixed-map-localization-preregistration.v0.5"
CONSUMED_V05_EXECUTION_ID = "pythia410m-g5-fixed-map-localization-execution.v0.5"
CONSUMED_V05_RUN_ID = "pythia410m-g5-localization-20261225-v0.5"
CONSUMED_V05_PACKAGE_MANIFEST_SHA256 = (
    "413fe3bafa566fe067ba6293dcc7a37de6be0560e5ccff370cf84f1706a0795e"
)
RETIRED_G4_V03_PATH_FRAGMENT = "neural-geometry-pythia410m-g4-primary.v0.3"
RETIRED_G5_IDS = frozenset(
    {
        "pythia410m-g5-fixed-map-localization-preregistration.v0.2",
        "pythia410m-g5-fixed-map-localization-execution-preflight.v0.3",
    }
)
REQUIRED_EXCLUDED_PROMPT_SETS = frozenset(
    {
        "compass_octants_fullword_shuffled_labels_v0",
        "compass_octants_fullword_v0",
        "months_line_order_control_v0",
        "weekdays_line_order_control_v0",
        "weekdays_shuffled_labels_v0",
        "weekdays_v0",
    }
)
EXPECTED_CELL_IDS = [
    "fixed-gap-12__layer04-to16",
    "fixed-gap-12__layer06-to18",
    "fixed-gap-12__layer08-to20",
    "fixed-gap-12__layer10-to22",
    "fixed-target-24__layer08-to24",
    "fixed-target-24__layer10-to24",
    "fixed-target-24__layer14-to24",
    "fixed-target-24__layer16-to24",
    "observer-ablation__layer12-penultimate-to24-final",
]


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_json_sha256(payload: Any) -> str:
    return _sha256_bytes(
        json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    )


def validate_g5_v06_preregistration(
    protocol: Mapping[str, Any],
    *,
    repo_root: Path,
) -> dict[str, Any]:
    """Validate the G5 v0.6 preregistration and preflight bindings fail-closed."""
    if protocol.get("schema_version") != G5_V06_SCHEMA_VERSION:
        raise ValueError(f"unsupported G5 v0.6 schema_version: {protocol.get('schema_version')!r}")
    if protocol.get("protocol_id") != G5_V06_PROTOCOL_ID:
        raise ValueError(f"unsupported G5 v0.6 protocol_id: {protocol.get('protocol_id')!r}")
    if protocol.get("evidence_stage") != "E1" or protocol.get("evidence_stage_ceiling") != "E2":
        raise ValueError("G5 v0.6 preregistration must remain E1 with E2 ceiling")

    # 1. Verify retired v0.2/v0.3 predecessors are explicitly retired and never bound as prerequisites
    retired = protocol.get("retired_predecessors")
    if not isinstance(retired, list):
        raise ValueError("retired_predecessors must be declared")
    retired_ids = {
        str(item.get("protocol_id"))
        for item in retired
        if isinstance(item, Mapping)
        and item.get("status") == "permanently_retired_bound_to_invalidated_g4_v0_3"
    }
    if retired_ids != RETIRED_G5_IDS:
        raise ValueError(f"G5 v0.6 must permanently retire {sorted(RETIRED_G5_IDS)}")

    prereqs = protocol.get("prerequisite_bindings")
    if not isinstance(prereqs, Mapping):
        raise ValueError("prerequisite_bindings is required")
    if RETIRED_G4_V03_PATH_FRAGMENT in json.dumps(prereqs, sort_keys=True):
        raise ValueError("G5 v0.6 must never bind to invalidated G4 v0.3 artifacts")

    # 2. Verify and replay G4 v0.4 confirmatory receipt + group_records.jsonl
    rec_bind = prereqs.get("g4_v04_receipt")
    grp_bind = prereqs.get("g4_v04_group_records")
    att_bind = prereqs.get("model_attestation_manifest")
    if not isinstance(rec_bind, Mapping) or not isinstance(grp_bind, Mapping) or not isinstance(att_bind, Mapping):
        raise ValueError("G4 v0.4 receipt, group_records, and model attestation bindings are required")

    rec_path = (repo_root / str(rec_bind["path"])).resolve()
    grp_path = (repo_root / str(grp_bind["path"])).resolve()
    att_path = (repo_root / str(att_bind["path"])).resolve()
    for path in (rec_path, grp_path, att_path):
        path.relative_to(repo_root.resolve())
        if not path.is_file():
            raise ValueError(f"missing bound artifact: {path}")

    rec_bytes = rec_path.read_bytes()
    grp_bytes = grp_path.read_bytes()
    att_bytes = att_path.read_bytes()
    if _sha256_bytes(rec_bytes) != rec_bind.get("file_sha256"):
        raise ValueError("G4 v0.4 receipt file_sha256 mismatch")
    if _sha256_bytes(grp_bytes) != grp_bind.get("file_sha256"):
        raise ValueError("G4 v0.4 group_records file_sha256 mismatch")
    if _sha256_bytes(att_bytes) != att_bind.get("file_sha256"):
        raise ValueError("Pythia-410M model_attestation_manifest file_sha256 mismatch")

    receipt = json.loads(rec_bytes.decode("utf-8"))
    records = [
        json.loads(line)
        for line in grp_bytes.decode("utf-8").splitlines()
        if line.strip()
    ]
    g4_val = validate_g4_v04_confirmatory_receipt(
        receipt,
        records=records,
        group_records_bytes=grp_bytes,
    )
    if g4_val["receipt_sha256"] != rec_bind.get("receipt_body_sha256"):
        raise ValueError("G4 v0.4 receipt_body_sha256 mismatch")
    if g4_val["g5_ruling"] != "ELIGIBLE_FOR_SEPARATE_G5_REAUTHORIZATION":
        raise ValueError("G4 v0.4 receipt does not permit separate G5 v0.6 reauthorization")

    # 3. Reconstruct frozen 5x4 formal-v1 G4 v0.4 affine-ridge shortcut & verify digests
    shortcut = protocol.get("frozen_shortcut")
    if not isinstance(shortcut, Mapping):
        raise ValueError("frozen_shortcut is required")
    if (
        shortcut.get("refit_or_reselection_permitted") is not False
        or shortcut.get("normalizer_refit_permitted") is not False
        or shortcut.get("transfer_mode") != "frozen_g4_v04_map_without_refit"
        or shortcut.get("unpenalized_intercept") is not True
    ):
        raise ValueError("frozen_shortcut must forbid refit/renormalization and preserve unpenalized intercept")
    if shortcut.get("metric_names") != receipt.get("metric_names"):
        raise ValueError("frozen_shortcut metric_names drifted from G4 v0.4 receipt")

    train_recs = [r for r in records if r["role"] == "shortcut_training"]
    x_raw = np.asarray([r["input_vector"] for r in train_recs], dtype=np.float64)
    y_raw = np.asarray([r["target_vector"] for r in train_recs], dtype=np.float64)
    x_loc, x_scale = _fit_normalizer(x_raw)
    y_loc, y_scale = _fit_normalizer(y_raw)
    penalty = float(receipt["candidate"]["selected_penalty"])
    if not math.isclose(float(shortcut.get("selected_penalty", -1.0)), penalty, abs_tol=1e-12):
        raise ValueError("frozen_shortcut selected_penalty mismatch")
    weights, intercept = _fit_ridge((x_raw - x_loc) / x_scale, (y_raw - y_loc) / y_scale, penalty)

    coef_sha = _canonical_json_sha256(
        {
            "metric_names": receipt["metric_names"],
            "selected_penalty": penalty,
            "unpenalized_intercept": True,
            "weights_4x4": [[round(float(v), 12) for v in row] for row in weights],
            "intercept_1x4": [round(float(v), 12) for v in intercept],
        }
    )
    norm_sha = _canonical_json_sha256(
        {
            "metric_names": receipt["metric_names"],
            "x_location": [round(float(v), 12) for v in x_loc],
            "x_scale": [round(float(v), 12) for v in x_scale],
            "y_location": [round(float(v), 12) for v in y_loc],
            "y_scale": [round(float(v), 12) for v in y_scale],
        }
    )
    if shortcut.get("coefficient_matrix_sha256") != coef_sha:
        raise ValueError("frozen_shortcut coefficient_matrix_sha256 mismatch")
    if shortcut.get("normalizer_sha256") != norm_sha:
        raise ValueError("frozen_shortcut normalizer_sha256 mismatch")

    # 4. Verify explicit carry-forward of G4 v0.4 structured-subgroup caveat
    caveats = protocol.get("retained_g4_v04_caveats")
    if not isinstance(caveats, Mapping):
        raise ValueError("retained_g4_v04_caveats is required")
    prim_groups = receipt["primary_group_rmses"]
    expected_struct_macro = float(
        np.mean([float(g["rmse"]) for g in prim_groups if not g["is_negative_control"]])
    )
    expected_ctrl_macro = float(
        np.mean([float(g["rmse"]) for g in prim_groups if g["is_negative_control"]])
    )
    if (
        caveats.get("legacy_five_of_six_coverage_met") is not False
        or int(caveats.get("primary_groups_within_0_50", -1)) != 4
        or not math.isclose(
            float(caveats.get("structured_primary_subgroup_macro_nrmse", 0.0)),
            expected_struct_macro,
            abs_tol=1e-9,
        )
        or not math.isclose(
            float(caveats.get("control_primary_subgroup_macro_nrmse", 0.0)),
            expected_ctrl_macro,
            abs_tol=1e-9,
        )
    ):
        raise ValueError("G5 v0.6 must carry exact G4 v0.4 structured-subgroup and 4/6 coverage caveats")

    # 5. Verify 9-cell measurement grid, 26-group firewall, excluded sets, and unopened replication
    design = protocol.get("measurement_design")
    if not isinstance(design, Mapping):
        raise ValueError("measurement_design is required")
    neighbor_cells = list(design.get("final_token_neighbor_cells", []))
    ablation_cell = design.get("observer_ablation_cell")
    if not isinstance(ablation_cell, Mapping) or ablation_cell.get("atlas_scope_expansion_eligible") is not False:
        raise ValueError("observer_ablation_cell must forbid atlas scope expansion")
    observed_cell_ids = [c.get("cell_id") for c in neighbor_cells] + [ablation_cell.get("cell_id")]
    if observed_cell_ids != EXPECTED_CELL_IDS or int(design.get("measurement_cell_count", 0)) != 9:
        raise ValueError("measurement_design cell roster mismatch")

    roster = design.get("prompt_roster")
    if not isinstance(roster, Mapping):
        raise ValueError("prompt_roster is required")
    uniqueness = assert_cross_split_prompt_uniqueness(records)
    expected_assign_sha = _canonical_json_sha256(
        [
            {
                "group_id": r["group_id"],
                "role": r["role"],
                "is_negative_control": r["is_negative_control"],
                "prompt_sequence_sha256": r["prompt_sequence_sha256"],
            }
            for r in sorted(records, key=lambda item: item["group_id"])
        ]
    )
    if (
        int(roster.get("opened_group_count", 0)) != 26
        or roster.get("opened_assignments_sha256") != expected_assign_sha
        or roster.get("replication_opened") is not False
        or int(roster.get("sealed_replication_group_count", 0)) != 4
        or set(roster.get("permanently_excluded_prompt_sets", [])) != REQUIRED_EXCLUDED_PROMPT_SETS
        or int(design.get("observation_count", 0)) != 9 * 26
        or design.get("raw_state_persistence_in_git") is not False
    ):
        raise ValueError("prompt_roster or observation_count failed v0.4 firewall checks")

    eval_policy = protocol.get("evaluation_policy")
    if (
        not isinstance(eval_policy, Mapping)
        or eval_policy.get("require_structured_subgroup_beats_all_controls") is not True
        or "structured_primary_subgroup_macro_nrmse"
        not in set(eval_policy.get("mandatory_subgroup_reporting", []))
    ):
        raise ValueError("evaluation_policy must require structured-subgroup control superiority and reporting")

    # 6. Fail-closed authorization check: preflight must never self-authorize execution
    auth = protocol.get("authorization")
    if not isinstance(auth, Mapping) or not auth:
        raise ValueError("authorization block is required")
    if any(value is not False for value in auth.values()):
        raise ValueError("G5 v0.6 preflight must keep all authorization flags set to false")

    prospective = protocol.get("prospective_execution")
    if (
        not isinstance(prospective, Mapping)
        or int(prospective.get("authorized_attempt_count", -1)) != 0
        or prospective.get("outside_git_required") is not True
    ):
        raise ValueError("prospective_execution must remain unauthorized and outside Git")

    # 7. The consumed v0.5 one-shot (completed with zero candidate cells) is
    # hash-bound as a predecessor; v0.5 can never be retried.
    consumed = protocol.get("consumed_predecessors")
    if not isinstance(consumed, list) or len(consumed) != 2:
        raise ValueError("G5 v0.6 must bind the consumed v0.5 predecessor set")
    consumed_by_id = {
        str(item.get("protocol_id")): item
        for item in consumed
        if isinstance(item, Mapping)
    }
    if set(consumed_by_id) != {CONSUMED_V05_DESIGN_ID, CONSUMED_V05_EXECUTION_ID}:
        raise ValueError("G5 v0.6 consumed v0.5 predecessor identities drifted")
    consumed_design = consumed_by_id[CONSUMED_V05_DESIGN_ID]
    consumed_execution = consumed_by_id[CONSUMED_V05_EXECUTION_ID]
    if (
        consumed_design.get("status") != "superseded_by_v0.6"
        or consumed_design.get("file_sha256")
        != "862e99252f201531756512d3c2775e9dbeb86cae6c7ee5d4fb3c3a648c016e9b"
        or consumed_execution.get("status")
        != "consumed_completed_no_candidate_no_retry"
        or consumed_execution.get("consumed_one_shot_run_id") != CONSUMED_V05_RUN_ID
        or consumed_execution.get("package_manifest_sha256")
        != CONSUMED_V05_PACKAGE_MANIFEST_SHA256
        or consumed_execution.get("retry_under_same_protocol_permitted") is not False
    ):
        raise ValueError("G5 v0.6 consumed v0.5 predecessor binding drifted")

    return {
        "schema_version": "system-resonance-neural-g5-v06-preflight-validation.v1",
        "valid": True,
        "status": "valid_but_blocked_pending_one_shot_authorization",
        "protocol_id": G5_V06_PROTOCOL_ID,
        "evidence_stage": "E1",
        "g4_v04_receipt_verified": True,
        "frozen_coefficient_matrix_sha256": coef_sha,
        "frozen_normalizer_sha256": norm_sha,
        "opened_group_count": uniqueness["group_count"],
        "measurement_cell_count": 9,
        "observation_count": 234,
        "structured_primary_subgroup_caveat_nrmse": expected_struct_macro,
        "execution_authorized": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Validate the non-executing G5 v0.6 fixed-map localization preregistration."
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path.cwd(),
    )
    parser.add_argument(
        "--protocol",
        type=Path,
        default=Path(
            "protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.6.json"
        ),
    )
    args = parser.parse_args(argv)
    repo_root = args.repo_root.resolve()
    protocol_path = (
        args.protocol if args.protocol.is_absolute() else (repo_root / args.protocol)
    ).resolve()
    payload = json.loads(protocol_path.read_text(encoding="utf-8"))
    report = validate_g5_v06_preregistration(payload, repo_root=repo_root)
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
