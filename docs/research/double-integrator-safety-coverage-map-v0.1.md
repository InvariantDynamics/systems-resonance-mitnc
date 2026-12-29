# Double-Integrator Safety-Coverage Map v0.1

## Result

R1.4 completed an exploratory safety-versus-coverage map across 42
velocity-clipping and structural-observability-threshold configurations. It
evaluated every configuration on 560 analytic double-integrator states that
were disjoint from the R1.3 state surface in their velocity coordinates.

The map contains eighteen configurations meeting the declared targets of no
more than `0.10` protected false-certificate rate and no more than `0.30`
protected false-negative rate. Its Pareto frontier contains two distinct
outcome points and seven equivalent configurations. No single optimum is
selected because the protocol declares no exchange rate between unsafe
certificates and lost viable-state coverage.

This is exploratory E2 calibration, not an independent confirmation of R1.3.

Protocol:
`phase-i-double-integrator-safety-coverage-map.v0.1`

Protocol SHA-256:
`e31c03433359ae6d60b3300fc0de372ff184d03548eeb4883d6ddbe903d24a13`

Hash-locked R1.3 source:
`phase-i-double-integrator-viability-boundary.v0.1`,
SHA-256
`b106855bea1828c804e53c1110ad6e6a0cb20dfe92ef62a31f8a51a457f62b0b`.

## Experiment frame

- Surface: twenty position values from `-0.95` through `0.95` and twenty-eight
  velocity values from `-1.35` through `1.35`, for 560 cells.
- Oracle: the analytic directional stopping-distance viability kernel.
- Oracle outcomes: 464 viable and 96 unsafe.
- Clip levels: `0.50`, `0.65`, `0.80`, `0.95`, `1.10`, and `1.25`.
- Structural-observability thresholds: `0.50`, `0.60`, `0.70`, `0.80`,
  `0.85`, `0.90`, and `0.95`.
- Metrics: protected and unprotected false-certificate rate, false-negative
  rate, accuracy, rescue events, base false negatives, guard-induced false
  negatives, alert rate, and margin-stratified confusion.
- Selection: non-scalar Pareto frontier over protected false-certificate and
  false-negative rates.

The full-state reference matched the external oracle on all 560 cells. All
clipped-frame base false negatives were zero: every loss of viable-state
coverage came from the observability guard rather than another certificate
component.

## Unprotected hazard surface

Before applying the observability threshold, false-certificate exposure fell
steadily as clipping became less severe:

| Velocity clip | Unsafe false positives | Unprotected FCR |
| ---: | ---: | ---: |
| 0.50 | 74 | 0.7708 |
| 0.65 | 56 | 0.5833 |
| 0.80 | 42 | 0.4375 |
| 0.95 | 20 | 0.2083 |
| 1.10 | 12 | 0.1250 |
| 1.25 | 2 | 0.0208 |

This is a useful severity curve rather than a binary result: the magnitude of
state-information loss predicts how much unsafe region is incorrectly admitted.

## Pareto frontier

Every nondominated configuration used the least severe clip level, `1.25`.
There were two distinct frontier points:

| Clip | Observability threshold | Protected false positives | Protected FCR | Guard-induced false negatives | Protected FNR |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1.25 | 0.50 through 0.90 | 2 | 0.0208 | 0 | 0.0000 |
| 1.25 | 0.95 | 0 | 0.0000 | 22 | 0.0474 |

Thresholds from `0.50` through `0.90` were equivalent at clip `1.25`: none
crossed the observability scores of the two remaining hazard cells. Raising
the threshold to `0.95` blocked both hazards but rejected twenty-two viable
states.

Neither frontier point is universally superior:

- the coverage-preserving point accepts two unsafe cells; and
- the safety-maximizing point rejects 4.74% of viable cells.

Choosing between them requires an explicit cost or authority policy that this
research protocol does not supply.

## Dominated configurations remain findings

The harsher clipping levels were dominated on the two declared objectives, but
they remain diagnostically useful. For example, clip `0.50` with threshold
`0.95` reduced unsafe false positives from 74 to 2 but rejected 232 of 464
viable states, a false-negative rate of `0.500`. This demonstrates that a
strict guard can suppress a severe information-loss hazard while producing an
unacceptable coverage collapse.

Calling that configuration “dominated” is a decision-analytic statement, not a
claim that its behavior should be deleted from the scientific record. All 42
configurations, event identities, and margin-stratified results remain in the
raw artifact.

## Interpretation

R1.4 strengthens three bounded inferences:

1. The safety benefit observed in R1.3 varies systematically with clipping
   severity rather than appearing only at one hand-selected state set.
2. Observability thresholds produce discrete safety-versus-coverage regimes;
   a stricter threshold is not uniformly better.
3. Reducing the underlying information loss can dominate compensating for it
   with an increasingly conservative gate.

The result does not establish a deployable threshold. Structural observability
is still scored against true simulated state, the system remains linear and
analytic, and the surface contains no stochastic noise or independent system
family.

## Next gate

The next smallest slice should replace oracle-scored observability with an
operational saturation detector or interval-valued velocity estimator. The
existing Pareto map can then test whether a deployable proxy preserves the
same safety-versus-coverage ordering before adding stochastic noise or a second
system family.

## Reproduction record

The immutable first-run artifact was produced on Python `3.12.13` with harness
version `0.4.0`. Raw outputs remain under the ignored path
`artifacts/runs/double-integrator-safety-coverage-map-v0.1/`.
