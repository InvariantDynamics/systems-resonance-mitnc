# ADR 0002: Make computational reducibility prior to System Resonance

- Status: accepted for the research harness
- Date: 2026-07-30
- Evidence ceiling: E1, implemented research contract
- Supersedes: the next-stage recommendation in the v0.1 validation trajectory
- Does not supersede: any completed v0.1 result, protocol, artifact, or
  nullification

## Context

The first validation trajectory began with an eight-component resonance
certificate and tested whether its measurements and safety gates behaved as
declared. That work produced useful instrument, calibration, null, and negative
results. It did not establish that the systems contained a computational
shortcut relative to a declared observer, query, horizon, tolerance, and cost
model.

Without that prerequisite, "task gain" can become any favorable performance
measure and "resonance" becomes detached from the reason the construct is
scientifically interesting: a bounded pocket in which an otherwise expensive
system evolution is computationally reducible. Stable or high-performing
behavior alone is not enough.

The sibling `structural-observability` repository already defines the proposed
typed `ReducibilityQuery`, `ShortcutTrial`, and `ReducibilityAtlasEntry`
semantics. This repository must reuse those semantics by reference rather than
silently forking them.

## Decision

A claim-bearing System Resonance evaluation is now ordered as follows:

1. Declare the system, observer frame, query, region, horizon, tolerance, error
   metric, and cost unit.
2. Compare an admissible shortcut with the declared baseline.
3. Admit only a positive, bounded result to the Reducibility Atlas.
4. Bind the exact atlas entry to this repository by source revision, schema
   hash, and canonical entry hash.
5. Evaluate the eight-component resonance certificate across a declared ordered
   axis.
6. Call the result a `resonance_episode_candidate` only when the atlas entry is
   `supported_reducibility` and the complete certificate passes. A
   `candidate_reducibility` entry remains reducibility-only.

The certificate remains an eight-component vector. Its `task_gain` component is
no longer a generic outcome measure: it must equal the observer-relative
computational reducibility gain from the bound atlas entry. The other seven
components qualify whether the shortcut pocket is useful, sustainable,
recoverable, observable, and inside a credible boundary.

A resonance episode is local to:

- one system and observer frame;
- one query and cost model;
- one region, horizon, tolerance, and error metric;
- one ordered interval such as time, layers, tokens, checkpoints, training
  steps, interventions, or graph regions;
- one declared protocol and evidence stage.

It is not a claim that the whole system is resonant, that the system is globally
reducible, or that failed shortcut search establishes global irreducibility.

The v0.1 compatibility binding is deliberately capped at E1 because the
upstream atlas-entry schema does not carry a typed evidence-stage attestation.
Before a real positive trial can support E2 or higher, a new version must bind
that stage to auditable upstream provenance rather than accepting a caller's
label.

## Ownership boundary

- `structural-observability` owns canonical computational-reducibility
  semantics and atlas-entry admission.
- Neural Tomography and Neural Geometry may produce observer frames, queries,
  trajectories, graph regions, layer records, and candidate shortcut trials.
- `systems-resonance` owns the hash-bound compatibility adapter and the
  qualification of an admitted reducibility pocket as a bounded resonance
  episode.
- Product repositories receive nothing automatically. Promotion still requires
  domain validation, a typed integration contract, conformance tests, rollback,
  and an explicit destination-repository decision.

## Consequences

The old synthetic Duffing and double-integrator studies remain valid for what
they actually tested: instrumentation, observer behavior, safety-versus-
coverage tradeoffs, and measurement semantics. They are not retroactively
classified as System Resonance evidence because they did not first establish a
computational shortcut.

The next experiment is therefore not another invented dynamical fixture. It is
a producer-contract slice against existing Neural Geometry or Neural Tomography
outputs. Its job is to declare one query and baseline cost model before
searching for reducibility. Negative, null, coverage-limited, and failed-search
results remain publishable findings under their actual evidence class.

Scale and allometry are downstream questions. A power law over system size is
not meaningful until the same reducibility query and episode semantics work
across multiple sizes and at least two system families.

## Reversal condition

Revisit this decision if computational reducibility cannot be defined without
circular dependence on the resonance certificate, or if an independently
useful construct is found that the certificate measures but reducibility does
not describe. In that case, rename and separate the construct rather than
weakening the prerequisite silently.
