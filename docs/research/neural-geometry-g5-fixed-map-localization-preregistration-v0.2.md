# Neural Geometry G5 fixed-map localization preregistration v0.2

Date: 2026-08-02
Evidence stage: E1 design and capability audit
Execution state: blocked; no model load, record generation, refit, primary measurement, or replication is authorized

## Decision

Proceed with G5 as a fixed-map localization experiment, but do not execute it
yet. The scientific question is no longer whether one narrowly selected
layer-12-to-layer-24 result can be repeated everywhere. It is where the exact
G4 shortcut continues to work, where it degrades, how that pattern changes
with layer position versus shortcut horizon, and whether the observed advantage
depends on the chosen observer frame.

The existing G4 candidate remains unchanged. G5 does not refit its affine map,
reselect its penalty, recompute its normalizers, reopen its replication groups,
or regenerate its candidate cell. This makes neighboring-cell performance a
real transfer test of the observed computation rather than a new search for a
different shortcut in every cell.

## What the experiment will measure

The retained G4 result is the anchor at layer 12 to layer 24. G5 adds eight
final-token neighboring cells:

- Four cells hold the twelve-layer gap constant and move its position through
  the network: 4→16, 6→18, 8→20, and 10→22.
- Four cells hold target layer 24 constant and vary the horizon: 8→24, 10→24,
  14→24, and 16→24.
- One non-admitting observer ablation predicts the same layer-24 final-token
  target from a layer-12 penultimate-token source frame.

This is nine new measurement cells. Each cell uses the 30 prompt groups already
opened in G4, producing 270 new cell-by-group observations. The 15 training, 9
calibration, and 6 primary role labels are inherited. They are not reused to
fit or select anything in G5: the first 24 groups support descriptive mapping,
and the six inherited primary groups remain the finite-roster claim-bearing
role. The four G4 replication groups remain sealed.

This choice is deliberate. It gives us new observations across unmeasured
layer conditions without pretending that the result generalizes to new prompt
distributions. A later prompt-transfer or replication study will require a new
roster and separate authorization.

## Interpretation without needless exclusion

Every cell is classified independently. G5 does **not** require the entire grid
to pass, does not impose a family-wide null that would erase isolated pockets,
and does not require every prompt stratum to clear a separate promotion gate.
For each cell, the complete group table, continuous error vector, per-component
errors, controls, cost result, and prompt tags remain reportable.

A final-token cell is a bounded fixed-map neighbor candidate only if its direct
replay is valid, macro normalized error is at or below the frozen `0.5`
tolerance, at least five of six inherited primary groups are within tolerance,
the map beats every frozen control, and its own recurring-60 cost calculation
has positive gain. Cells that miss this complete gate are still classified as
predictive-only, partial or heterogeneous, control-equivalent, negative, or
execution-invalid as appropriate. One passing neighbor is useful evidence for
that cell. One failing neighbor does not erase another cell, erase the exact G4
candidate, or imply global computational irreducibility.

No population confidence interval or p-value is used at this stage. With only
six claim-bearing prompt groups, that would create an impression of broad
sampling inference the design cannot support. The result is instead stated
honestly as an exact finite-roster map. Threshold-straddling or missing values
still fail closed at the cell-classification boundary, while their continuous
measurements remain in the report.

## Controls and cost

The fixed G4 map is compared at every cell with:

- same-cell source persistence;
- the frozen G4 training-mean predictor;
- the deterministic target-permutation control with seed `73021`; and
- the frozen G4 flat-feature ablation.

Cost is recomputed per cell because a 4→16 replay and a 16→24 replay do not
execute the same number of transformer blocks. The terminal layer norm is
counted only when the target is layer 24. The primary comparison remains a
cell-specific recurring-60 FLOP profile. Wall time, peak memory, I/O, storage,
energy when measured, and financial cost when measured remain separate fields;
they cannot be blended into the FLOP result.

The layer grid is a localization experiment, not a system-size experiment. It
does not establish parameter-count scaling, transfer across models, an
empirical size law, or allometry.

## Producer capability finding

Neural Geometry remote `main` was inspected at
`e37499fc3d490efa1ce3774588645db0bd837679`. The current G4 runner already asks
the model for all hidden layers during the forward pass, and its prompt loader
and four-metric construction are reusable. It nevertheless persists only the
hard-coded layer-12 and layer-24 final-token records. Its replay path and cost
model are also fixed to layers 12→24.

Before execution, Neural Geometry therefore needs a reviewed G5 runner that:

1. accepts only the frozen nine-cell design and 30 opened groups while rejecting
   all four G4 replication groups;
2. replays arbitrary frozen source-target intervals with the correct terminal
   normalization and passes synthetic conformance tests;
3. supports final- and penultimate-token source frames against the unchanged
   final-token target without persisting raw hidden states;
4. computes cell-specific cost and separate operational telemetry; and
5. writes an atomic one-shot package with attempt, failure, provenance, exact
   manifest, and independently replayable result records.

This is an implementation gap, not a scientific negative result. No Neural
Geometry worktree file was changed during this audit.

## Frozen artifacts

- Protocol:
  `protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.2.json`
- Closed schema:
  `schemas/neural-reducibility-localization-preregistration.v0.2.schema.json`
- Validator:
  `src/system_resonance/neural_atlas_localization.py`
- Focused tests:
  `tests/test_neural_atlas_localization.py`

The protocol binds the exact G5 readiness record, G4 primary result, G4 split
lock, frozen coefficient and normalizer digests, model attestation, and current
Neural Geometry source artifacts.

## Stop boundary

The next safe slice is producer implementation and conformance review only. It
does not include model load or scientific measurement. After that runner is
merged, a new execution protocol must bind the clean merged producer and
consumer commits, a G5 runner-conformance package, an exact one-shot run ID,
and explicit authorization. G4 replication, atlas admission, resonance-episode
evaluation, and product promotion remain closed.
