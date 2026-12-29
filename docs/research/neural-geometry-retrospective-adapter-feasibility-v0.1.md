# Neural Geometry Retrospective Adapter Feasibility v0.1

## Outcome

G3 completed as a valid E1 compatibility audit with a blocking result:
`partially_compatible_requires_producer_repair`. The historical Pythia 410M
payload contains useful layer, tensor-shape, prompt-set, and metric-family
structure, but it cannot execute the frozen G2 query, direct-replay baseline,
leakage controls, or cost comparison without guessing missing semantics.

This is a negative compatibility finding, not a failed software execution and
not evidence for or against computational reducibility. The next stage is a
fresh producer repair and dry run, not a shortcut trial.

## Audit boundary

The audit is explicitly retrospective and was not a preregistered scientific
claim test. Its ceiling is E1. It inspected only:

- the SafeTensors JSON header, not activation tensor data;
- JSON and JSONL keys, types, counts, identifiers, and declared shapes;
- pinned producer identity and frame metadata; and
- the presence or absence of fields required by the frozen G2 contract.

It did not rehash payload files, analyze metric or behavior values, emit raw
values, fit or select a shortcut, change a threshold, run a certificate, or
modify the payload. The SafeTensors read stopped after `9,200` header bytes.

## What is reusable

The three artifact families agree on eighteen prompt-set identifiers. The
payload contains:

- 72 F32 final-token tensors;
- source and distance-unit roles at layers 12 and 24;
- hidden width 1,024;
- 424 unique behavior prompt IDs across 424 rows;
- layer-12 and layer-24 metric structures; and
- the frozen ordered declarations for projection shadow, structural
  observability, local geometry distortion, and observer metric error.

The historical prompt-set inventory also retains shuffled-label, identity, and
line-order controls. These are useful producer and adapter design assets. They
do not substitute for the frozen G2 target-permutation and leakage controls.

## Why the frozen experiment cannot run

Thirteen required checks failed:

1. There is no prospective `group_id` shared by observer and target records.
2. Tensor rows have no explicit group- or prompt-ID mapping.
3. Attention masks are absent.
4. Position IDs are absent.
5. The model revision is named, but a complete replay configuration is absent.
6. The metric-family names are declarations rather than an explicit per-group
   layer-24 four-metric target vector.
7. Targets lack an independent-generation marker.
8. Only final-token tensors exist; blocks 13-24 cannot be replayed honestly
   without full-sequence layer-12 state.
9. Direct-replay fidelity instrumentation is absent.
10. Component-level FLOP and amortization accounting is absent.
11. The historical split is not the frozen pre-generation G2 group split.
12. Confirmatory provenance is incomplete and the run-manifest collision
    remains unresolved.
13. No record-level observer-input contract proves target-layer and
    future-statistic exclusion.

Prompt text was not persisted. That is not itself a defect, but the payload
also lacks the tokenized replay inputs needed to reconstruct the declared
direct baseline. Treating final-token vectors as if they were sufficient for
transformer-block replay would make the baseline artificially impossible and
the shortcut comparison meaningless.

## Interpretation

The payload is not worthless. It is structurally rich enough to show that the
existing Neural Geometry producer can supply both early- and late-layer
representations across real benchmark families. It is not organized around
the group-level observer/target and cost contract that this reducibility test
requires.

The honest conclusion is therefore narrower than either extreme:

- not “the payload proves a reducibility pocket”;
- not “the payload contains nothing useful”; and
- not “the absence of a compatible shortcut test implies global
  irreducibility.”

It supplies a concrete repair specification. This preserves useful structure
and negative findings without relaxing the few controls that determine whether
the future cost comparison is interpretable.

## Required prospective producer repair

The next dry-run producer must emit four linked record families before any
training or primary-data generation:

1. An observer record with layer-12 cluster states, attention masks, position
   IDs, a stable group ID, and fixed model configuration.
2. A target record with the same group ID, the explicit ordered layer-24
   four-metric vector, and an independent-generation marker.
3. A baseline-private replay record with full-sequence layer-12 residual state,
   masks, positions, pinned blocks 13-24, and replay-fidelity output. These
   private fields must not become shortcut inputs.
4. A component-level FLOP ledger covering frame construction, training,
   inference, baseline execution, and both verification paths, plus query-count
   amortization.

The dry run must also record origin commit, runtimes, lockfile hash, hardware,
worktree state, a collision-free run-manifest ID, and the frozen group split
assigned before model execution.

## Decision and next gate

G3 does not pass its compatibility gate and returns exit status `2` after a
valid execution. The validation ladder therefore inserts G3R, “Prospective
producer repair and dry run,” before G4. G3R remains E1 and cannot train a
shortcut or generate primary or replication data. G4 remains the first
claim-bearing shortcut test only if the repaired producer and direct replay
pass their dry-run conformance gates.

Scaling, physical similarity, and allometry remain untested. This audit
measures only the structural work required to inspect one payload; it does not
measure shortcut-search cost or behavior across model sizes.
