# Neural Geometry G5 Fixed-Map Localization Preregistration & Preflight v0.6

- **Protocol:** `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.6.json`
- **Validator:** `system_resonance.neural_g5_v06` (`system-resonance-validate-neural-g5-v06`)
- **Status:** `valid_but_blocked_pending_one_shot_authorization` (`E1` design/preflight instrument; `execution_authorized = false`)
- **Date:** 2026-12-25

## Why v0.6 Is a Successor to v0.5

The G5 v0.5 one-shot (`pythia410m-g5-localization-20261225-v0.5`) was executed once on the M5 Pro and completed with exit status `2`: a valid aggregate-only package with zero eligible final-token candidate cells (`4` `control_equivalent_neighbor`, `5` `partial_or_heterogeneous_neighbor`; every cell failed the frozen predictive gate with `2/6` groups within `0.50`).
A payload-free diagnosis of the published package found the simple cause: G5 record generation was using the legacy G3R v0 proxy metric adapter (`[PS, SO, LGD, PSE]`) instead of the formal-v1 G4 v0.4 vector (`[PSE_v1, Spearman_fidelity, LGD_v1, neighbor_edge_recall]`) that the frozen affine-ridge map and normalizer were fit on.
All 234 v0.5 records had `LGD == PSE` and `PS == 1/(1 + PSE)`; their median normalized component 3 z-score was `+3.67` (input) and `+2.78` (target) against the G4 training basis.
The three shuffled-label controls failed in all nine cells (`0/27` within `0.50`).

The v0.6 protocols keep the frozen G4 v0.4 map, the nine-cell grid, the 26-group opened roster, the four sealed `letters` replication groups, and the structured-subgroup caveat (`0.604975`).
The v0.6 producer computes the formal-v1 vector with `formal_v1_metric_vector_at_token` and fails closed if record metric metadata does not match the frozen metric name order.
The consumed v0.5 one-shot is hash-bound as a no-retry predecessor.

## Frozen Shortcut & Retained G4 v0.4 Caveats

1. **Exact frozen formal-v1 map (`PSE_v1`, `Spearman_fidelity`, `LGD_v1`, `neighbor_edge_recall`):**
   - Reconstructed and hash-verified directly from `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.4/group_records.jsonl` (`selected_penalty = 1.0`, unpenalized ridge intercept, train-only median/IQR normalizer).
   - `coefficient_matrix_sha256`: `4356cc724b56c8317b40bd7121f36a99bfd761bee6d78063468163244f3b6c6a`
   - `normalizer_sha256`: `c98aa0ab7e5b3d4e8e724f3e89646fc948a33fab46a3d3c4e237f91d25895273`
2. **Explicit G4 v0.4 subgroup caveat:** `4/6` primary groups were `<= 0.50` and the three structured primary groups had `macro_nrmse = 0.604975`.
   Every G5 cell must report overall, structured, control, per-group coverage, and raw per-metric RMSE separately and must beat all four frozen controls on the structured subgroup.
3. **Roster firewall:** 9 cells x 26 opened groups = 234 observations; the 4 `letters`-family replication groups remain sealed (`replication_opened = false`); the 6 G3R-consumed or duplicate prompt sets stay excluded.

## Consumed v0.5 Predecessor

- v0.5 design: `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.5.json` (`83f8e24f...`)
- v0.5 consumer binding: `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.5.json` (`28709650...`)
- Consumed run: `pythia410m-g5-localization-20261225-v0.5`
- Package ID: `g5-scientific-cd9be85b-b3e1-47f0-955f-ab5dc7cbeb9a`
- Package manifest SHA-256: `413fe3bafa566fe067ba6293dcc7a37de6be0560e5ccff370cf84f1706a0795e`
- Armed protocol SHA-256: `2f27a129d60db48070fc1a31db0d842d3b6cd7d88d659de6a9f24a2b7f17c189`
- Preflight receipt SHA-256: `434443fa16031c88b3856a9bfe387da6404c3a47f7b232323fda907448c1939d`
- Attempt receipt SHA-256: `d1ebef20aa88488311a953030bd3cac180b9eda9240a8a0e72427e2a439e44c5`
- Outcome: completed with zero candidate cells, authorization consumed, `NO_RETRY`.

## Validation

```sh
uv run pytest tests/test_neural_g5_v06.py -q
uv run system-resonance-validate-neural-g5-v06 --repo-root .
```
