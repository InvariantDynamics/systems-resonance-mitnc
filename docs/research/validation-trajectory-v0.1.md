# System Resonance Validation Trajectory v0.1

## Goal

Turn the current sequence of experiments into an explicit evidence ladder that
can grow deeper without converting one attractive synthetic result into a
general claim.

The authoritative machine-readable contract is
`protocols/system-resonance-validation-trajectory.v0.1.json`. The validator
checks stage order, dependencies, present artifacts for completed stages,
controls, split roles, falsifiers, retained findings, promotion-gate state, and
the current limits on scaling claims.

## Boundary

This trajectory governs the System Resonance research harness. It does not
change the certificate, rerun an experiment, establish a scientific result, or
promote code into a product repository.

Its claim classification is:
`research_governance_not_scientific_evidence`.

## Lessons adapted from Neural Geometry and Neural Tomography

The transferable lesson is a harness structure, not a transfer of scientific
evidence between domains.

| Neural Geometry / Tomography pattern | System Resonance adaptation |
| --- | --- |
| Formal measured object before model-facing inference | Freeze the eight-component certificate, observer frame, viability oracle, and uncertainty semantics before each run. |
| Known-geometry positives and destructive projections | Use known-boundary systems, full-state positives, censored-data tests, wrong-model controls, and boundary-strip challenges. |
| Prompt, split, gate, run, and report contracts | Require development, threshold-selection, held-out evaluation, system-family, and replication roles in each relevant rung. |
| Simple baselines before richer observers | Compare an operational observer with saturation flags, interval-aware boundary confidence, robust viability, and alert-rate-matched random rules. |
| Failure preservation and claim-blocking reports | Preserve nulls, negative controls, component failures, dominated configurations, and coverage costs even when a claim gate fails. |
| Model-family ladder after synthetic and contract gates | Test measurement semantics and closed-loop realization before a second system, higher dimension, or product bridge. |
| Active tomography only after observer validity | Delay friction-targeted or active-observation policies until the observer and uncertainty model survive operational holdouts. |

The adaptation deliberately does not import neural-geometry metrics, topology
claims, activation assumptions, or model-family evidence. Those objects belong
to a different research boundary.

## Two-lane evidence policy

Every rung has two outputs:

1. A **finding lane** retains event identities, effect sizes, tradeoffs, nulls,
   failure modes, and unexpected patterns. This lane remains open when a
   confirmatory gate fails.
2. A **claim lane** controls whether a narrow sentence may advance. A failed
   gate blocks that sentence; it does not delete the experiment.

This avoids both excessive exclusion and retrospective overclaiming. A
mechanically informative single event can remain descriptive. A failed control
can reveal an instrumentation problem. A null can narrow the theory. None of
those outcomes becomes confirmatory merely because it is interesting.

## Gate sequence

| Gate | State | Role | Core question |
| --- | --- | --- | --- |
| G0 | Complete | Instrumentation | Can the exact eight-component contract fail closed and abstain? |
| G1 | Complete | Calibration | Can Duffing produce complete replayable certificates and defeat a gain-only control? |
| G2 | Confirmatory pass, E2 ceiling | Observer calibration | Does one held-out displacement-only frame reproduce declared Duffing decisions? |
| G3 | Inconclusive no hazard | Falsification | Do preregistered Duffing degradations expose an unsafe unprotected pass? They did not. |
| G4 | Confirmatory pass, E2 ceiling | Known-boundary falsification | Can the oracle-scored guard block clipping hazards, with coverage cost reported? |
| G5 | Complete exploratory map | Calibration | What safety-coverage frontier appears across clipping and threshold settings? |
| G6 | Negative result; unique claim nullified | Measurement falsification | Correct censored-sensor semantics removed every legacy hazard without unique help from the current observability guard. |
| G7 | Next planned; not executed | Boundary challenge | Can a useful safe region survive a fine boundary strip and pure unit changes? |
| G8 | Planned | Operationalization | Can a non-oracle estimator beat simpler access-matched baselines on untouched states? |
| G9 | Planned | Closed-loop validation | Do static decisions predict realized trajectories under delay, disturbance, and model error? |
| G10 | Planned | Physical similarity | Do dimensionless curves collapse across corridor and acceleration scales? |
| G11 | Planned | Computational scaling | How do runtime, memory, artifacts, and boundary error grow, and can adaptive sampling help? |
| G12 | Planned | Allometry test | Does a declared response follow a stable predictive power law rather than dimensional similarity or finite-size curvature? |
| G13 | Planned | System transfer and replication | Which behaviors survive a second system family and independent execution? |

## G6 result and the conditional next gate

The current clipping model converts a saturated reading into the exact clipped
endpoint. In ordinary measurement semantics, saturation means the true
magnitude is at least the limit; the observation is censored. Treating that
interval as a point can create a falsely safe stopping-distance estimate.

G6 compared:

- the legacy exact clipped point;
- a one-sided censored interval propagated into boundary confidence;
- the same interval-aware certificate with structural observability removed;
- a range-metadata-withheld destructive control; and
- the full component combination.

On the frozen held-out surface, legacy point semantics admitted 18 of 24 unsafe
states. Interval-aware boundary confidence removed all 18 without the
structural-observability component. Adding the component produced zero unique
rescues. The same simple controls reproduced the binary R1.3 result on the
historical replay.

The unique-safety attribution is therefore nullified at E2. The retained
finding is narrower and more useful: known saturation must be represented as
measurement uncertainty. The adverse tradeoff also remains visible:
interval-aware decisions rejected 16 of 24 viable held-out states.

G7 is the next planned rung because boundary refinement and unit invariance are
cheap ways to test whether any useful safe region remains. It has not been
authorized or executed. The program should not climb into operational
observer, scaling, allometry, or transfer claims unless the coverage problem
first survives these simpler tests.

## Scaling sequence

Scaling is split into three different questions:

1. **Computational scaling:** how the harness cost grows with states,
   configurations, dimensions, and artifact detail.
2. **Physical similarity:** whether physically equivalent systems collapse
   after nondimensionalization.
3. **Allometry:** whether a measured response follows a stable empirical power
   law across meaningfully different system sizes.

G10 precedes G12 because a predictable dimensional law must not be mislabeled
as empirical allometry. G11 precedes higher-dimensional work because a regular
grid grows exponentially with state dimension.

## Validation

Run:

```bash
uv run --locked system-resonance-validate-ladder \
  --ladder protocols/system-resonance-validation-trajectory.v0.1.json
uv run --locked python -m unittest tests.test_experiment_ladder -v
```

The validator does not execute the planned experiments. It verifies that the
research sequence cannot silently claim scale, allometry, transfer, or
replication before the corresponding gate is run.

## Risks and rollback

The main risk is bureaucratic overfitting: making the ladder so rigid that
unexpected findings disappear. The required finding lane is the guard against
that failure. New exploratory work can be added with explicit status and
limits; only retrospective promotion into a stronger claim is prohibited.

The contract is additive and reversible. It can be superseded by a new
protocol version without changing the immutable status of completed runs.
