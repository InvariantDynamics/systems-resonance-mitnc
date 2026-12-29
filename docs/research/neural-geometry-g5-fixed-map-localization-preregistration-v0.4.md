# Neural Geometry G5 Fixed-Map Localization Preregistration & Preflight v0.4

- **Protocol:** `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.4.json`
- **Validator:** `system_resonance.neural_g5_v04` (`system-resonance-validate-neural-g5-v04`)
- **Status:** `valid_but_blocked_pending_one_shot_authorization` (`E1` design/preflight instrument; `execution_authorized = false`)

## Why v0.4 Replaces Retired v0.2 / v0.3

Historical `G5 v0.2` and `G5 v0.3` bound to `G4 v0.3`, which was permanently invalidated during remediation due to `LGD == PSE` target duplication and cross-split `compass_octants` prompt-text leakage. `G5 v0.4` permanently retires `v0.2` and `v0.3` and binds exclusively to the remediated `G4 v0.4` confirmatory Pythia-410M receipt (`f5f8aaed1bff32b58f3801a4470ac86cd43761bb217cd0bdcd069b6f639a8922`).

## Frozen Shortcut & Retained G4 v0.4 Caveats

1. **Exact frozen formal-v1 map (`PSE_v1`, `Spearman_fidelity`, `LGD_v1`, `neighbor_edge_recall`):**
   - Reconstructed and hash-verified directly from `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.4/group_records.jsonl` (`selected_penalty = 1.0`, unpenalized ridge intercept, train-only median/IQR normalizer).
   - `coefficient_matrix_sha256`: `4356cc724b56c8317b40bd7121f36a99bfd761bee6d78063468163244f3b6c6a`
   - `normalizer_sha256`: `c98aa0ab7e5b3d4e8e724f3e89646fc948a33fab46a3d3c4e237f91d25895273`
   - Zero refitting, reselection, or normalizer refitting is permitted on G5 cells.
2. **Explicit G4 v0.4 subgroup caveat carried into G5 v0.4 evaluation:**
   - Although `G4 v0.4` passed overall (`macro_nrmse = 0.419148 <= 0.50`, `p = 0.000999`), only `4/6` primary groups fell `<= 0.50` and the 3 structured primary groups had `macro_nrmse = 0.604975` (amplified by narrow training IQR on `Spearman_fidelity`, while still beating all controls by 38–66%).
   - `G5 v0.4` mandates separate reporting of `overall_primary_macro_nrmse`, `structured_primary_subgroup_macro_nrmse`, `control_primary_subgroup_macro_nrmse`, `per_group_within_0_50_count`, and `raw_per_metric_rmse` in every cell, and requires structured-subgroup superiority over all four frozen controls.
3. **Roster firewall:**
   - Evaluates the 9 frozen cells (8 final-token neighbor cells + 1 non-expanding penultimate-token observer ablation cell) across the 26 leak-free opened v0.4 groups (`234` observations).
   - Permanently excludes the 6 G3R-consumed and duplicate prompt sets (`weekdays*`, `compass_octants_fullword*`, `months_line_order_control_v0`) and keeps the 4 `letters`-family replication groups sealed (`replication_opened = false`).
