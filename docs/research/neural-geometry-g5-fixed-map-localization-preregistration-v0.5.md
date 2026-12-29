# Neural Geometry G5 Fixed-Map Localization Preregistration & Preflight v0.5

- **Protocol:** `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.5.json`
- **Validator:** `system_resonance.neural_g5_v05` (`system-resonance-validate-neural-g5-v05`)
- **Status:** `valid_but_blocked_pending_one_shot_authorization` (`E1` design/preflight instrument; `execution_authorized = false`)
- **Date:** 2026-12-25

## Why v0.5 Is a Successor to v0.4

The G5 v0.4 one-shot (`pythia410m-g5-localization-20261224-v0.4`) was executed once on 2026-12-25 and **failed after consuming the one-shot authorization** during scientific record validation (`ValueError: G5 scientific prompt or pair counts drifted`).
The failure was a validation bug: `pair_count` is counted over structure distance units, not source prompts.
The repair is merged in `neural-geometry` `4c41219`, and the v0.4 contract forbids retry under the same protocol (`retry_under_same_protocol_permitted = false`).

G5 v0.5 preserves the v0.4 design, the frozen G4 v0.4 formal-v1 affine-ridge map, the nine-cell grid, the 26-group opened roster, the four sealed `letters` replication groups, and the structured-subgroup caveat (`0.604975`).
It changes only the protocol version, the fresh one-shot run identity and lab path, and the explicit hash-bound record of the consumed v0.4 failure as a predecessor that may never be retried.

## Frozen Shortcut & Retained G4 v0.4 Caveats

1. **Exact frozen formal-v1 map (`PSE_v1`, `Spearman_fidelity`, `LGD_v1`, `neighbor_edge_recall`):**
   - Reconstructed and hash-verified directly from `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.4/group_records.jsonl` (`selected_penalty = 1.0`, unpenalized ridge intercept, train-only median/IQR normalizer).
   - `coefficient_matrix_sha256`: `4356cc724b56c8317b40bd7121f36a99bfd761bee6d78063468163244f3b6c6a`
   - `normalizer_sha256`: `c98aa0ab7e5b3d4e8e724f3e89646fc948a33fab46a3d3c4e237f91d25895273`
   - Zero refitting, reselection, or normalizer refitting is permitted on G5 cells.
2. **Explicit G4 v0.4 subgroup caveat carried into G5 v0.5 evaluation:**
   - Although `G4 v0.4` passed overall (`macro_nrmse = 0.419148 <= 0.50`, `p = 0.000999`), only `4/6` primary groups fell `<= 0.50` and the 3 structured primary groups had `macro_nrmse = 0.604975`.
   - `G5 v0.5` mandates separate reporting of `overall_primary_macro_nrmse`, `structured_primary_subgroup_macro_nrmse`, `control_primary_subgroup_macro_nrmse`, `per_group_within_0_50_count`, and `raw_per_metric_rmse` in every cell, and requires structured-subgroup superiority over all four frozen controls.
3. **Roster firewall:**
   - Evaluates the 9 frozen cells (8 final-token neighbor cells + 1 non-expanding penultimate-token observer ablation cell) across the 26 leak-free opened v0.4 groups (`234` observations).
   - Permanently excludes the 6 G3R-consumed and duplicate prompt sets (`weekdays*`, `compass_octants_fullword*`, `months_line_order_control_v0`) and keeps the 4 `letters`-family replication groups sealed (`replication_opened = false`).

## Consumed v0.4 Predecessor

- v0.4 design: `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.4.json` (`85ccae42…`)
- v0.4 consumer binding: `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.4.json` (`d9563ad5…`)
- Consumed run: `pythia410m-g5-localization-20261224-v0.4`
- Armed protocol SHA-256: `abbcf78585ceed25e7cc8faf457e6b35d829c5c5ad5e5963f0b64026b0960ae5`
- Preflight receipt SHA-256: `f269d21ff9cc2afa651f6f818467c1225acd93784954343dd6b0fd75d48fd8e2`
- Attempt receipt SHA-256: `9d5a23e2cf7f323fbf7a7e26f9d5ee0e2947769a1f035c47a6fec66830570442`
- Failure receipt SHA-256: `07a9ee6cb8365021a820f7b528e7acadec30ef486746b81eb11b962705548cd2`
- Outcome: `FAILED`, authorization consumed, no package published, `NO_RETRY`.

## Validation

```sh
uv run pytest tests/test_neural_g5_v05.py -q
uv run system-resonance-validate-neural-g5-v05 --repo-root .
```
