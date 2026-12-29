from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from system_resonance.neural_g4_v04 import (
    analyze_g4_v04,
    assert_cross_split_prompt_uniqueness,
    assert_nondegenerate_matrix,
    canonical_prompt_sequence_sha256,
    canonical_text_sha256,
    compute_amortized_flop_accounting,
    validate_g4_v04_confirmatory_receipt,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
HISTORICAL_G4_V03_RECORDS = (
    REPO_ROOT
    / "artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/package/records/group_records.jsonl"
)
G4_V04_RECEIPT = (
    REPO_ROOT
    / "artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.4/receipt.json"
)
G4_V04_RECORDS = (
    REPO_ROOT
    / "artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.4/group_records.jsonl"
)


def _synthetic_full_rank_records() -> list[dict]:
    rng = np.random.default_rng(12345)
    W = np.array(
        [
            [0.8, 0.1, -0.2, 0.05],
            [-0.1, 0.75, 0.15, 0.1],
            [0.2, -0.15, 0.85, -0.1],
            [0.05, 0.2, -0.1, 0.7],
        ],
        dtype=np.float64,
    )
    roles = (
        ["shortcut_training"] * 15
        + ["shortcut_calibration"] * 9
        + ["primary_evaluation"] * 6
    )
    records = []
    for idx, role in enumerate(roles):
        x = rng.normal(0.0, 1.0, size=4)
        y = x @ W + rng.normal(0.0, 0.05, size=4)
        flat = rng.normal(0.0, 1.0, size=4)
        prompts = [
            {"text": f"unique prompt group {idx} item {j}", "cycle_index": j}
            for j in range(6)
        ]
        records.append(
            {
                "group_id": f"group_{idx:02d}",
                "role": role,
                "is_negative_control": bool(idx % 3 == 0),
                "input_vector": x.tolist(),
                "target_vector": y.tolist(),
                "flat_feature_vector": flat.tolist(),
                "prompt_text_sha256s": [canonical_text_sha256(p["text"]) for p in prompts],
                "prompt_sequence_sha256": canonical_prompt_sequence_sha256(
                    prompts, index_field="cycle_index"
                ),
                "prompt_count": len(prompts),
                "baseline_total_flops": 1.0e11,
                "shortcut_prefix_flops": 5.0e10,
            }
        )
    return records


def test_historical_g4_v03_records_fail_closed_on_duplicate_target_and_constant_flat_features() -> None:
    rows = [
        json.loads(line)
        for line in HISTORICAL_G4_V03_RECORDS.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    train_y = np.asarray(
        [r["target_vector"] for r in rows if r["role"] == "shortcut_training"],
        dtype=np.float64,
    )
    with pytest.raises(ValueError, match="duplicate columns"):
        assert_nondegenerate_matrix(
            train_y,
            label="historical_g4_v03_train_target",
            column_names=["PS", "SO", "LGD", "PSE"],
        )

    flat_train = np.asarray(
        [r["flat_feature_vector"] for r in rows if r["role"] == "shortcut_training"],
        dtype=np.float64,
    )
    with pytest.raises(ValueError, match="constant/degenerate columns"):
        assert_nondegenerate_matrix(
            flat_train,
            label="historical_g4_v03_flat_train",
            column_names=["n_prompts", "mean_l2", "const_params", "const_layer"],
        )


def test_cross_split_prompt_uniqueness_rejects_duplicate_alias_and_shared_text() -> None:
    records = _synthetic_full_rank_records()
    assert assert_cross_split_prompt_uniqueness(records)["valid"] is True

    # Simulate compass_octants_v0 vs compass_octants_fullword_v0 duplicate sequence across cal & primary
    leaked = [dict(r) for r in records]
    leaked[-1] = {
        **leaked[-1],
        "prompt_sequence_sha256": leaked[16]["prompt_sequence_sha256"],
        "prompt_text_sha256s": list(leaked[16]["prompt_text_sha256s"]),
    }
    with pytest.raises(ValueError, match="duplicate prompt sequence"):
        assert_cross_split_prompt_uniqueness(leaked)

    # Simulate positive/shuffled_labels sharing same prompt texts across train & primary
    text_leaked = [dict(r) for r in records]
    text_leaked[-1] = {
        **text_leaked[-1],
        "prompt_text_sha256s": list(text_leaked[0]["prompt_text_sha256s"]),
    }
    with pytest.raises(ValueError, match="cross-split prompt-text leakage"):
        assert_cross_split_prompt_uniqueness(text_leaked)

    # Simulate 4/6 primary negative controls (< 50% structured)
    control_heavy = [dict(r) for r in records]
    for row in control_heavy:
        if row["role"] == "primary_evaluation":
            row["is_negative_control"] = True
    with pytest.raises(ValueError, match="structured-task fraction"):
        assert_cross_split_prompt_uniqueness(control_heavy)


def test_g4_v04_clean_full_rank_synthetic_passes_with_multi_draw_null_and_flops() -> None:
    records = _synthetic_full_rank_records()
    result = analyze_g4_v04(
        records,
        metric_names=["PSE_v1", "Spearman_fidelity", "LGD_v1", "edge_recall"],
        flat_feature_names=["mean_norm", "std_norm", "eff_rank", "centroid_cos"],
        tolerance=0.5,
        permutation_draws=200,
    )
    assert result["predictive_pass"] is True
    assert result["controls"]["target_permutation_null"]["n_draws"] == 200
    assert result["controls"]["target_permutation_null"]["empirical_p_value"] <= 0.05

    flops = compute_amortized_flop_accounting(
        records,
        hidden_dimension=1024,
        target_dimension=4,
        training_overhead_flops=1.0e12,
    )
    assert flops["extrapolated_from_primary_subset"] is False
    assert flops["break_even_queries"] > 0.0


def test_g4_v04_pythia410m_confirmatory_receipt_validates_and_replays_cleanly() -> None:
    receipt = json.loads(G4_V04_RECEIPT.read_text(encoding="utf-8"))
    raw_records_bytes = G4_V04_RECORDS.read_bytes()
    rows = [
        json.loads(line)
        for line in raw_records_bytes.decode("utf-8").splitlines()
        if line.strip()
    ]
    validation = validate_g4_v04_confirmatory_receipt(
        receipt,
        records=rows,
        group_records_bytes=raw_records_bytes,
    )
    assert validation["valid"] is True
    assert validation["overall_g4_v04_verdict"] == "PASS"
    assert validation["g5_ruling"] == "ELIGIBLE_FOR_SEPARATE_G5_REAUTHORIZATION"
    assert receipt["split_summary"]["cross_split_shared_prompt_texts"] == 0
    assert receipt["split_summary"]["duplicate_prompt_sequences"] == 0
    assert receipt["split_summary"]["primary_structured_fraction"] == pytest.approx(0.5)
    assert receipt["rank_checks"]["train_input"]["rank"] == 4
    assert receipt["rank_checks"]["train_target"]["rank"] == 4
    assert receipt["rank_checks"]["flat_train"]["rank"] == 4
    assert receipt["controls"]["target_permutation_null"]["n_draws"] == 1000
    assert receipt["controls"]["target_permutation_null"]["empirical_p_value"] <= 0.05
    assert receipt["coupled_family_permutation_null"]["empirical_p_value"] <= 0.05


def test_g4_v04_confirmatory_receipt_validator_rejects_tampering_and_raw_payloads() -> None:
    receipt = json.loads(G4_V04_RECEIPT.read_text(encoding="utf-8"))

    tampered = {**receipt, "overall_g4_v04_verdict": "FAIL"}
    with pytest.raises(ValueError, match="receipt_sha256 mismatch"):
        validate_g4_v04_confirmatory_receipt(tampered)

    with_raw_text = {**receipt, "prompt_text": "leaked raw prompt"}
    with pytest.raises(ValueError, match="prohibited raw-payload keys"):
        validate_g4_v04_confirmatory_receipt(with_raw_text)

    with_overlap = {
        **receipt,
        "split_summary": {**receipt["split_summary"], "cross_split_shared_prompt_texts": 1},
    }
    body = {k: v for k, v in with_overlap.items() if k != "receipt_sha256"}
    import hashlib
    with_overlap["receipt_sha256"] = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    with pytest.raises(ValueError, match="cross-split prompt-text overlaps"):
        validate_g4_v04_confirmatory_receipt(with_overlap)
