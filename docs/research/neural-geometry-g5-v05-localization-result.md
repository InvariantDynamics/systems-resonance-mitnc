# Neural Geometry G5 v0.5 Fixed-Map Localization Result

- **Protocol:** `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.5.json`
- **Run ID:** `pythia410m-g5-localization-20261225-v0.5`
- **Package ID:** `g5-scientific-cd9be85b-b3e1-47f0-955f-ab5dc7cbeb9a`
- **Disposition:** `G5_V05_ONE_SHOT_COMPLETED_NO_ELIGIBLE_FINAL_TOKEN_CANDIDATE_CELL`
- **Retry disposition:** `NO_RETRY`
- **Date:** 2026-12-25

## Outcome

The owner-authorized G5 v0.5 one-shot was executed once on the M5 Pro (Apple M5 Pro, 24 GiB, CPU float16) and completed with exit status `2`: **no eligible final-token candidate cell was found** (`candidate_final_token_cell_count = 0`, `scientific_candidate_found = false`). The package was published atomically outside Git with all 16 required checks passing; no failure receipt was written because the package completed.

Nine cells were evaluated over the 26 opened G4 v0.4 groups (234 records); the four sealed `letters` replication groups remained sealed.

| Classification | Count |
| --- | ---: |
| `candidate_fixed_map_neighbor` | 0 |
| `control_equivalent_neighbor` | 4 |
| `partial_or_heterogeneous_neighbor` | 5 |

Every cell failed `predictive_gate_passed`: `2/6` claim-bearing groups were within the `0.50` tolerance in the eight final-token cells (`1/6` in the penultimate-token observer ablation cell) against the required `4/6`. Candidate macro errors ranged from `0.777819` to `0.929601`.

## Exact package binding

- Package manifest SHA-256: `413fe3bafa566fe067ba6293dcc7a37de6be0560e5ccff370cf84f1706a0795e`
- Armed execution protocol SHA-256: `2f27a129d60db48070fc1a31db0d842d3b6cd7d88d659de6a9f24a2b7f17c189`
- Preflight receipt SHA-256: `434443fa16031c88b3856a9bfe387da6404c3a47f7b232323fda907448c1939d`
- Attempt receipt SHA-256: `d1ebef20aa88488311a953030bd3cac180b9eda9240a8a0e72427e2a439e44c5`
- Producer commit: `e33b0816996fd36e3c39e2d9d532b10e306a77d2`
- Consumer commit: `8dacd4b9c96ff9750c172622a1585e20755ed347`
- Output: `$NG_LAB_ROOT/system-resonance/g5/2026-12-25-pythia410m-g5-v0.5/package` on the M5 Pro (outside Git)

## Produced artifacts

| Package file | SHA-256 |
| --- | --- |
| `execution/measurement_lock.json` | `43c35b1e5ed5cc3c1453999b855e9075b0cc3841cf7563c3f23c6989569637fa` |
| `records/cell_group_records.jsonl` | `c1cb316d83734aa2a84bd236d53f6ed856872a93ee02e3ec71e3cfe23948fa81` |
| `results/cell_results.json` | `2c427c6662371ae0b3d245aafb6d16f64d6e0cbced9787857076107d623ed16b` |
| `cost/cell_cost_ledger.json` | `c7cd48ccfeaff16dcb9840f26de15212fcf317e9d55a42605c47cc8b8fee5aea` |
| `conformance/checks.json` | `545539e6a15f48a8310c0e1989704eb950caacb9970d22a65c3d559839a2de42` |
| `provenance/provenance.json` | `7f17aeb3e0550cf6611b019ed3c2e4dd11e8b42e950a6feb045c6492f485fc05` |
| `operations/telemetry.json` | `07eee36e7f7961d1d4cca9760fd6f712747b87cb059741b3175d26391110f8b9` |
| `package_manifest.json` | `413fe3bafa566fe067ba6293dcc7a37de6be0560e5ccff370cf84f1706a0795e` |

## Evidence and claim boundary

The package is an exact inherited finite-roster G5 localization result on offline Pythia-410M. It supports only the negative statement that the frozen G4 v0.4 fixed map did not meet the preregistered pocket-candidate gate in any of the eight neighboring final-token cells or the penultimate-token observer ablation cell. It does not establish absence of pockets elsewhere, fresh-prompt generalization, replication, scaling, allometry, mechanism, a resonance episode, measured operational savings, atlas admission, or product readiness.

The v0.4 one-shot (`pythia410m-g5-localization-20261224-v0.4`) was consumed and failed on 2026-12-25 on distance-unit pair-count validation and cannot be retried. The v0.5 one-shot is consumed and `retry_under_same_protocol_authorized = false`. Any further G5 measurement requires a new versioned protocol, fresh preflight receipt, and separate explicit owner one-shot authorization.

## Preserved limitation

The producer package validator `ng-validate-system-resonance-g5-localization-package` accepts the package (`valid = true`). The independent consumer structural replay (`system-resonance-validate-neural-g5-v05-execution --validate-package`) rejects this first real package with `ValueError: G5 v0.5 package must reference this consumer binding for roster and semantics` because the producer provenance schema does not emit `consumer_binding_sha256` (and the structural replay expects the consumer binding's `claims_not_supported` list). This pre-existing schema gap is recorded for a separately versioned consumer fix; no post-result validator change was made.
