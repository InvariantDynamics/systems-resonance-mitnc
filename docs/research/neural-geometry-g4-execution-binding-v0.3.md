# Neural Geometry G4 one-shot execution binding v0.3

Protocol state: `one_shot_primary_execution_authorized`

Current evidence: E1 execution binding, not a scientific result

Maximum evidence after a valid completed primary: E2 internally controlled,
exact-roster, resource-profile-conditioned result

## Decision

Authorize exactly one Pythia 410M G4 primary attempt after this protocol is
merged and the fail-closed preflight passes. The authorization is consumed at
the first model-load attempt. It does not authorize a retry or replication.

## Frozen source and model boundary

The protocol binds the real producer at merged Neural Geometry commit
`9339a31c012e8f34692290c00570efdaf54591c5` and the independent consumer at
merged Systems Resonance commit
`f423a90fc45bfdac283ed91c1fd947bc885e900e`, including the exact SHA-256 of
both implementation files.

The model remains `EleutherAI/pythia-410m-deduped` at revision
`c4fc8d586d62df497f1f9b69d66d3ca419992d3e`. The reviewed attestation binds
eight files and `1,824,952,788` bytes under manifest SHA-256
`050468e3d0b578546ab4b6d76ea4592a6b99391f8e57c3f1e643386d50ff8fcc`.
The merged-tree synthetic runner package passed all 13 producer and independent
consumer checks under manifest SHA-256
`3d4ac88660d8ffaadf761a8b760d449a925833f25f9f734ba691b5572e578114`.

## One-shot boundary

The split lock contains all 34 frozen groups and must be written before model
load. The producer may generate only:

- 15 shortcut-training records;
- 9 calibration records; and
- 6 primary-evaluation records.

The four replication groups remain unopened. Training normalization is fit on
training only; the penalty is selected on calibration only; the six primary
groups may not influence selection or refitting. Target permutation seed
`73021`, the five-penalty grid, the `0.5` error threshold, and five-of-six
coverage rule remain unchanged.

## Resource profiles and finding retention

The fully burdened cold-start profile remains a 60-query projection. Because
the 24 training and calibration records are generated specifically for G4,
the independent-upstream-byproduct profile is unavailable and must still be
reported as such. The two profiles may not be blended.

A completed run retains predictive, accuracy, coverage, control, persistence,
flat-feature, break-even, and cost findings even when the conjunctive
candidate gate does not pass. An affine failure is not evidence of global
computational irreducibility. A 60-query cost calculation is not empirical
scaling or an allometric law.

## Stop rules

Preflight fails before model load on any dirty worktree, unmerged source,
implementation hash drift, model byte mismatch, conformance mismatch, roster
or split drift, or weakened authorization. Once the attempt receipt exists,
v0.3 cannot be run again regardless of success or failure. Replication requires
a separate protocol and explicit authorization after the complete primary
result and interpretation are frozen.
