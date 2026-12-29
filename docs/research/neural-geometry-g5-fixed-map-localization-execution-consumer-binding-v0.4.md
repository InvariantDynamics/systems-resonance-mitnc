# Neural Geometry G5 Fixed-Map Localization Execution — Independent Consumer Binding v0.4

- **Protocol:** `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.4.json`
- **Validator:** `system_resonance.neural_g5_v04_execution` (`system-resonance-validate-neural-g5-v04-execution`)
- **Status:** `valid_but_blocked_pending_producer_reconciliation_and_owner_one_shot_authorization` (`E1` consumer contract instrument; `execution_authorized = false`)
- **Date:** 2026-12-25

## What This Binding Is

This is the independent Systems Resonance consumer contract for the future G5 v0.4 fixed-map localization measurement. It binds, digest-pinned and replay-validated on every call:

1. The blocked v0.4 design preregistration (`85ccae42…`), which is revalidated in memory — including its G4 v0.4 receipt replay, frozen 5×4 formal-v1 affine-ridge map and train-only normalizer digests, cross-split prompt firewall, and structured-subgroup caveat (`0.604975`) — before any consumer verdict is issued.
2. The Neural Geometry producer at `origin/main` commit `215f786b1f8049b3750e499a289161492c4514f7`, including the guarded scientific entrypoint `src/neural_geometry/system_resonance_g5_execution.py` (`c079c573…`) and its fake-runtime test file (`8f73456c…`). Producer file verification is optional at contract-validation time and mandatory before any execution; this supersedes the v0.4 preregistration producer floor `0896c3ce…`.
3. The frozen Pythia-410M model identity (`EleutherAI/pythia-410m-deduped` @ `c4fc8d58…`, 8 files, `1,824,952,788` bytes, attestation manifest `050468e3…`) with mandatory fresh byte revalidation before any model load.

## Why Execution Remains Blocked

The consumer validation found four producer reconciliation deltas, each recorded in the binding and each required to be closed by a separate reviewed producer change before any execution:

| Item | Producer today | v0.4 design | Required change |
|---|---|---|---|
| `record-roster-v04` | Requires exactly 270 records / 30 opened groups (`opened-thirty-group-roster`, `complete-270-record-table`) | 26 opened groups, 234 observations, 4 `letters` replication groups sealed | Validate the v0.4 roster; rename checks to `opened-twentysix-group-roster`, `complete-234-record-table` |
| `design-protocol-identity` | Binds design preregistration v0.2 | v0.2 permanently retired (invalidated G4 v0.3) | Bind the v0.4 preregistration digest |
| `retired-readiness-predecessor` | Requires readiness preflight v0.3 | v0.3 permanently retired (invalidated G4 v0.3) | Consume the v0.4 consumer preflight receipt |
| `authorization-arming` | `validate_execution_protocol` requires armed flags and `one_shot_localization_execution_authorized` | This binding holds every authorization flag false | Arming is a separate future change requiring explicit owner one-shot authorization |

## Consumer Surfaces

- **Contract validation** (default): revalidates the design preregistration in memory, verifies the frozen roster (9 cells × 26 groups = 234 observations, replication sealed), the model binding, the package contract, and the all-false authorization block; optionally verifies producer file digests and git ancestry against a supplied producer checkout.
- **Consumer preflight receipt** (`--build-preflight-receipt`): records the consumer commit, module/test digests, producer binding, and required-absent outside-Git paths; `execution_ready = false`, `scientific_execution_authorized = false`; self-hashed (`receipt_sha256`).
- **Package structural replay** (`--validate-package`): for a future completed package only — exact 8-file set, schema identities, 234-record v0.4 roster with unique cell-by-group coverage, renamed 16-check roster with retired v0.3 check identifiers rejected, no-raw-payload field scan, sealed-replication telemetry, manifest artifact-hash binding, and the requirement that the package reference this consumer binding without claiming execution under the blocked binding. Metric-table replay is deferred to the reconciled producer replay validator.

## Claims Not Supported

No G5 v0.4 localization measurement has been executed; this binding authorizes nothing. It establishes no fresh evidence about generalization beyond the frozen G4 v0.4 roster, no replication claim (the four sealed groups remain sealed), no scaling, allometry, or cross-model claim, no resonance episode, and no product promotion, atlas admission, or operational readiness.

## Validation

- `uv run pytest tests/test_neural_g5_v04_execution.py -q` — 8 passed
- `uv run pytest -q` — 222 passed, 1 skipped, 8 subtests passed
- `uv run system-resonance-validate-neural-g5-v04-execution --repo-root .` — `valid_but_blocked_pending_producer_reconciliation_and_owner_one_shot_authorization`
