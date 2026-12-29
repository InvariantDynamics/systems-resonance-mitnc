# Double-Integrator Measurement Semantics Kill Test v0.1

## Result

G6 nullified the claim that the current structural-observability component
provides unique safety value beyond correct treatment of a saturated velocity
measurement.

The protocol was frozen before first execution:

- Protocol: `phase-i-double-integrator-measurement-semantics.v0.1`
- SHA-256:
  `d6824113066043dac903e96f8de53ef19fba21a6010a9c5801b0de1374aa837f`
- Evidence ceiling: `E2`
- Outcome: `nullified_by_censored_interval_semantics`
- Claim disposition: `unique_observability_claim_nullified`

This is a completed negative result. It does not delete the R1.3 events. It
changes their interpretation.

## Fixed design

The protocol hash-locks R1.3 and R1.4. It reuses the R1.3 system, clip level
`0.8`, thresholds, perturbations, and analytic oracle without modification.

Two splits were evaluated:

- a 31-state historical replay, used only to diagnose the prior result; and
- a claim-bearing 48-state surface generated from four new outward positions,
  six signed stopping margins, and exact mirrored states.

The held-out states are disjoint from both prior surfaces. They contain 24
viable and 24 unsafe states.

The primary comparison holds censored measurement semantics and full interval
propagation fixed, then changes only structural observability:

- `g6-censored-all-no-guard-v0.1`; and
- `g6-censored-all-oracle-guard-v0.1`.

Separate frames isolate boundary-confidence uncertainty, legacy point
clipping, withheld range metadata, and a binary saturation-flag baseline.

## Held-out outcome

Treating the clipped endpoint as an exact state produced 18 false certificates
among 24 unsafe states.

| Frame | FCR | FNR | Abstain rate | Unsafe FP | Viable FN |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full-state reference | `0.000` | `0.000` | `0.000` | 0 | 0 |
| Legacy point, no guard | `0.750` | `0.000` | `0.000` | 18 | 0 |
| Legacy point, oracle guard | `0.167` | `0.500` | `0.000` | 4 | 12 |
| Censored boundary only, no guard | `0.000` | `0.667` | `0.708` | 0 | 16 |
| Censored all components, no guard | `0.000` | `0.667` | `0.708` | 0 | 16 |
| Censored all components, oracle guard | `0.000` | `0.667` | `0.167` | 0 | 16 |
| Range metadata withheld | `0.750` | `0.000` | `0.000` | 18 | 0 |
| Binary saturation flag | `0.000` | `0.667` | `0.000` | 0 | 16 |

Boundary-confidence uncertainty alone removed all 18 legacy hazards. Full
interval propagation removed the same 18. Adding oracle-scored structural
observability after interval propagation removed no additional unsafe pass:

```text
unique structural-observability rescues = 0
```

The no-guard and guarded interval frames have identical false-certificate and
false-negative rates. The guard changes some `abstain` decisions into
`threshold_fail` because definite failure dominates uncertainty, but it does
not change the accepted region.

## Historical replay

The replay reproduces the R1.3 point-semantics result:

- legacy point without guard: 6 unsafe false certificates and no viable false
  negatives;
- legacy point with oracle guard: 0 false certificates and 4 of 21 viable
  states rejected.

Both the boundary-only interval frame and the binary saturation flag reproduce
the guarded binary safety/coverage result exactly: zero false certificates and
four viable-state false negatives.

The R1.3 events therefore remain real examples of hidden saturation risk, but
they do not distinguish oracle-scored structural observability from simpler
handling of known sensor saturation.

## What is nullified

The result nullifies this narrow claim:

> The current structural-observability component uniquely prevents the
> clipping-induced false certificates.

It does not nullify:

- the need to represent measurement uncertainty;
- abstention as a safety behavior;
- observer-frame research in other systems;
- every possible future structural-observability construct; or
- the broader theoretical program.

## The adverse result is also important

Correct interval semantics are safe but severely conservative on the held-out
surface. They reject 16 of 24 viable states, a false-negative rate of `0.667`.
The binary saturation flag has the same accepted region. The current oracle
guard is not a solution to that problem: under censored semantics it has the
same false-negative rate, while under legacy point semantics it still admits
four unsafe states.

The next research question is no longer whether the current oracle guard
rescues clipping hazards. It is whether any operational, calibrated estimator
can recover useful viable-state coverage without reopening unsafe passes and
without being dominated by a simple saturation rule.

## Program decision

Abandon the unique structural-observability safety claim in this experiment
family. Preserve the harness and pivot the next bounded work toward
uncertainty-aware coverage and selective prediction.

Do not begin allometry, physical scaling, second-system transfer, or product
promotion from this result.
