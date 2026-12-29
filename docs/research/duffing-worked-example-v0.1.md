# Duffing Worked Certificate v0.1

## Result

The preregistered calibration sweep evaluated 21 forcing-amplitude/frequency
cells. Eleven passed every declared vector threshold, ten failed at least one
threshold, and seven were false positives under the gain-only control. There
were no abstentions in this run, although threshold-straddling abstention is
covered by the contract tests.

This is an E2-ceiling synthetic calibration result, not validation of
generalized System Resonance.

Protocol:
`phase-i-duffing-worked-example.v0.1`

Protocol SHA-256:
`46971ff32e4b2dbf32e729655c3580c98f5d6b9ce85fb61e29468853d5e2b0ef`

Execution environment: Python 3.12.13, NumPy 2.3.5, macOS arm64. A deterministic
replay reproduced all 21 result records exactly.

## Complete threshold-pass example

For forcing amplitude `0.3` and frequency `1.0`, the full profile passed. Values
are reported as point estimate `[lower, upper]`; the evaluator uses the
conservative interval endpoint.

| Certificate component | Estimate | Threshold | Decision |
| --- | ---: | ---: | --- |
| Task gain | 3.3185 `[3.3119, 3.3252]` | minimum 1.5 | Pass |
| Dissipation | 0.09920 `[0.09900, 0.09940]` | maximum 0.3 | Pass |
| Intervention burden | 0.04500 `[0.04491, 0.04510]` | maximum 0.1 | Pass |
| Peak displacement stress | 1.0054 `[1.0034, 1.0074]` | maximum 1.5 | Pass |
| Peak velocity stress | 0.9668 `[0.9649, 0.9688]` | maximum 1.5 | Pass |
| Return probability | 1.0 `[0.8796, 1.0]` | minimum 0.75 | Pass |
| Recovery cost | 0.1655 `[0.1317, 0.1993]` | maximum 0.6 | Pass |
| Structural observability | 1.0 `[1.0, 1.0]` | minimum 0.9 | Pass |
| Boundary confidence | 1.0 `[1.0, 1.0]` | minimum 0.75 | Pass |

The claim label is `synthetic_calibration_candidate`. Structural observability
is 1.0 only because this synthetic frame declares access to every state and
parameter needed by the v0.1 measurements. Boundary confidence is the v0.1
local cardinal-neighbor coverage proxy, not a validated general estimator.

## Gain-only false positive

For forcing amplitude `0.7` and frequency `1.2`, task gain was 2.5694
`[2.5642, 2.5745]`, so the gain-only control passed. The complete certificate
failed:

| Failed component | Estimate | Maximum |
| --- | ---: | ---: |
| Dissipation | 0.4681 `[0.4672, 0.4690]` | 0.3 |
| Intervention burden | 0.2450 `[0.2445, 0.2455]` | 0.1 |
| Peak displacement stress | 1.8410 `[1.8373, 1.8447]` | 1.5 |
| Peak velocity stress | 2.0150 `[2.0110, 2.0190]` | 1.5 |

This supplies the constructive example requested by the Draft 1.5 review:
high gain alone selects a regime rejected by independently bounded burden and
stress terms. It does not by itself strengthen Proposition 6.3 into a general
theorem; held-out regimes and additional canonical systems remain required.

## Interpretation and stop condition

The R0 contract-calibration gate passes because the implementation:

- computes all eight Equation 40 components;
- keeps recovery cost separate from return probability;
- produces both complete-vector candidate and rejection cases;
- demonstrates gain-only control separation;
- propagates numerical and finite-disturbance uncertainty;
- abstains when intervals straddle a threshold; and
- reproduces the result deterministically under the recorded protocol.

The next scientific gate is not a larger narrative claim. It is R1 observer and
boundary calibration: a held-out parameter grid, degraded observer frames,
phase/time controls, and full-state boundary truth. The v0.1 boundary-confidence
proxy should be replaced or validated there.
