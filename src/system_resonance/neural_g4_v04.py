"""Fail-closed G4 v0.4 independent analysis, rank/duplication guard, and cross-split text firewall.

Historical G4 v0.3 (`neural-geometry-pythia410m-g4-primary.v0.3`) is preserved as an
invalidated audit record because:
  1. `LGD` and `PSE` were bit-for-bit identical in every record (`cyclic_sno_metric_bridge.py`),
     and `SO` carried an artificial +1/3 step jump at r = 1.
  2. `compass_octants_v0` and `compass_octants_fullword_v0` (and their shuffled variants)
     shared identical prompt texts across split roles (Calibration <-> Primary and Train <-> Calibration).
  3. `flat_feature_ablation` had 2 constant columns and `target_permutation` used 1 draw.

This module provides the v0.4 fail-closed checks and analysis operators so no future
G4 execution (or G5 transfer) can pass with rank-deficient targets, constant ablation
features, cross-split prompt-text leakage, single-draw null checks, or unmeasured 10x
FLOP extrapolations.
"""

from __future__ import annotations

import hashlib
import json
import math
from typing import Any, Mapping, Sequence

import numpy as np


V04_RESULT_SCHEMA_VERSION = "system-resonance-neural-g4-v04-result.v1"
V04_RECEIPT_SCHEMA_VERSION = "system-resonance-neural-g4-v04-confirmatory-receipt.v1"
PROHIBITED_RECEIPT_KEYS = frozenset(
    {
        "text",
        "prompt_text",
        "prompt_texts",
        "hidden_state",
        "hidden_states",
        "activation",
        "activations",
        "tensor",
        "tensors",
    }
)
DEFAULT_PERMUTATION_DRAWS = 1000
DEFAULT_MAX_CONDITION_NUMBER = 1e4
DEFAULT_MAX_ABS_CORRELATION = 0.999999
DEFAULT_MIN_FEATURE_STD = 1e-9
DEFAULT_MIN_PRIMARY_STRUCTURED_FRACTION = 0.5


def canonical_text_sha256(text: str) -> str:
    normalized = " ".join(text.strip().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def canonical_prompt_sequence_sha256(
    prompts: Sequence[Mapping[str, Any]], *, index_field: str | None = None
) -> str:
    rows: list[dict[str, Any]] = []
    for item in prompts:
        entry: dict[str, Any] = {"text_sha256": canonical_text_sha256(str(item["text"]))}
        if index_field is not None and index_field in item:
            entry["structure_index"] = item[index_field]
        rows.append(entry)
    encoded = json.dumps(rows, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def assert_nondegenerate_matrix(
    matrix: np.ndarray,
    *,
    label: str,
    column_names: Sequence[str] | None = None,
    min_std: float = DEFAULT_MIN_FEATURE_STD,
    max_abs_correlation: float = DEFAULT_MAX_ABS_CORRELATION,
    max_condition_number: float = DEFAULT_MAX_CONDITION_NUMBER,
) -> dict[str, Any]:
    """Fail closed on constant, duplicate, or collinear columns before regression or scoring."""
    arr = np.asarray(matrix, dtype=np.float64)
    if arr.ndim != 2 or arr.shape[0] < 2 or arr.shape[1] < 1:
        raise ValueError(f"{label} must be a 2D array with at least 2 rows and 1 column")
    if not np.isfinite(arr).all():
        raise ValueError(f"{label} contains non-finite values")
    names = list(column_names) if column_names is not None else [f"col_{i}" for i in range(arr.shape[1])]
    if len(names) != arr.shape[1]:
        raise ValueError(f"{label} column_names length mismatch")

    stds = np.std(arr, axis=0, ddof=0)
    constant_cols = [names[i] for i, s in enumerate(stds) if float(s) <= min_std]
    if constant_cols:
        raise ValueError(f"{label} has constant/degenerate columns: {constant_cols}")

    duplicate_pairs: list[tuple[str, str]] = []
    collinear_pairs: list[tuple[str, str, float]] = []
    if arr.shape[1] >= 2:
        standardized = (arr - np.mean(arr, axis=0, keepdims=True)) / stds[None, :]
        corr = (standardized.T @ standardized) / float(arr.shape[0])
        for i in range(arr.shape[1]):
            for j in range(i + 1, arr.shape[1]):
                if np.allclose(arr[:, i], arr[:, j], rtol=1e-12, atol=1e-12):
                    duplicate_pairs.append((names[i], names[j]))
                abs_r = abs(float(corr[i, j]))
                if abs_r >= max_abs_correlation:
                    collinear_pairs.append((names[i], names[j], abs_r))
        if duplicate_pairs:
            raise ValueError(f"{label} has duplicate columns: {duplicate_pairs}")
        if collinear_pairs:
            raise ValueError(f"{label} has near-collinear columns: {collinear_pairs}")
        singular_values = np.linalg.svd(standardized, compute_uv=False)
        cond = float(singular_values[0] / max(singular_values[-1], 1e-15))
        rank = int(np.sum(singular_values > 1e-10 * singular_values[0]))
        if rank < arr.shape[1] or cond > max_condition_number:
            raise ValueError(
                f"{label} is rank-deficient or ill-conditioned (rank={rank}/{arr.shape[1]}, cond={cond:.2e})"
            )
    else:
        cond = 1.0
        rank = 1

    return {
        "label": label,
        "rows": int(arr.shape[0]),
        "columns": int(arr.shape[1]),
        "rank": rank,
        "condition_number": cond,
        "min_column_std": float(np.min(stds)),
    }


def assert_cross_split_prompt_uniqueness(
    groups: Sequence[Mapping[str, Any]],
    *,
    min_primary_structured_fraction: float = DEFAULT_MIN_PRIMARY_STRUCTURED_FRACTION,
) -> dict[str, Any]:
    """Fail closed on duplicate prompt sequences, cross-split prompt-text sharing, or control-dominated primary splits.

    Each group mapping must include:
      - `group_id`: str
      - `role`: str (e.g. `shortcut_training`, `shortcut_calibration`, `primary_evaluation`, `replication`)
      - `prompt_text_sha256s`: Sequence[str] (canonical SHA-256 of each prompt text in the group)
      - `prompt_sequence_sha256`: str (hash of ordered `(text_sha256, structure_index)` pairs)
      - `is_negative_control`: bool
    """
    if not groups:
        raise ValueError("groups must be non-empty")

    seen_sequences: dict[str, str] = {}
    text_hash_to_roles: dict[str, set[str]] = {}
    role_counts: dict[str, int] = {}
    primary_total = 0
    primary_structured = 0

    for item in groups:
        group_id = str(item.get("group_id", "")).strip()
        role = str(item.get("role", "")).strip()
        seq_hash = str(item.get("prompt_sequence_sha256", "")).strip()
        text_hashes = item.get("prompt_text_sha256s")
        is_control = item.get("is_negative_control")
        if not group_id or not role or not seq_hash or not isinstance(text_hashes, Sequence) or isinstance(text_hashes, str | bytes) or not text_hashes:
            raise ValueError(f"group {group_id!r} missing required prompt uniqueness provenance")
        if not isinstance(is_control, bool):
            raise ValueError(f"group {group_id!r} must declare boolean is_negative_control")

        if seq_hash in seen_sequences:
            raise ValueError(
                f"duplicate prompt sequence detected between {seen_sequences[seq_hash]!r} and {group_id!r}"
            )
        seen_sequences[seq_hash] = group_id
        role_counts[role] = role_counts.get(role, 0) + 1
        if role == "primary_evaluation":
            primary_total += 1
            if not is_control:
                primary_structured += 1

        for th in text_hashes:
            th_str = str(th)
            text_hash_to_roles.setdefault(th_str, set()).add(role)

    cross_split_leaks = {
        th: sorted(roles)
        for th, roles in text_hash_to_roles.items()
        if len(roles) > 1
    }
    if cross_split_leaks:
        raise ValueError(
            f"cross-split prompt-text leakage detected across {len(cross_split_leaks)} prompt texts"
        )

    if primary_total > 0:
        structured_fraction = primary_structured / primary_total
        if structured_fraction < min_primary_structured_fraction:
            raise ValueError(
                f"primary_evaluation structured-task fraction {structured_fraction:.3f} is below minimum {min_primary_structured_fraction:.3f}"
            )
    else:
        structured_fraction = 0.0

    return {
        "valid": True,
        "group_count": len(groups),
        "unique_prompt_text_count": len(text_hash_to_roles),
        "role_counts": role_counts,
        "primary_structured_fraction": structured_fraction,
    }


def _fit_normalizer(matrix: np.ndarray, *, scale_floor: float = 1e-6) -> tuple[np.ndarray, np.ndarray]:
    location = np.quantile(matrix, 0.5, axis=0, method="linear")
    iqr = np.quantile(matrix, 0.75, axis=0, method="linear") - np.quantile(matrix, 0.25, axis=0, method="linear")
    scale = np.maximum(iqr, scale_floor)
    return location, scale


def _fit_ridge(train_x: np.ndarray, train_y: np.ndarray, penalty: float) -> tuple[np.ndarray, np.ndarray]:
    n_samples, n_features = train_x.shape
    design = np.hstack([train_x, np.ones((n_samples, 1), dtype=np.float64)])
    reg = np.eye(n_features + 1, dtype=np.float64) * penalty
    reg[-1, -1] = 0.0  # Do not regularize intercept
    weights = np.linalg.solve(design.T @ design + reg, design.T @ train_y)
    return weights[:-1, :], weights[-1, :]


def _group_errors(predictions: np.ndarray, targets: np.ndarray) -> dict[str, Any]:
    per_group = np.sqrt(np.mean((predictions - targets) ** 2, axis=1))
    return {
        "group_rmse": [float(v) for v in per_group],
        "macro_error": float(np.mean(per_group)),
        "max_group_error": float(np.max(per_group)),
    }


def _select_and_evaluate(
    train_x: np.ndarray,
    train_y: np.ndarray,
    cal_x: np.ndarray,
    cal_y: np.ndarray,
    primary_x: np.ndarray,
    primary_y: np.ndarray,
    *,
    penalties: Sequence[float] = (1e-4, 1e-3, 1e-2, 1e-1, 1.0, 10.0, 100.0),
) -> dict[str, Any]:
    best_penalty = float(penalties[0])
    best_cal_err = math.inf
    best_model: tuple[np.ndarray, np.ndarray] | None = None
    for penalty in penalties:
        coef, intercept = _fit_ridge(train_x, train_y, float(penalty))
        cal_pred = cal_x @ coef + intercept
        cal_err = float(np.mean(np.sqrt(np.mean((cal_pred - cal_y) ** 2, axis=1))))
        if cal_err < best_cal_err:
            best_cal_err = cal_err
            best_penalty = float(penalty)
            best_model = (coef, intercept)
    assert best_model is not None
    coef, intercept = best_model
    primary_pred = primary_x @ coef + intercept
    return {
        "selected_penalty": best_penalty,
        "calibration_macro_error": best_cal_err,
        "evaluation": _group_errors(primary_pred, primary_y),
    }


def permutation_null_distribution(
    train_x: np.ndarray,
    train_y: np.ndarray,
    cal_x: np.ndarray,
    cal_y: np.ndarray,
    primary_x: np.ndarray,
    primary_y: np.ndarray,
    *,
    observed_macro_error: float,
    n_draws: int = DEFAULT_PERMUTATION_DRAWS,
    seed: int = 73021,
) -> dict[str, Any]:
    """Run B >= 1000 target-permutation null draws instead of a single seed draw."""
    if n_draws < 100:
        raise ValueError("permutation_null_distribution requires at least 100 draws")
    rng = np.random.default_rng(seed)
    null_errors = np.empty(n_draws, dtype=np.float64)
    for draw in range(n_draws):
        perm_train = rng.permutation(train_y.shape[0])
        perm_cal = rng.permutation(cal_y.shape[0])
        res = _select_and_evaluate(
            train_x, train_y[perm_train], cal_x, cal_y[perm_cal], primary_x, primary_y
        )
        null_errors[draw] = float(res["evaluation"]["macro_error"])
    p_value = float((np.sum(null_errors <= observed_macro_error) + 1) / (n_draws + 1))
    return {
        "n_draws": int(n_draws),
        "seed": int(seed),
        "mean_macro_error": float(np.mean(null_errors)),
        "std_macro_error": float(np.std(null_errors, ddof=1)),
        "p05_macro_error": float(np.quantile(null_errors, 0.05)),
        "p50_macro_error": float(np.quantile(null_errors, 0.50)),
        "empirical_p_value": p_value,
    }


def compute_amortized_flop_accounting(
    records: Sequence[Mapping[str, Any]],
    *,
    hidden_dimension: int,
    target_dimension: int,
    training_overhead_flops: float,
) -> dict[str, Any]:
    """Compute per-query amortized break-even using actual mean FLOPs + explicit O(n^2 d) distance cost."""
    if not records:
        raise ValueError("records must be non-empty")
    if hidden_dimension < 1 or target_dimension < 1 or training_overhead_flops < 0.0:
        raise ValueError("invalid FLOP accounting parameters")
    baseline_per_group: list[float] = []
    shortcut_per_group: list[float] = []
    for row in records:
        base_flops = float(row["baseline_total_flops"])
        n_prompts = int(row["prompt_count"])
        prefix_flops = float(row["shortcut_prefix_flops"])
        # Explicit O(n^2 * d) pairwise centered cosine distance + affine ridge dot product
        pairwise_distance_flops = float(n_prompts * (n_prompts - 1) * hidden_dimension)
        ridge_eval_flops = float(2 * target_dimension * target_dimension)
        shortcut_flops = prefix_flops + pairwise_distance_flops + ridge_eval_flops
        baseline_per_group.append(base_flops)
        shortcut_per_group.append(shortcut_flops)

    mean_baseline = float(np.mean(baseline_per_group))
    mean_shortcut = float(np.mean(shortcut_per_group))
    per_query_savings = mean_baseline - mean_shortcut
    break_even_queries = (
        math.inf if per_query_savings <= 0.0 else float(training_overhead_flops / per_query_savings)
    )
    return {
        "group_count": len(records),
        "mean_baseline_flops_per_query": mean_baseline,
        "mean_shortcut_flops_per_query": mean_shortcut,
        "mean_per_query_flop_savings": per_query_savings,
        "training_overhead_flops": float(training_overhead_flops),
        "break_even_queries": break_even_queries,
        "extrapolated_from_primary_subset": False,
    }


def analyze_g4_v04(
    records: Sequence[Mapping[str, Any]],
    *,
    metric_names: Sequence[str],
    flat_feature_names: Sequence[str],
    tolerance: float = 0.5,
    permutation_draws: int = DEFAULT_PERMUTATION_DRAWS,
    permutation_alpha: float = 0.05,
    require_prompt_uniqueness: bool = True,
) -> dict[str, Any]:
    """Fail-closed G4 v0.4 independent evaluator."""
    if require_prompt_uniqueness:
        uniqueness_report = assert_cross_split_prompt_uniqueness(records)
    else:
        uniqueness_report = {"valid": False, "skipped": True}

    def _role_matrix(role: str, field: str) -> np.ndarray:
        rows = [row for row in records if row.get("role") == role]
        if not rows:
            raise ValueError(f"missing records for role {role!r}")
        arr = np.asarray([row[field] for row in rows], dtype=np.float64)
        if arr.ndim != 2 or not np.isfinite(arr).all():
            raise ValueError(f"invalid matrix for {role}.{field}")
        return arr

    train_x = _role_matrix("shortcut_training", "input_vector")
    train_y = _role_matrix("shortcut_training", "target_vector")
    cal_x = _role_matrix("shortcut_calibration", "input_vector")
    cal_y = _role_matrix("shortcut_calibration", "target_vector")
    primary_x = _role_matrix("primary_evaluation", "input_vector")
    primary_y = _role_matrix("primary_evaluation", "target_vector")
    flat_train = _role_matrix("shortcut_training", "flat_feature_vector")
    flat_cal = _role_matrix("shortcut_calibration", "flat_feature_vector")
    flat_primary = _role_matrix("primary_evaluation", "flat_feature_vector")

    rank_checks = {
        "train_input": assert_nondegenerate_matrix(train_x, label="train_input", column_names=metric_names),
        "train_target": assert_nondegenerate_matrix(train_y, label="train_target", column_names=metric_names),
        "flat_train": assert_nondegenerate_matrix(flat_train, label="flat_train", column_names=flat_feature_names),
    }

    in_loc, in_scale = _fit_normalizer(train_x)
    out_loc, out_scale = _fit_normalizer(train_y)
    flat_loc, flat_scale = _fit_normalizer(flat_train)

    train_xn = (train_x - in_loc) / in_scale
    cal_xn = (cal_x - in_loc) / in_scale
    primary_xn = (primary_x - in_loc) / in_scale
    train_yn = (train_y - out_loc) / out_scale
    cal_yn = (cal_y - out_loc) / out_scale
    primary_yn = (primary_y - out_loc) / out_scale

    candidate = _select_and_evaluate(train_xn, train_yn, cal_xn, cal_yn, primary_xn, primary_yn)
    candidate_macro = float(candidate["evaluation"]["macro_error"])
    training_mean = _group_errors(
        np.repeat(np.mean(train_yn, axis=0, keepdims=True), primary_yn.shape[0], axis=0),
        primary_yn,
    )
    persistence = _group_errors(primary_xn, primary_yn)
    flat_ablation = _select_and_evaluate(
        (flat_train - flat_loc) / flat_scale,
        train_yn,
        (flat_cal - flat_loc) / flat_scale,
        cal_yn,
        (flat_primary - flat_loc) / flat_scale,
        primary_yn,
    )
    perm_null = permutation_null_distribution(
        train_xn,
        train_yn,
        cal_xn,
        cal_yn,
        primary_xn,
        primary_yn,
        observed_macro_error=candidate_macro,
        n_draws=permutation_draws,
    )

    predictive_pass = bool(
        candidate_macro <= tolerance
        and candidate_macro < float(training_mean["macro_error"])
        and candidate_macro < float(persistence["macro_error"])
        and candidate_macro < float(flat_ablation["evaluation"]["macro_error"])
        and float(perm_null["empirical_p_value"]) <= permutation_alpha
    )

    return {
        "schema_version": V04_RESULT_SCHEMA_VERSION,
        "prompt_uniqueness": uniqueness_report,
        "rank_checks": rank_checks,
        "candidate": candidate,
        "controls": {
            "training_mean": training_mean,
            "layer_persistence": persistence,
            "flat_feature_ablation": flat_ablation,
            "target_permutation_null": perm_null,
        },
        "predictive_pass": predictive_pass,
    }


def _scan_prohibited_keys(payload: Any, path: str = "") -> list[str]:
    hits: list[str] = []
    if isinstance(payload, Mapping):
        for key, value in payload.items():
            key_str = str(key)
            child = f"{path}.{key_str}" if path else key_str
            if key_str.lower() in PROHIBITED_RECEIPT_KEYS:
                hits.append(child)
            hits.extend(_scan_prohibited_keys(value, child))
    elif isinstance(payload, list | tuple):
        for idx, value in enumerate(payload):
            hits.extend(_scan_prohibited_keys(value, f"{path}[{idx}]"))
    return hits


def validate_g4_v04_confirmatory_receipt(
    receipt: Mapping[str, Any],
    *,
    records: Sequence[Mapping[str, Any]] | None = None,
    group_records_bytes: bytes | None = None,
    replay_atol: float = 1e-12,
) -> dict[str, Any]:
    """Fail-closed schema, signature, firewall, rank, and replay validator for a G4 v0.4 receipt."""
    if receipt.get("schema_version") != V04_RECEIPT_SCHEMA_VERSION:
        raise ValueError(f"unsupported G4 v0.4 receipt schema: {receipt.get('schema_version')!r}")
    if receipt.get("raw_activations_persisted_in_receipt") is not False:
        raise ValueError("G4 v0.4 receipt must declare raw_activations_persisted_in_receipt=false")
    if receipt.get("prompt_text_persisted_in_receipt") is not False:
        raise ValueError("G4 v0.4 receipt must declare prompt_text_persisted_in_receipt=false")

    prohibited_hits = _scan_prohibited_keys(receipt)
    if prohibited_hits:
        raise ValueError(f"G4 v0.4 receipt contains prohibited raw-payload keys: {prohibited_hits}")

    claimed_sha = receipt.get("receipt_sha256")
    if not isinstance(claimed_sha, str) or len(claimed_sha) != 64:
        raise ValueError("G4 v0.4 receipt missing valid receipt_sha256")
    body = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
    computed_sha = hashlib.sha256(
        json.dumps(body, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    if computed_sha != claimed_sha:
        raise ValueError(f"G4 v0.4 receipt_sha256 mismatch: expected {computed_sha}, got {claimed_sha}")

    split = receipt.get("split_summary")
    if not isinstance(split, Mapping):
        raise ValueError("G4 v0.4 receipt missing split_summary")
    if int(split.get("cross_split_shared_prompt_texts", -1)) != 0:
        raise ValueError("G4 v0.4 receipt reports non-zero cross-split prompt-text overlaps")
    if int(split.get("duplicate_prompt_sequences", -1)) != 0:
        raise ValueError("G4 v0.4 receipt reports duplicate prompt sequences")
    if float(split.get("primary_structured_fraction", 0.0)) < DEFAULT_MIN_PRIMARY_STRUCTURED_FRACTION:
        raise ValueError("G4 v0.4 receipt primary_structured_fraction below minimum 0.5")
    if split.get("replication_opened") is not False:
        raise ValueError("G4 v0.4 receipt must keep replication unopened")

    rank_checks = receipt.get("rank_checks")
    if not isinstance(rank_checks, Mapping):
        raise ValueError("G4 v0.4 receipt missing rank_checks")
    for matrix_name in ("train_input", "train_target", "flat_train"):
        check = rank_checks.get(matrix_name)
        if not isinstance(check, Mapping) or int(check.get("rank", -1)) != int(check.get("columns", 0)):
            raise ValueError(f"G4 v0.4 receipt {matrix_name} is not full rank")

    flop = receipt.get("flop_accounting")
    if not isinstance(flop, Mapping) or flop.get("extrapolated_from_primary_subset") is not False:
        raise ValueError("G4 v0.4 receipt FLOP accounting must set extrapolated_from_primary_subset=false")

    replayed_macro_error: float | None = None
    if group_records_bytes is not None:
        observed_records_sha = hashlib.sha256(group_records_bytes).hexdigest()
        if observed_records_sha != receipt.get("group_records_sha256"):
            raise ValueError("G4 v0.4 group_records_sha256 mismatch")

    if records is not None:
        record_prohibited = _scan_prohibited_keys(list(records))
        if record_prohibited:
            raise ValueError(f"G4 v0.4 group records contain prohibited raw-payload keys: {record_prohibited}")
        replayed = analyze_g4_v04(
            records,
            metric_names=list(receipt["metric_names"]),
            flat_feature_names=list(receipt["flat_feature_names"]),
            tolerance=0.5,
            permutation_draws=int(receipt["controls"]["target_permutation_null"]["n_draws"]),
            permutation_alpha=0.05,
            require_prompt_uniqueness=True,
        )
        replayed_macro_error = float(replayed["candidate"]["evaluation"]["macro_error"])
        claimed_macro_error = float(receipt["candidate"]["evaluation"]["macro_error"])
        if not math.isclose(replayed_macro_error, claimed_macro_error, rel_tol=replay_atol, abs_tol=replay_atol):
            raise ValueError(
                f"G4 v0.4 replay macro_error mismatch: replayed={replayed_macro_error} vs receipt={claimed_macro_error}"
            )
        if bool(replayed["predictive_pass"]) != bool(receipt["predictive_pass"]):
            raise ValueError("G4 v0.4 replay predictive_pass disagrees with receipt")

    return {
        "valid": True,
        "run_id": receipt.get("run_id"),
        "receipt_sha256": computed_sha,
        "overall_g4_v04_verdict": receipt.get("overall_g4_v04_verdict"),
        "g5_ruling": receipt.get("g5_ruling"),
        "replayed_macro_error": replayed_macro_error,
    }
