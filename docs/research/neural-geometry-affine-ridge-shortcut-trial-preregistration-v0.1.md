# G4 affine-ridge shortcut trial preregistration v0.1

Date: 2026-08-01
Protocol: `protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.1.json`
Protocol state: `preregistered_execution_blocked`
Current evidence: E1 instrument
Maximum evidence under a later, fully bound execution version: E2 internal controlled result

## Decision

Proceed with the smallest falsifiable shortcut family, but do not execute it
under this protocol version. G4 asks whether a fixed affine ridge map can
predict the ordered four-component layer-24 coarse metric vector from the
corresponding layer-12 vector more cheaply than direct execution of transformer
blocks 13 through 24. This is a test for one bounded, observer-relative pocket
of computational reducibility. It is not a test of sustained whole-system
resonance and does not assume that a complex system should remain in a peak
configuration.

The contract is deliberately simple. It freezes one 4-to-4 multi-output affine
ridge family, five penalty values, training-only normalization, calibration-only
selection, one direct-computation baseline, three simple or destructive
comparators, and one interpretive ablation. MFKANs, neural surrogates, and wider
search are not authorized. If this family fails, the result means that this
shortcut was not observed under this exact query and roster; it does not prove
global irreducibility or eliminate other shortcut families.

## Existing apparatus reused

The trial reuses the public prompt-set surface already present in Neural
Geometry. It does not invent a synthetic System Resonance environment. The
validator discovers 36 versioned prompt-set contracts, permanently excludes
the two groups consumed by the G3R schema/replay dry run, and freezes the
remaining 34 groups by exact file hash and canonical roster digest.

The split algorithm was inherited unchanged from G2:
`sha256(split_salt + ':' + group_id) modulo 100`, using the frozen salt
`systems-resonance-pythia410m-g2-v0.1`. The resulting immutable allocation is:

| Role | Count | Permitted use in a future execution version |
| --- | ---: | --- |
| Shortcut training | 15 | Fit normalizers, coefficients, and training-only baselines |
| Shortcut calibration | 9 | Select one penalty from the frozen five-value grid |
| Primary evaluation | 6 | One exact-roster claim-bearing comparison after explicit authorization |
| Replication | 4 | Remain unopened until the primary result and interpretation are frozen |

The roster digest is
`24aa358a64c3ecc93b122f8fc835e49dd290ace5bde6931d3a8d831b1eff5c86`.
The split-assignment digest is
`c51a704d4938b93cb4a51b9c24ead37aab84dc4007f41ddfb4d9c47bc15062d7`.

The six primary groups are:

- `chromatic_notes_symbolic_shuffled_labels_v0`
- `compass_octants_shuffled_labels_v0`
- `letters_shuffled_labels_v0`
- `mod10_addition_shuffled_labels_v0`
- `mod10_addition_v0`
- `months_offset_addition_multitemplate_answered_v0`

The four replication groups are:

- `letters_multitemplate_v0`
- `months_offset_addition_multitemplate_v0`
- `months_offset_addition_shuffled_labels_v0`
- `weekdays_identity_control_v0`

This is a small, heterogeneous exact roster, and the hash allocation places
several shuffled-label controls in the primary slice. That makes it useful as
a difficult bounded falsification probe, not a representative sample. Every
group and component error must be reported, but p-values and population-level
inference are prohibited.

## Frozen shortcut and error rule

For each group, the input is the ordered canonical-v0 layer-12 vector
`[PS, SO, LGD, PSE]`; the target is the same ordered vector at layer 24. The
trial predicts coarse observables only. It does not reconstruct hidden states
and does not establish formal-v1 or domain validity for the canonical-v0 metric
adapter.

Training medians and `max(IQR, 1e-6)` scales normalize both inputs and targets.
No calibration, primary, or replication statistic may alter them. For each
penalty in `[1e-6, 1e-4, 1e-2, 1, 100]`, the shortcut solves

`B = (X^T X + lambda * diag(0,1,1,1,1))^-1 X^T Y`

and predicts with `[1,x]B`. Calibration macro normalized RMSE chooses the
penalty; exact ties choose the smaller value. The primary group error is RMSE
across the four training-normalized components. The frozen tolerance is 0.5,
and at least five of the six primary groups must be within tolerance.

## Claim gate and retained findings

A bounded `candidate_reducibility` outcome requires all of the following:

1. Direct replay reproduces the independently generated target within the
   frozen `1e-4` maximum absolute error.
2. Primary error and coverage meet the frozen tolerance rule.
3. Full-cost shortcut gain is positive when amortized over the exact six
   primary queries.
4. The candidate has lower primary macro error than the training-mean
   predictor.
5. The candidate has lower primary macro error than the capacity-matched,
   deterministically target-permuted ridge null.

The persistence and flat-feature comparisons control interpretation rather
than erase findings:

- Equivalence to layer-12 persistence blocks the claim that the learned affine
  map adds value. If the full reducibility gate otherwise passes, the generic
  persistence shortcut and its cost remain reportable.
- Equivalence to count/norm/fixed-metadata features blocks a
  geometry-specific explanation. It does not erase a valid generic shortcut
  or cost result.

The required outcome taxonomy preserves `candidate_reducibility`,
`predictive_shortcut_only`, `amortizable_shortcut_candidate`,
`no_observed_shortcut`, `accuracy_limited`, `coverage_limited`,
`cost_limited_at_primary_horizon`, `control_equivalent`,
`persistence_equivalent`, `baseline_invalid`, and `execution_invalid`.
Continuous group, component, control, cost, break-even, and non-promotional
sensitivity results remain reportable even when a confirmatory gate fails.

## Honest cost accounting

The shortcut cannot treat target labels as free. Its fixed cost includes
directly generating layer-24 targets for all 15 training and 9 calibration
groups, constructing their layer-12 features, fitting all five ridge models,
and running calibration selection. Its primary variable cost includes
layer-12 feature construction, selected-ridge inference, and verification for
all six primary groups.

The baseline cost includes direct execution of blocks 13 through 24 plus target
metric computation and replay verification for the same six primary groups.
All claim-bearing costs use the same declared FLOP-estimate unit. The primary
gain is `ln(C_baseline / C_shortcut)`. Break-even query count is mandatory;
1x, 10x, and 100x amortization sensitivity is exploratory and cannot rescue a
failed six-query primary gate. Wall time remains a same-device diagnostic, not
a scientific metric.

This accounting exposes a pre-execution constraint: 24 training-plus-
calibration targets require direct generation before only six primary baseline
queries are evaluated. Target generation alone is therefore at least four
times the six-query baseline cost, before feature construction, ridge fitting,
or inference. Positive fully burdened gain at six queries is mathematically
unreachable under v0.1.

The protocol does not conceal that fact or discard the rest of the experiment.
It separately retains:

- a `predictive_shortcut_only` finding when error, coverage, and simple-control
  gates pass;
- an `amortizable_shortcut_candidate` when variable inference cost is below
  direct computation and the fully burdened break-even count is finite; and
- `cost_limited_at_primary_horizon` when predictive value exists but six-query
  economics fail.

Execution remains blocked until a new version preregisters one of two honest
cost treatments before outcomes are seen: a scientifically justified recurring
query horizon above break-even, or an explicit byproduct-data allocation profile
reported alongside the fully burdened cold-start profile. This is a protocol
design correction, not permission to remove training costs after the fact.

## ML and SRE failure boundaries

The future runner must operate CPU-only and offline, write outside Git, publish
atomically without overwrite, and keep prompts, logits, and hidden states out
of telemetry. The frozen operational ceilings are 8 GiB peak RSS, 5 GiB of
package storage, and 30 minutes for any phase. Exceeding a resource ceiling is
an operational stop with a retained failure receipt, not evidence that the
scientific hypothesis is false.

Six blockers intentionally prevent execution:

1. No clean merged Neural Geometry producer commit is frozen.
2. No clean merged Systems Resonance consumer commit is frozen.
3. The complete resolved model configuration, tokenizer, and weight set lacks
   byte-level manifest attestation.
4. A G4 producer/shortcut runner has not been implemented and conformance
   validated.
5. The fully burdened six-query gate is structurally unreachable because 24
   direct target-generation calls precede six primary baseline queries.
6. There is no explicit one-shot primary authorization.

Filling any of these bindings requires a new protocol version and another
closed validation pass. The current validator reads repository contracts and
prompt-set files to hash and count the roster. It does not use prompt text for
analysis, load the model, read weights or activations, generate prospective
records, train the shortcut, or open primary or replication outputs.

## Validation

```bash
uv run --locked python -m unittest tests.test_neural_shortcut_trial -v
uv run --locked system-resonance-validate-neural-shortcut-trial \
  --protocol protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.1.json \
  --producer-repo-root ../neural-geometry
```

A successful validation means only that the E1 preregistration is internally
consistent, source-bound, split-locked, and execution-blocked. It is not a G4
scientific result.
