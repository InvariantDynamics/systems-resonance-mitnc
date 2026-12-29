# Neural Geometry G5 v0.6 Fixed-Map Localization Result

- **Protocol:** `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.6.json`
- **Run ID:** `pythia410m-g5-localization-20261225-v0.6`
- **Package ID:** `g5-scientific-794b42f1-74ec-4ad8-8a91-abc6fe765f03`
- **Disposition:** `G5_V06_ONE_SHOT_COMPLETED_SEVEN_OF_NINE_CANDIDATE_FIXED_MAP_NEIGHBOR_CELLS`
- **Retry disposition:** `NO_RETRY`
- **Date:** 2026-12-25

## Outcome

The owner-authorized G5 v0.6 one-shot was executed once on the M5 Pro (Apple M5 Pro, 24 GiB, CPU float16) in the formal-v1 G4 metric basis and completed with exit status `0`. The aggregate-only package is valid, all 16 required checks pass, and **7 of 9 cells are classified `candidate_fixed_map_neighbor`** (`candidate_final_token_cell_count = 7`, `scientific_candidate_found = true`). The four sealed `letters` replication groups remained sealed.

| Classification | Count |
| --- | ---: |
| `candidate_fixed_map_neighbor` | 7 |
| `predictive_only_neighbor` | 1 |
| `partial_or_heterogeneous_neighbor` | 1 |

- All four `fixed-gap-12` cells (layers 4, 6, 8, 10 to targets 16, 18, 20, 22) and `fixed-target-24` layers 8, 10, 14 passed both the predictive gate and the positive cost gate (candidate macro errors `0.277675` to `0.398415`; all beat all four frozen controls).
- `fixed-target-24__layer16-to24` passed the predictive gate (`macro_error = 0.422752`) but failed the cost gate (`shortcut_gain = -0.142382`).
- `observer-ablation__layer12-penultimate-to24-final` failed the predictive tolerance (`macro_error = 0.599954 > 0.50`, `5/6` groups within `0.50`) and remains atlas-ineligible by frozen design.

The v0.5 result had used the legacy G3R v0 proxy vector (`[PS, SO, LGD, PSE]`, `LGD == PSE` in all 234 records) instead of the formal-v1 vector (`[PSE_v1, Spearman_fidelity, LGD_v1, neighbor_edge_recall]`). The v0.6 package carries the formal-v1 names, `local_radius = 1.0`, finite positive `scale_fit`, and zero `LGD == PSE` rows; median z-scores against the G4 training basis are within `[-0.22, +0.26]`.

## Exact package binding

- Package manifest SHA-256: `0d8e4888479a97d864d405094a6bea1070722db7d8053702930bbff6f0d2de30`
- Armed execution protocol SHA-256: `a9139e12664119dff527bdacc6fc2b19afdb64280242ab049b12c8c15c5d8eb9`
- Preflight receipt SHA-256: `0406b6ebe3901424a3912e1b8eee19e6e03adf263ed9d75e64cafb96519a1468`
- Preflight binding SHA-256: `dc99ddfb89532675049cb08e6ed8e71c29272a6913dd268bd2410b3872bdf48a`
- Attempt receipt SHA-256: `c90fb5cd99bc5ae2c3ed468f5f04b60655f1240105cbaef1d550723616a099b8`
- Run log SHA-256: `5b8f2ef72ae160047b09bf44e01d3b948cbb0571dd40a7381f6c87ade6d4ce27`
- Producer commit: `24da0f454d8c9c4263ae691d342c138681c5a1c9`
- Consumer commit: `3ad0bb1f8c182b0d5a56ef9540fc78da157d15af`
- Output: `$NG_LAB_ROOT/system-resonance/g5/2026-12-25-pythia410m-g5-v0.6/package` on the M5 Pro (outside Git)

## Produced artifacts

| Package file | SHA-256 |
| --- | --- |
| `execution/measurement_lock.json` | `bc22b4c0b7ffaa1a6e4a29f7b408802c55a819c6a2dd8eb4fcbf6c483f3248c0` |
| `records/cell_group_records.jsonl` | `680f164b26bcffeb005617a7fd37b79f111b1e501a43be24069514c2658b6f2e` |
| `results/cell_results.json` | `7245d5b71ef8fc43e6b1e353945504a3871e9aaeb8216c9c08afc4a6225f4f89` |
| `cost/cell_cost_ledger.json` | `c7cd48ccfeaff16dcb9840f26de15212fcf317e9d55a42605c47cc8b8fee5aea` |
| `conformance/checks.json` | `545539e6a15f48a8310c0e1989704eb950caacb9970d22a65c3d559839a2de42` |
| `provenance/provenance.json` | `6414b0d88ccd377c84beee8d8c960b292dde01180348048241968aeda2e822fb` |
| `operations/telemetry.json` | `7ae54669e36a22333fea786663dd4782722f17747bea066212f56bf72e388768` |
| `package_manifest.json` | `0d8e4888479a97d864d405094a6bea1070722db7d8053702930bbff6f0d2de30` |

## Evidence and claim boundary

The package is an exact inherited finite-roster G5 localization result on offline Pythia-410M. It supports only the statement that, under the frozen 9-cell / 26-group design and frozen G4 v0.4 formal-v1 affine-ridge map, seven neighboring cells meet the preregistered pocket-candidate gate. It does not establish fresh-prompt generalization, replication, scaling, allometry, mechanism, a resonance episode, measured operational savings, atlas admission, or product readiness. The four sealed `letters` replication groups remain sealed.

The v0.4 and v0.5 one-shots are consumed and remain no-retry; the v0.6 one-shot is consumed and `retry_under_same_protocol_authorized = false`. Any further G5 measurement requires a new versioned protocol, fresh preflight receipt, and separate explicit owner one-shot authorization.

## Preserved limitation

The producer package validator `ng-validate-system-resonance-g5-localization-package` accepts the package (`valid = true`, `candidate_final_token_cell_count = 7`). The independent consumer structural replay `system-resonance-validate-neural-g5-v06-execution --validate-package` initially rejected the package with `ValueError: G5 v0.6 scientific artifact binding failed` because the producer manifest stores `artifacts` keyed by role with `{path, sha256, size_bytes}` while the consumer `_artifact_hashes` built a path-keyed `{sha256, size_bytes}` mapping. This pre-existing consumer schema mismatch was fixed in a separate follow-up change to `system_resonance.neural_g5_v06_execution` (role-keyed `PACKAGE_ARTIFACT_ROLES`, path plus sha256 plus size_bytes); re-running the consumer structural replay on the preserved package now returns `valid = true` with `record_count = 234`, `group_count = 26`, `cell_count = 9`, and `replication_opened = false`. The producer result is unchanged.
