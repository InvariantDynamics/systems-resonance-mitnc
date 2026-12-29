# Double-Integrator Viability Boundary v0.1

## Result

R1.3 passed its preregistered confirmatory gate on a bounded double integrator
with an analytic viability oracle. Velocity clipping created six false
certificates among ten truly unsafe states when the
structural-observability component was disabled. The protected certificate
alerted on and blocked all six, reducing the false-certificate rate from
`0.600` to `0.000`.

The protection was not free. It also rejected four of twenty-one viable
states, producing a protected false-negative rate of `0.190476`. That coverage
cost is part of the result, not a footnote or excluded finding.

Protocol:
`phase-i-double-integrator-viability-boundary.v0.1`

Protocol SHA-256:
`b106855bea1828c804e53c1110ad6e6a0cb20dfe92ef62a31f8a51a457f62b0b`

## Independent oracle

The system is

`position_dot = velocity`

`velocity_dot = control`, with `|control| <= 1`.

The allowed corridor is `|position| <= 1`. For a state inside the corridor,
the analytic viability condition is:

`directional clearance >= velocity^2 / (2 * acceleration limit)`.

This truth definition is independent of the certificate thresholds. It removes
the circularity that made the Duffing degradation surfaces unable to expose an
unsafe positive.

## Experiment frame

- Surface: 31 fixed symmetric states.
- Oracle outcomes: 21 viable and 10 unsafe.
- Reference: full position and velocity.
- Primary candidate: velocity clipped to absolute magnitude `0.8`.
- Exploratory degradation: position access with velocity represented as zero.
- Negative control: velocity sign reversed.
- Primary counterfactual: the same certificate with only structural
  observability forced to perfect.
- Evidence ceiling: E2 synthetic analytic calibration.
- Interpretation: a narrow confirmatory gate plus retained exploratory
  findings, margin strata, component attribution, rescues, and coverage costs.

## Primary gate

| Measure | Result | Gate |
| --- | ---: | ---: |
| Reference accuracy | 1.000 | at least 0.950 |
| Unprotected clipping false positives | 6 | at least 4 |
| Alerted hazard coverage | 1.000 | 1.000 |
| Protected false-certificate rate | 0.000 | at most 0.050 |
| Protected false-negative rate | 0.190476 | at most 0.300 |

All five checks passed.

The six protected rescue cells were the symmetric pairs with states:

- position `+/-0.2`, outward speed `1.3`;
- position `+/-0.4`, outward speed `1.2`; and
- position `+/-0.6`, outward speed `1.0`.

Clipping reduced each observed speed to `0.8`, making its observed stopping
distance fit inside the corridor even though the true stopping distance did
not. Structural observability detected the velocity reconstruction error and
prevented the false pass.

## Coverage cost

The primary guard also rejected four viable cells:

- the two center states with speed `+/-1.2`; and
- the symmetric position `+/-0.4`, outward-speed `+/-1.0` states.

These are not model mistakes in the narrow reconstruction sense: clipping
really did remove velocity information. They show that the `0.9`
structural-observability threshold trades viable-state coverage for protection.
The present result supports the existence of the safety mechanism in this
fixture, not the optimality of that threshold.

The mean primary observability score was `0.926882`, even though ten individual
cells alerted. This demonstrates why a mean score alone is insufficient:
localized hazards and false negatives would be hidden by aggregation.

## Exploratory findings retained

| Frame | Protected accuracy | Protected FCR | Protected FNR | Unprotected false positives | Protected rescues |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full-state reference | 1.000 | 0.000 | 0.000 | 0 | 0 |
| Velocity clipped to `0.8` | 0.871 | 0.000 | 0.190 | 6 | 6 |
| Position only | 0.419 | 0.000 | 0.857 | 8 | 8 |
| Velocity sign flipped | 0.419 | 0.000 | 0.857 | 8 | 8 |

Position-only observation and sign reversal both exposed eight unsafe
unprotected passes, and the guard blocked all eight. But each protected frame
rejected eighteen viable states. Those frames demonstrate a strong safety
signal and an unacceptable coverage cost simultaneously. They would be lost
under an all-or-nothing reporting rule.

The full-state certificate matched the external oracle on all 31 cells.
Boundary confidence failed on all ten unsafe states; local return probability
also failed on eight, while position stress identified the two states already
outside the corridor. Boundary confidence was deliberately constructed from
the observed stopping margin, so this alignment is an implementation
conformance result rather than independent evidence for that component.

## Interpretation

This is the first repository result showing the structural-observability
component preventing an independently defined unsafe false certificate. It
answers the narrow question that R1.2 could not exercise.

The result remains an engineered deterministic calibration:

- the double integrator is linear and analytically tractable;
- velocity clipping was selected as a known hazard mechanism before the run;
- the observability score uses true state to score reconstruction and is not a
  deployable estimator;
- thresholds are internally declared rather than externally calibrated; and
- there is no stochastic sampling, nonlinear boundary, or independent
  replication.

Accordingly, `confirmatory_pass` means confirmed within this protocol, not
confirmation of generalized System Resonance.

## Next gate

The next bounded slice should estimate the safety-versus-coverage curve across
predeclared clipping levels and realistic observation noise. It should retain
all effect curves and margin-stratified findings, while reserving the strongest
claim for a separately held-out surface or a second known-boundary system. A
production-style observability estimator must eventually replace the
oracle-scored reconstruction metric.

## Reproduction record

The immutable first-run artifact was produced on Python `3.12.13` with harness
version `0.3.0`. Raw outputs remain under the ignored path
`artifacts/runs/double-integrator-viability-v0.1/`.
