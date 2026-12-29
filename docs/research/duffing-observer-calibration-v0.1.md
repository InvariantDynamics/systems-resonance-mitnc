# Duffing Held-Out Observer Calibration v0.1

## Result

R1.1 passed its preregistered synthetic gate without changing the R0
certificate thresholds. The displacement-only observer exactly matched the
full-state oracle's pass/fail decisions on all eighteen interleaved held-out
parameter cells. The time-permuted negative control failed every
oracle-positive cell.

This is an E2-ceiling within-system result. It is not evidence of cross-system,
cross-domain, or production observer validity.

Protocol:
`phase-i-duffing-heldout-observer-calibration.v0.1`

Protocol SHA-256:
`ddc80095b8e1b95e11b9b957fa3f0cf37bd5b09f6097ed5f08deb4f7282595e1`

Frozen R0 threshold source:
`phase-i-duffing-worked-example.v0.1`,
SHA-256
`46971ff32e4b2dbf32e729655c3580c98f5d6b9ce85fb61e29468853d5e2b0ef`.

## Experiment frame

- Hypothesis: a displacement-only observer with fixed stride-4 sampling and
  finite-difference velocity reconstruction will preserve held-out
  full-certificate decisions better than a time-permuted control.
- Dataset: eighteen synthetic cells formed by three forcing amplitudes and six
  forcing frequencies not present in the R0 calibration grid.
- Input representation: sampled displacement and known time/forcing phase;
  velocity reconstructed without oracle labels.
- Oracle: full simulated displacement and velocity.
- Candidate: noiseless displacement-only samples at stride 4.
- Negative control: the same samples and access with displacement values
  permuted over time.
- Split: frequencies `0.75`, `0.85`, `0.95`, `1.05`, `1.15`, and `1.25`,
  interleaved between the frozen R0 calibration frequencies.
- Metrics: decision accuracy, false-certificate rate, false-negative rate,
  pass-region intersection-over-union, and mean structural-observability
  reconstruction score.
- Leakage controls: frozen threshold hash, disjoint frequencies, no certificate
  labels supplied to observers, and frame settings fixed before evaluation.

## Gate readout

| Frame | Accuracy | False-certificate rate | False-negative rate | Pass-region IoU | Mean observability |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full-state oracle | Reference | Reference | Reference | Reference | 1.000 |
| Displacement-only stride 4 | 1.000 | 0.000 | 0.000 | 1.000 | 0.999783 |
| Time-permuted control | 0.444 | 0.000 | 1.000 | 0.000 | 0.000 |

The oracle classified ten cells as threshold passes and eight as failures. The
candidate recovered all ten positives and all eight negatives. The control
classified every cell as non-passing, yielding an accuracy gap of `0.5556` and
an observability gap of `0.999783` relative to the candidate. Both exceeded the
predeclared separation gates.

## Interpretation

The positive result establishes that the v0.1 decision pipeline is not
intrinsically dependent on direct velocity access for this noiseless,
well-sampled Duffing setting. The negative control also shows that preserving
sample count and marginal displacement values while destroying temporal
ordering destroys the relevant certificate signal.

The result is intentionally narrower than “partial observation works.” The
candidate has no measurement noise, no delay, known forcing phase, the same
system family as R0, and a regular interpolation-style held-out split.
Structural observability is an oracle-scored reconstruction metric available
for synthetic calibration, not a production measurement.

## Next gate

R1.2 should preregister a degradation surface spanning sampling stride, noise,
delay, and parameter omission. It must estimate when decision error and
false-certificate risk rise, test whether the observability score detects that
loss before unsafe false positives occur, and evaluate a system with a known
viability boundary. The current local-neighbor boundary-confidence proxy
remains unvalidated.
