# Neural Geometry Producer and Query Contract v0.1

## Outcome

G2 is complete at E1. The harness now has a frozen, executable contract for
asking one computational-reducibility question of an existing Neural Geometry
producer. It does not show that a shortcut exists, that Pythia 410M contains a
reducibility pocket, or that a resonance episode exists.

The contract binds the committed Neural Geometry producer at revision
`10d91772a8affaf9febcb45becb2991473e48e17`. It also binds the upstream
reducibility query and cost schemas through the existing
Structural Observability source contract. Source verification reads the
declared files from the pinned Git revisions, so unrelated changes in either
sibling worktree do not enter the experiment.

## Frozen question

Given a cluster-level, final-token residual-stream frame at Pythia layer 12,
can a frozen shortcut predict the ordered layer-24 vector for these four
metric families?

1. projection shadow;
2. structural observability;
3. local geometry distortion; and
4. observer metric error.

This is a coarse macro-observable prediction across a twelve-layer horizon.
It does not require exact layer-24 hidden-state reconstruction. The primary
error measure is training-IQR-normalized RMSE, the frozen tolerance is `0.5`,
and at least `0.8` of untouched groups must meet the tolerance before a future
shortcut can qualify.

The choice is intentionally neither a trivial identity query nor an
unnecessarily exact reconstruction problem. It tests whether geometry at one
declared observer boundary contains useful information about a later
macro-observable while leaving fine-scale irreducible behavior outside the
claim.

## Fair comparison and cost boundary

The direct baseline replays transformer blocks 13 through 24 and computes the
same layer-24 metric vector for the same groups. Replay must first reproduce
newly generated targets within `0.0001`; otherwise shortcut gain is
uninterpretable.

The primary cost unit is one declared FLOP estimate for both paths. Baseline
cost includes execution and verification. Shortcut cost includes frame
construction, training, inference, and verification. Training is amortized
over exactly the future primary-evaluation query count, with additional
`1`, `10`, and `100` multiplier sensitivity reports and a required break-even
query count. Median wall time is a secondary same-device diagnostic and cannot
be combined with FLOPs into a claim-bearing scalar.

This prevents a cheap predictor from appearing useful only because its
training, feature construction, verification, or data-access costs were
omitted.

## Split and leakage boundary

Fresh group IDs are assigned before generation by a frozen salted SHA-256 rule:

| Role | Hash buckets | Allowed use |
| --- | ---: | --- |
| Shortcut training | 0-59 | Fit shortcut and target normalization |
| Shortcut calibration | 60-74 | Select within the frozen shortcut family |
| Primary evaluation | 75-89 | One future claim-bearing comparison |
| Replication | 90-99 | Untouched same-system replication |

Layer-24 states, targets, labels, logits, evaluation statistics, and
replication statistics are unavailable to the layer-12 observer. Other model
sizes remain transfer holdouts.

The control set includes direct replay, a training-mean predictor, layer-12
metric persistence, deterministic target permutation with seed `73021`, and a
flat-feature/no-geometry ablation. These distinguish a useful geometric
shortcut from constancy, persistence, marginal structure, or generic metadata.

## Historical payload disposition

The existing payload at
`$NG_LAB_ROOT/runs/pythia410m-counterfactual-payload`
is preserved in place under its upstream disposition:
`quarantined_exploratory_only`. The G2 validator checks only that five declared
paths exist. It does not open, read, or rehash payload bytes.

That payload may support source-availability checks, shape planning, and a
non-claim-bearing adapter smoke. It may not train a shortcut, calibrate a
threshold, gate a scientific result, enter a prospective split, support family
aggregation, or justify reducibility or resonance language. Its manifest-ID
collision and missing confirmatory provenance remain live limitations.

## Finding policy

Future hard gates control claim strength, not whether a result is worth
keeping. Claim-bearing runs must retain full error and cost curves, metric-family
errors, control behavior, coverage, and break-even estimates. A future primary
failure can therefore still distinguish:

- no usable shortcut;
- useful prediction that is too expensive at the tested query volume;
- useful prediction outside the primary tolerance;
- insufficient coverage;
- equivalence to a simple or destructive control; and
- a possible effect visible only under an exploratory tolerance.

Exploratory tolerances (`0.25`, `0.5`, `0.75`, and `1.0`) describe sensitivity;
only the frozen `0.5` threshold can support the future primary gate. A failed
search is local to this query, frame, region, horizon, tolerance, and shortcut
family. It is not evidence that Pythia or neural systems are globally
computationally irreducible.

## Validation and next gate

The E1 validator fails closed on source-hash drift, changed query or target
semantics, target-layer leakage, incomplete cost accounting, split drift,
control drift, or a weakened quarantine policy.

G3 subsequently completed its retrospective adapter audit and found the
historical payload only partially compatible. The result is preserved in
[the G3 adapter-feasibility report](neural-geometry-retrospective-adapter-feasibility-v0.1.md).
The next gate is G3R, a fresh producer repair and dry run. It must stop before
shortcut training, primary or replication generation, and scientific gating.
Any claim-bearing shortcut test still requires prospectively assigned output
at G4.

Rollback is deletion of the G2 contract, schema, validator, tests, and this
report plus restoration of the v0.2 ladder recommendation to G2. Neither
sibling repository nor the historical lab payload is modified by this slice.
