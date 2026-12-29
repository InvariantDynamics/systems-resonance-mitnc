# Neural Geometry G5 Fixed-Map Localization Execution - Independent Consumer Binding v0.6

- **Protocol:** `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution.v0.6.json`
- **Validator:** `system_resonance.neural_g5_v06_execution` (`system-resonance-validate-neural-g5-v06-execution`)
- **Status:** `valid_but_blocked_pending_owner_one_shot_authorization` (`E1` consumer contract instrument; `execution_authorized = false`)
- **Date:** 2026-12-25

## What This Binding Is

This is the independent Systems Resonance consumer contract for a future G5 v0.6 fixed-map localization measurement.
It binds, digest-pinned and replay-validated on every call:

1.
The blocked v0.6 design preregistration (`b9bbd4cb...`), revalidated in memory, including its G4 v0.4 receipt replay, frozen 5x4 formal-v1 affine-ridge map and train-only normalizer digests, cross-split prompt firewall, structured-subgroup caveat (`0.604975`), and the hash-bound consumed v0.5 result.
2.
The Neural Geometry producer at the merged commit recorded in the protocol, including the guarded scientific entrypoint `src/neural_geometry/system_resonance_g5_execution.py` and its fake-runtime test file.
Producer file verification is optional at contract-validation time and mandatory before any execution.
3.
The frozen Pythia-410M model identity (`EleutherAI/pythia-410m-deduped` @ `c4fc8d58...`, 8 files, `1,824,952,788` bytes, attestation manifest `050468e3...`) with mandatory fresh byte revalidation before any model load.
4.
The consumed v0.5 one-shot (`pythia410m-g5-localization-20261225-v0.5`) as a hash-bound predecessor that may not be retried under v0.5.

## Consumer Surfaces

- **Contract validation** (default): revalidates the v0.6 design preregistration in memory, verifies the frozen roster (9 cells x 26 groups = 234 observations, replication sealed), the model binding, the consumed v0.5 predecessor, the package contract, and the all-false authorization block; optionally verifies producer file digests and git ancestry against a supplied producer checkout.
- **Consumer preflight receipt** (`--build-preflight-receipt`): records the consumer commit, module/test digests, producer binding, and required-absent outside-Git paths; `execution_ready = false`, `scientific_execution_authorized = false`; self-hashed (`receipt_sha256`).
- **Package structural replay** (`--validate-package`): for a future completed package only.
It now matches the v0.6 producer provenance (`consumer_binding_sha256`) and the shared claims list, so both the producer and consumer validators can validate a completed v0.6 package.

## Claims Not Supported

No G5 v0.6 localization measurement has been executed; this binding authorizes nothing.
It establishes no fresh evidence about generalization beyond the frozen G4 v0.4 roster, no replication claim (the four sealed groups remain sealed), no scaling, allometry, or cross-model claim, no resonance episode, and no product promotion, atlas admission, or operational readiness.

## Validation

```sh
uv run pytest tests/test_neural_g5_v06_execution.py -q
uv run system-resonance-validate-neural-g5-v06-execution --repo-root .
```

## Result (2026-12-25)

The binding was consumed by the single owner-authorized G5 v0.6 one-shot on the M5 Pro. The run completed with exit status `0` and published valid aggregate-only package `g5-scientific-794b42f1-74ec-4ad8-8a91-abc6fe765f03` with 7 of 9 cells classified `candidate_fixed_map_neighbor`, 1 `predictive_only_neighbor`, and 1 `partial_or_heterogeneous_neighbor` (16/16 checks passing). Retry under v0.6 is forbidden. See [`neural-geometry-g5-v06-localization-result.md`](neural-geometry-g5-v06-localization-result.md).
