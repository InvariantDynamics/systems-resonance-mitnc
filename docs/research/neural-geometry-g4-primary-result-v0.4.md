# Neural Geometry G4 primary result v0.4 (Confirmatory Remediation Re-Run)

Result state: `confirmatory_pass` (`system_resonance.neural_g4_v04.analyze_g4_v04`)

Evidence stage: `E2` internally controlled, exact-roster confirmatory result (remediated formal-v1 targets and cross-split prompt-text firewall)

G5 ruling: `ELIGIBLE_FOR_SEPARATE_G5_REAUTHORIZATION` (under a new G5 v0.4 protocol bound to the formal-v1 G4 v0.4 map; legacy G5 v0.3 remains permanently retired because it bound to the invalidated v0.3 map)

Replication state: unopened and unauthorized under v0.4 (4 `letters`-family groups sealed)

## Decision and claim boundaries

G4 v0.4 passes every fail-closed check in `system_resonance.neural_g4_v04` on real offline Pythia-410M activations (`EleutherAI/pythia-410m-deduped`, revision `c4fc8d586d62df497f1f9b69d66d3ca419992d3e`, 8 attested files, `1,824,952,788` bytes, CPU `float32`, `local_files_only=True`):

- **Zero cross-split leakage:** `0` duplicate prompt sequences and `0` overlapping prompt texts across `shortcut_training` (14), `shortcut_calibration` (6), `primary_evaluation` (6), and `replication` (4, sealed). Primary split is balanced `50%` structured (`3 structured + 3 control`).
- **Full-rank non-degenerate matrices:** `train_input` rank `4/4` (`cond = 5.75`), `train_target` rank `4/4` (`cond = 7.06`), `flat_train` rank `4/4` (`cond = 10.93`).
- **Exact direct replay:** `max_state_abs_err = 0.0`, `max_vec_abs_err = 0.0` across all 26 opened groups.
- **Primary normalized macro RMSE:** **`0.419148 <= 0.50`** (`selected_penalty = 1.0` on calibration only; unpenalized ridge intercept; train-only median/IQR normalizers).
- **Beats every control:** lower macro RMSE than `layer_persistence` (`0.643210`, -34.8%), `training_mean` (`1.068822`, -60.8%), and non-degenerate `flat_feature_ablation` (`1.278931`, -67.2%).
- **Statistical significance under multi-draw nulls (`B = 1000`, `seed = 73021`):**
  - Row target-permutation null: **`p = 0.000999`** (0/1000 null draws `<= 0.419148`; null mean `1.086914`, p05 `0.754930`).
  - Coupled family-block permutation null: **`p = 0.000999`** (0/1000 null draws `<= 0.419148`; null mean `1.018229`, p05 `0.688804`).
- **Honest amortized FLOP accounting (`extrapolated_from_primary_subset = false`):** mean baseline `3.232e11` FLOPs/query vs mean shortcut `1.851e11` FLOPs/query (including explicit `O(n^2 d)` distance cost and ridge evaluation), break-even **`46.65` queries**, recurring-60 log shortcut gain **`+0.099851 > 0`**.

### Retained caveats and limitations (must remain explicit)

1. **Legacy v0.3 per-group coverage bar (`>= 5/6`) was not met:** `4 of 6` primary groups fall within `<= 0.50` (`clock_hours_shuffled_labels_v0 = 0.1829`, `clock_hours_v0 = 0.3731`, `mod10_residues_shuffled_labels_v0 = 0.4258`, `months_offset_addition_multitemplate_answered_shuffled_labels_v0 = 0.0913`), while `mod10_residues_v0` (`0.6396`) and `months_offset_addition_multitemplate_answered_v0` (`0.8022`) exceed `0.50`.
2. **Structured-vs-control subgroup asymmetry:** The 3 structured primary groups have macro normalized RMSE **`0.604975 > 0.50`** (still beating `layer_persistence = 0.984498` by 38.5%, `training_mean = 1.460379` by 58.6%, and `flat_feature_ablation = 1.768653` by 65.8%), whereas the 3 shuffled-label controls have macro RMSE `0.233322`. Raw per-metric RMSE is small across all four formal-v1 observables (`PSE_v1 = 0.0567`, `Spearman_fidelity = 0.1275`, `LGD_v1 = 0.2171`, `neighbor_edge_recall = 0.1514`); normalized error on structured tasks is amplified by the narrow training IQR of `Spearman_fidelity` (`0.1764`).
3. **Narrow E2 scope:** This result does not establish cross-model transfer, global computational reducibility, a resonance episode, measured operational wall-clock/energy savings, or scaling/allometry.

## Frozen roster, exclusions, and family-level split lock

Starting from all 36 prompt sets in `neural-geometry` remediation commit `6d49956`:

- **Excluded (6 sets):** `weekdays_v0`, `weekdays_shuffled_labels_v0` (permanently consumed in G3R); `weekdays_line_order_control_v0` (shares 7/7 prompt texts and sequence with G3R-consumed `weekdays_v0`); `compass_octants_fullword_v0`, `compass_octants_fullword_shuffled_labels_v0` (exact duplicate sequences of `compass_octants*`); `months_line_order_control_v0` (exact duplicate sequence of `months_v0`).
- **Remaining 30 unique-sequence sets** partitioned into **13 prompt-text-disjoint connected components**, assigned atomically via deterministic SHA-256 hashing (`split_salt = "systems-resonance-pythia410m-g4-v0.4"`) BEFORE model load:
  - `shortcut_training`: **14 groups** (6 components: 6 structured, 8 control)
  - `shortcut_calibration`: **6 groups** (3 components: 3 structured, 3 control)
  - `primary_evaluation`: **6 groups** (3 components: 3 structured, 3 control = 50.0% structured)
  - `replication` (sealed/unopened): **4 groups** (1 component: `letters` family)

## Primary evaluation table

| Group (`primary_evaluation`) | Control? | Candidate RMSE | Layer-12 Persistence | Training Mean | Flat Ablation | `<= 0.50` |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `clock_hours_shuffled_labels_v0` | Yes | `0.182894` | `0.270406` | `0.630170` | `0.784330` | Yes |
| `clock_hours_v0` | No | `0.373061` | `0.590823` | `1.335309` | `1.187961` | Yes |
| `mod10_residues_shuffled_labels_v0` | Yes | `0.425820` | `0.373013` | `0.696751` | `0.888869` | Yes |
| `mod10_residues_v0` | No | `0.639644` | `0.595309` | `1.722758` | `1.512964` | No |
| `months_offset_addition_multitemplate_answered_shuffled_labels_v0` | Yes | `0.091250` | `0.262346` | `0.704875` | `0.694425` | Yes |
| `months_offset_addition_multitemplate_answered_v0` | No | `0.802221` | `1.767363` | `1.323072` | `2.605033` | No |
| **Macro (all 6)** | **50% struct** | **`0.419148`** | **`0.643210`** | **`1.068822`** | **`1.278931`** | **4/6** |
| **Structured subgroup (3)** | **No** | **`0.604975`** | **`0.984498`** | **`1.460379`** | **`1.768653`** | **1/3** |
| **Control subgroup (3)** | **Yes** | **`0.233322`** | **`0.301922`** | **`0.677266`** | **`0.789208`** | **3/3** |

## Artifacts

- **Raw activations & pairwise distances (strictly outside Git):** `$NG_LAB_ROOT/system-resonance/g4/2026-12-24-pythia410m-g4-primary-v0.4/`
- **Metadata-only hash-bound receipt (Git):** `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.4/receipt.json` (`receipt_sha256 = b0db4eaaaf03afa12a1f2a68994f80dc65d99e9fe57c5dbb7f34240c06e1f7a0`; integrity is SHA-256 content binding, not a cryptographic signature)
- **Metadata-only replay records (Git, zero prompt text / zero raw hidden states):** `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.4/group_records.jsonl` (`sha256 = 63befd1b213bcdb0a3fd208692bdab62935bd32245c79a9bc9e748462877636a`)
