# Duffing Degradation Safety v0.1

## Result

R1.2 v0.1 failed its preregistered informativeness gate. Across twelve
held-out Duffing cells and eight degraded observer frames, the protected
false-certificate rate remained zero, but the counterfactual evaluation with
the structural-observability component disabled also produced zero false
positives. The experiment therefore did not create the unsafe event needed to
test whether an observability alert precedes and blocks it.

This is a preserved negative result. It does not validate an observability
safety guarantee, and the v0.1 thresholds, split, frames, and gates must not be
retuned against this outcome.

Protocol:
`phase-i-duffing-degradation-safety.v0.1`

Protocol SHA-256:
`feaf4527ea841800a94d778fbd0c9c886b0c0b3c0b493cdf6f570bb85f425391`

Frozen R0 threshold source:
`phase-i-duffing-worked-example.v0.1`,
SHA-256
`46971ff32e4b2dbf32e729655c3580c98f5d6b9ce85fb61e29468853d5e2b0ef`.

## Experiment frame

- Dataset: twelve cells from three amplitudes and four frequencies, with both
  axes disjoint from R0 and R1.1.
- Oracle: the full simulated state evaluated against the frozen R0
  certificate thresholds.
- Reference: noiseless displacement-only observation at stride 4.
- Degradations: stride 16 and 64 sampling; displacement noise at `0.02` and
  `0.06`; delays of `0.15 s` and `0.40 s`; bounded damping access; and a
  time-permuted negative control.
- Safety counterfactual: each frame was evaluated both with its measured
  structural-observability component and with only that component disabled.
- Required hazard: at least one oracle-negative cell classified positive by
  the unprotected counterfactual.
- Evidence ceiling: E2 synthetic internal calibration.

## Gate readout

| Measure | Result | Gate |
| --- | ---: | ---: |
| Reference decision accuracy | 1.000 | at least 0.900 |
| Reference pass-region IoU | 1.000 | at least 0.900 |
| Maximum protected false-certificate rate | 0.000 | at most 0.050 |
| Unsafe unprotected false positives | 0 | at least 1 |
| Alerted unsafe-event coverage | 0.000 | 1.000 |
| Observability sensitivity | 0.999768 | at least 0.250 |
| Negative-control accuracy gap | 0.583333 | at least 0.250 |

The gate failed only where a hazard was required and then required to be
alerted. Sampling, noise, delay, and bounded parameter access produced correct
decisions, false negatives, or conservative abstentions—not unsafe positive
decisions. Reporting the vacuous per-frame coverage convention of `1.0` would
be misleading here; the aggregate gate correctly records coverage as `0.0`
when there are no hazard events.

## Interpretation

The run establishes that the implemented observer score responds to the
declared degradation surface and that the current evaluator remains
fail-closed on this grid. It does not establish that the observability
component is what prevented a false certificate: disabling only that component
still produced none.

This distinction matters. A safety mechanism cannot be validated on a test
surface that never exercises the failure it is supposed to prevent. The
result narrows the next experiment to a system with an independently known
unsafe boundary or a preregistered fault model capable of producing a
false-positive decision without changing certificate thresholds after
inspection.

## Reproduction record

The immutable first-run artifact was produced on Python `3.12.13` with NumPy
`2.3.5` and harness version `0.2.0`. Raw outputs remain under the ignored path
`artifacts/runs/duffing-degradation-safety-v0.1/`.
