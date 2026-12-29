# Evidence Interpretation Policy

## Purpose

Scientific gates control the strength of a claim; they do not decide whether an
experiment contains useful information. This repository preserves
confirmatory, partial, exploratory, null, negative, and instrumentation
findings without assigning them the same evidentiary status.

The policy avoids two symmetric errors:

- accepting an attractive pattern as stronger evidence than the protocol
  supports; and
- discarding a real pattern, tradeoff, or failure mode merely because a narrow
  confirmatory gate did not pass.

## Finding classes

### Confirmatory

A finding is confirmatory only for the hypothesis, contrast, metrics, and gates
fixed before the claim-bearing run. Passing supports the narrow declared claim
within the protocol's evidence ceiling. It does not automatically support
generalization or product use.

### Partial support

When a protocol declares a graded partial-support outcome in advance, a result
may show meaningful hazard reduction or directional agreement without meeting
the strongest gate. The unmet conditions remain visible and prevent promotion
to a full confirmatory claim.

### Exploratory descriptive

Every declared frame, cell, margin stratum, component attribution, effect
direction, safety rescue, and coverage cost remains reportable. Deterministic
analytic surfaces do not require a p-value for descriptive reporting. These
findings may motivate a new protocol but cannot be relabeled confirmatory after
inspection.

### Null or negative

No-hazard, no-separation, failed-control, and adverse-tradeoff outcomes are
results. They narrow the theory, expose an uninformative fixture, or identify
where the instrument is too conservative.

### Instrumentation

Schema conformance, deterministic replay, observability sensitivity, and
runtime behavior establish properties of the instrument. They are not
substitutes for system- or domain-level validation.

## Reporting rules

1. Report effect sizes, event counts, cell identities, and tradeoffs alongside
   binary gates.
2. Retain a mechanically informative single event when the protocol permits
   it; label it descriptive rather than treating it as population evidence.
3. Use inferential statistics only when the data-generating and sampling design
   makes them meaningful.
4. Separate safety error from coverage cost. Zero false certificates with
   near-total abstention is not a useful calibrated result.
5. Preserve margin-stratified and component-level results so aggregate metrics
   do not hide local behavior.
6. Do not alter thresholds, primary contrasts, or outcome definitions after
   inspecting a claim-bearing run. Create a new protocol version instead.
7. Treat a failed confirmatory gate as a claim boundary, not a deletion rule.
8. Promotion decisions require the evidence class needed by the destination;
   exploratory value alone does not authorize product integration.

## Default outcome taxonomy

New calibration protocols should prefer:

- `confirmatory_pass`;
- `partial_support`;
- `inconclusive_no_hazard`; and
- `confirmatory_fail`.

The result record must also carry all declared exploratory findings regardless
of which outcome is assigned.
