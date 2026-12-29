# G4 shortcut cost-profile correction v0.2

Date: 2026-08-01
Protocol: `protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.2.json`
Base protocol: `protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.1.json`
Protocol state: `preregistered_execution_blocked`
Evidence: E1 cost-policy instrument only

## Decision

Proceed with two resource profiles, reported as a vector and never blended into
one favorable scalar:

1. A fully burdened cold-start profile amortized over 60 distinct queries.
2. A conditional six-query incremental profile available only when all 24
   training and calibration records are independently generated upstream as
   genuine Neural Geometry byproducts.

Version 0.1 remains an immutable predecessor. Version 0.2 changes only the
cost horizon, allocation, profile-specific claim language, and the associated
execution blocker. The system boundary, 34-group roster, split assignment,
four-component query, affine-ridge family, error and coverage rules, controls,
and unopened primary and replication state do not change.

No shortcut outcome was available when this correction was selected. No model,
weight, activation, prompt outcome, or held-out result was read.

## Why v0.1 could not answer the intended question

The G3R cost ledger records a direct layer-12-to-layer-24 baseline lower bound
of 19,046,006,784 FLOPs per query. The G4 training and calibration surface has
24 groups, while the primary surface has six. Even if every other shortcut
cost were zero, generating those 24 targets would cost at least
457,104,162,816 FLOPs, versus 114,276,040,704 FLOPs for six direct queries.
The lower-bound ratio is exactly 4.0.

That lower bound omits blocks 1 through 12, metric extraction, ridge fitting,
inference, I/O, and verification. Positive fully burdened gain at six queries
was therefore structurally impossible. Executing that gate would have created
a guaranteed cost failure and confused a workload mismatch with evidence
against predictive structure.

The small tracked planning reference preserves the calculation and binds the
original outside-Git ledger by hash:

- G3R cost ledger SHA-256:
  `41f8dffa45f24bf9abe54ff778139a5833e9ebdaaba4baa26f4c467518f91c98`
- Baseline lower bound per query: `19,046,006,784` FLOPs
- Minimum 24-target acquisition cost: `457,104,162,816` FLOPs
- Six-query baseline: `114,276,040,704` FLOPs
- Lower-bound ratio: `4.0`

These are E1 planning values from two G3R dry-run groups, not measured shortcut
gain and not an estimate of the full 34-group cost distribution.

## Profile A: fully burdened cold start at 60 queries

The existing G2 sensitivity multipliers were `[1, 10, 100]`, corresponding to
6, 60, and 600 queries. Sixty is frozen because it is the smallest already
declared sensitivity horizon strictly above the analytic lower bound of 24
target generations. It was not chosen using shortcut accuracy or cost results.

The profile charges the shortcut for:

- source-data generation through layers 1 to 24 for all training and
  calibration groups;
- metric extraction, record validation, and layer-12 feature construction;
- all five ridge fits and calibration selection;
- layer-12 feature construction, selected-ridge inference, and verification
  for 60 distinct queries.

The cost workload is ten distinct batches matched to the six primary group
shapes. It forbids identical-response cache reuse. The 60-query horizon is a
cost projection only: accuracy and coverage evidence remains the exact six
primary groups. It cannot support a claim about performance on 60 systems,
computational scaling, transfer, or allometry.

A cold-start candidate requires the unchanged predictive gate plus strictly
positive `G_R_cold_60`. Failure retains prediction, component costs, uncertainty,
and break-even. It blocks only the claim of cold-start reducibility at this
specific recurring workload.

## Profile B: independent upstream byproduct at six queries

The user's integration premise is legitimate only when the data truly exists
because another experiment produced it for its own purpose. Zero marginal
source acquisition cost is allowed only when every one of the 24 training and
calibration groups passes all of these checks before shortcut training:

- an upstream Neural Geometry protocol has an independently stated objective;
- that protocol is frozen before G4 execution authorization;
- the model, layers, prompts, and generation settings were selected upstream,
  not requested or tuned by G4;
- an immutable manifest binds protocol, source commit, model snapshot, group
  IDs, and artifact hashes;
- the upstream run completed before G4 role admission;
- no G4 threshold, error, cost, control, or held-out statistic influenced
  generation; and
- no missing or invalid record was regenerated specifically for G4.

Eligibility is all-or-nothing. Partial eligibility, outcome-driven allocation,
or G4-requested regeneration makes the profile unavailable; it does not turn
an ineligible cost into zero. The source cost remains reported at 100 percent
in the cold-start profile even when the incremental profile is eligible.

The byproduct profile still charges lineage validation, integrity checks,
record ingestion, ridge fitting, calibration selection, primary feature
construction, inference, and verification. A positive result must be described
as `candidate_reducibility_byproduct_incremental_6`; it cannot be shortened to
an unconditional reducibility claim.

## Finding policy

The profiles answer different resource questions. One cannot rescue, erase, or
average the other. The protocol separately preserves:

- `candidate_reducibility_cold_start_recurring_60`;
- `candidate_reducibility_byproduct_incremental_6`;
- `predictive_shortcut_only`;
- `finite_break_even_above_60`;
- cold-start and byproduct cost-limited outcomes;
- byproduct ineligibility;
- accuracy, coverage, control, persistence, baseline, and execution failures.

The unchanged persistence and flat-feature controls continue to limit learned-
map and geometry-specific attribution without erasing a generic shortcut
finding. Failure of this affine family remains evidence about this bounded
trial, not global computational irreducibility.

## Execution and SRE boundary

Version 0.2 still authorizes no execution. A later execution-binding version
must provide clean merged producer and consumer commits, complete model byte
attestation, a conformance-validated G4 runner, byproduct lineage adjudication
if that profile is used, and explicit one-shot primary authorization.

The validator reads contracts, prompt-set metadata, the tracked planning
reference, and optionally the G3R cost ledger. It does not load the model, read
weights or activations, generate G4 data, train the shortcut, or open primary
or replication.

## Validation

```bash
uv run --locked python -m unittest tests.test_neural_shortcut_cost_policy -v
uv run --locked system-resonance-validate-neural-shortcut-cost-policy \
  --protocol protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.2.json \
  --producer-repo-root ../neural-geometry \
  --g3r-cost-ledger $NG_LAB_ROOT/system-resonance/g3r/2026-08-01-pythia410m-g3r-v0.1-hardened/cost/cost_ledger.json
```

A valid result establishes only that the correction is source-bound,
pre-outcome, internally consistent, profile-explicit, and execution-blocked.
