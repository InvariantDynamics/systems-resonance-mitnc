# ADR 0001: Keep research validation upstream of product adoption

- Status: Accepted for repository bootstrap
- Date: 2026-07-30

## Context

System Resonance is currently an E0 theoretical synthesis with an executable
research program. This repository will contain experimental instruments,
controlled studies, and software adaptations. Mature results may later inform
the Resonance Systems product suite, but product behavior cannot serve as proof
of the theory that motivated it.

## Decision

Research artifacts remain in this repository until a specific construct passes
a named promotion gate. Product repositories consume only versioned, typed
contracts whose intended use and evidence stage are explicit.

A promotion proposal must contain:

1. the source protocol and immutable result identifiers;
2. construct validity and measurement-reliability evidence in the target
   domain;
3. access-matched baselines, negative controls, ablations, and failure cases;
4. held-out evaluation and at least one replication beyond the originating
   run;
5. a typed schema and conformance fixtures;
6. an intended-use statement and prohibited interpretations;
7. observability, rollback, and read-back requirements;
8. a security and data-boundary review; and
9. an explicit destination-repository change reviewed on its own merits.

Where runtime integration is justified, schemas are defined before consumers,
shared mesh objects cross repository boundaries, and NATS is preferred over a
new direct point-to-point integration unless the destination has an established
HTTP-only contract.

## Consequences

- A dashboard or automation can expose an E1/E2 experimental result only when
  its evidence stage and validity scope remain visible.
- Product success does not retroactively validate System Resonance.
- Negative results can narrow the theory without blocking unrelated product
  utility.
- Cross-repository changes remain separate, reviewable, and reversible.
