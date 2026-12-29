# Neural Geometry G5 Fixed-Map Localization Execution — Independent Consumer Binding v0.5

- **Protocol:** `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.5.json`
- **Validator:** `system_resonance.neural_g5_v05_execution` (`system-resonance-validate-neural-g5-v05-execution`)
- **Status:** `valid_but_blocked_pending_owner_one_shot_authorization` (`E1` consumer contract instrument; `execution_authorized = false`)
- **Date:** 2026-12-25

## What This Binding Is

This is the independent Systems Resonance consumer contract for a future G5 v0.5 fixed-map localization measurement.
It binds, digest-pinned and replay-validated on every call:

1.
The blocked v0.5 design preregistration (`83f8e24f…`), which is revalidated in memory — including its G4 v0.4 receipt replay, frozen 5×4 formal-v1 affine-ridge map and train-only normalizer digests, cross-split prompt firewall, structured-subgroup caveat (`0.604975`), and the hash-bound consumed v0.4 failure — before any consumer verdict is issued.
2. The Neural Geometry producer at the merged commit recorded in the protocol, including the guarded scientific entrypoint `src/neural_geometry/system_resonance_g5_execution.py` and its fake-runtime test file.
Producer file verification is optional at contract-validation time and mandatory before any execution.
3. The frozen Pythia-410M model identity (`EleutherAI/pythia-410m-deduped` @ `c4fc8d58…`, 8 files, `1,824,952,788` bytes, attestation manifest `050468e3…`) with mandatory fresh byte revalidation before any model load.
4. The consumed and failed v0.4 one-shot (`pythia410m-g5-localization-20261224-v0.4`) as a hash-bound predecessor that may not be retried under v0.4.

## Consumer Surfaces

- **Contract validation** (default): revalidates the v0.5 design preregistration in memory, verifies the frozen roster (9 cells × 26 groups = 234 observations, replication sealed), the model binding, the consumed v0.4 predecessor, the package contract, and the all-false authorization block; optionally verifies producer file digests and git ancestry against a supplied producer checkout.
- **Consumer preflight receipt** (`--build-preflight-receipt`): records the consumer commit, module/test digests, producer binding, and required-absent outside-Git paths; `execution_ready = false`, `scientific_execution_authorized = false`; self-hashed (`receipt_sha256`).
- **Package structural replay** (`--validate-package`): for a future completed package only — exact 8-file set, schema identities, 234-record roster with unique cell-by-group coverage, 16-check roster with retired v0.3 check identifiers rejected, no-raw-payload field scan, sealed-replication telemetry, manifest artifact-hash binding, and the requirement that the package reference this consumer binding without claiming execution under the blocked binding.
Metric-table replay is deferred to the reconciled producer replay validator.

## Claims Not Supported

No G5 v0.5 localization measurement has been executed; this binding authorizes nothing.
It establishes no fresh evidence about generalization beyond the frozen G4 v0.4 roster, no replication claim (the four sealed groups remain sealed), no scaling, allometry, or cross-model claim, no resonance episode, and no product promotion, atlas admission, or operational readiness.

## Validation

```sh
uv run pytest tests/test_neural_g5_v05_execution.py -q
uv run system-resonance-validate-neural-g5-v05-execution --repo-root .
```

## Result (2026-12-25)

The binding was consumed by the single owner-authorized G5 v0.5 one-shot on the M5 Pro. The run completed with exit status `2` and published valid aggregate-only package `g5-scientific-cd9be85b-b3e1-47f0-955f-ab5dc7cbeb9a` with zero eligible final-token candidate cells (`4` `control_equivalent_neighbor`, `5` `partial_or_heterogeneous_neighbor`; all 16 checks passing). Retry under v0.5 is forbidden. See [`neural-geometry-g5-v05-localization-result.md`](neural-geometry-g5-v05-localization-result.md).
