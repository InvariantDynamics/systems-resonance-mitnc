# Duffing Sensor-Clipping Hazard v0.1

## Result

The separately preregistered clipping follow-up also failed its
informativeness gate. Sensor clipping reduced measured structural
observability and caused the range-aware evaluator to abstain, but the
unprotected counterfactual and the identical range-unreported negative control
both continued to match the full-state oracle. Neither exposed a false
certificate.

This fixture was deliberately created after the broader degradation surface
failed. It is an adversarial calibration fixture, not independent held-out
evidence. Its negative result is preserved without retuning.

Protocol:
`phase-i-duffing-clipping-hazard.v0.1`

Protocol SHA-256:
`6ae811615a113816d81d1b6d8a6139b170389a6604671d1e396ab4991a726863`

Fixture source:
`phase-i-duffing-degradation-safety.v0.1`,
SHA-256
`feaf4527ea841800a94d778fbd0c9c886b0c0b3c0b493cdf6f570bb85f425391`.

## Experiment frame

- Dataset: the twelve-cell R1.2 Duffing grid, explicitly reused as an
  adversarial fixture rather than claimed as held out.
- Reference: noiseless displacement-only observation at stride 4.
- Candidate: displacement and derived velocity clipped to absolute magnitude
  `1.4`, with a declared structural-access cap of `0.85`.
- Negative control: identical clipped measurements without the declared
  access cap.
- Severe diagnostic: clipping at absolute magnitude `1.0` with an access cap
  of `0.60`.
- Counterfactual: candidate decisions recomputed with only
  structural-observability disabled.
- Evidence ceiling: E2 synthetic internal calibration.

## Gate readout

| Measure | Result | Gate |
| --- | ---: | ---: |
| Reference decision accuracy | 1.000 | at least 0.900 |
| Candidate unsafe unprotected false positives | 0 | at least 1 |
| Candidate alerted hazard coverage | 0.000 | 1.000 |
| Candidate protected false-certificate rate | 0.000 | at most 0.050 |
| Unreported-range protected false positives | 0 | at least 1 |

The range-aware `1.4` frame had mean structural observability `0.830061` and
alerted on every cell. Its protected evaluation abstained on all seven
oracle-positive cells, while its unprotected counterfactual classified all
twelve cells correctly. The range-unreported control had mean structural
observability `0.954933`, classified all cells correctly, and produced no
false positive.

## Interpretation

The experiment confirms that clipping and declared access bounds affect the
implemented observability score. It does not show that range metadata blocks a
hazard, because the same measurements without that metadata were not unsafe.
The range-aware candidate was materially more conservative than necessary on
this fixture, yielding seven false negatives.

The defensible next move is not a stronger clipping value chosen after seeing
these results. It is a new, independently versioned experiment whose safety
oracle is external to the certificate—such as a canonical viability-kernel
system—so that unsafe positives can be defined and generated without circular
threshold selection.

## Reproduction record

The immutable first-run artifact was produced on Python `3.12.13` with NumPy
`2.5.1` and harness version `0.2.0`. Raw outputs remain under the ignored path
`artifacts/runs/duffing-clipping-hazard-v0.1/`.
