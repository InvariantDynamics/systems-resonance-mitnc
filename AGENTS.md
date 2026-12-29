# Systems Resonance Research Harness

This repository operationalizes the System Resonance research program. It is
not a product runtime and does not establish that a system is resonant merely
because code, a schema, a dashboard, or a worked synthetic example exists.

## Scientific boundary

- Keep claims at or below their evidence stage:
  - `E0`: theory, definition, or hypothesis.
  - `E1`: implemented instrument or executable contract.
  - `E2`: internally validated synthetic or controlled result.
  - `E3`: externally relevant benchmark or domain validation.
  - `E4`: independent replication.
  - `E5`: mechanistic or strongly causal support where the domain permits it.
- Every experiment must declare its system boundary, task, observer frame,
  resource profile, disturbance family, thresholds, controls, splits, and
  evidence-stage ceiling before claim-bearing evaluation.
- The resonance certificate has exactly eight components: task gain,
  dissipation, intervention burden, component stress, return probability,
  recovery cost, structural observability, and boundary confidence.
- Evaluate the full vector before any scalar ranking. Missing, non-finite, or
  threshold-straddling uncertainty must fail closed or return `abstain`.
- A synthetic threshold pass is a candidate under the declared protocol, not
  evidence of general system resonance.
- Preserve negative, null, and no-candidate outcomes. Do not tune thresholds
  against the evaluation result.
- Use confirmatory gates to control claim strength, not to suppress
  exploratory, null, negative, component-level, or safety-versus-coverage
  findings. Follow `docs/research/evidence-interpretation-policy.md`.

## Repository boundary

- Keep reusable code in `src/system_resonance/`, protocols in `protocols/`,
  schemas in `schemas/`, tests in `tests/`, and durable research decisions in
  `docs/`.
- Put disposable or large run outputs under `artifacts/runs/`; keep only small,
  reviewed reference artifacts in version control.
- Do not copy large source PDFs or audio into Git. Record their provenance and
  hashes in `docs/source-manifest.md`.
- Reuse observer-frame semantics from `structural-observability` by reference.
  Do not duplicate or silently fork its canonical schemas.
- Product-suite adoption requires a separate promotion decision, domain
  validation, typed integration contract, conformance tests, rollback plan,
  and explicit change in the destination repository.
- When integration begins, preserve the workspace's schema-first, shared mesh
  object, and NATS-first boundaries.

## Validation

Run:

```bash
uv sync --locked
uv run --locked python -m unittest discover -s tests -v
uv run --locked system-resonance-duffing \
  --protocol protocols/phase-i-duffing-worked-example.v0.1.json \
  --output-dir artifacts/runs/duffing-v0.1
uv run --locked system-resonance-observer-calibration \
  --protocol protocols/phase-i-duffing-heldout-observer-calibration.v0.1.json \
  --output-dir artifacts/runs/duffing-observer-calibration-v0.1
uv run --locked system-resonance-degradation-calibration \
  --protocol protocols/phase-i-duffing-degradation-safety.v0.1.json \
  --output-dir artifacts/runs/duffing-degradation-safety-v0.1
uv run --locked system-resonance-clipping-hazard \
  --protocol protocols/phase-i-duffing-clipping-hazard.v0.1.json \
  --output-dir artifacts/runs/duffing-clipping-hazard-v0.1
uv run --locked system-resonance-viability-boundary \
  --protocol protocols/phase-i-double-integrator-viability-boundary.v0.1.json \
  --output-dir artifacts/runs/double-integrator-viability-v0.1
uv run --locked system-resonance-viability-tradeoff \
  --protocol protocols/phase-i-double-integrator-safety-coverage-map.v0.1.json \
  --output-dir artifacts/runs/double-integrator-safety-coverage-map-v0.1
uv run --locked system-resonance-measurement-semantics \
  --protocol protocols/phase-i-double-integrator-measurement-semantics.v0.1.json \
  --output-dir artifacts/runs/double-integrator-measurement-semantics-v0.1
uv run --locked system-resonance-validate-neural-producer \
  --contract protocols/neural-geometry-pythia410m-producer-query.v0.1.json \
  --producer-repo-root ../neural-geometry \
  --reducibility-repo-root ../structural-observability \
  --lab-root $NG_LAB_ROOT
uv run --locked system-resonance-neural-adapter-feasibility \
  --protocol protocols/neural-geometry-pythia410m-retrospective-adapter.v0.1.json \
  --lab-root $NG_LAB_ROOT
uv run --locked system-resonance-validate-neural-dry-run \
  --protocol protocols/neural-geometry-pythia410m-prospective-dry-run.v0.1.json \
  --package-dir /outside-git/pythia410m-g3r \
  --producer-validation /outside-git/pythia410m-g3r-producer-validation.json \
  --producer-repo-root ../neural-geometry \
  --output /outside-git/pythia410m-g3r-consumer-validation.json
uv run --locked system-resonance-validate-neural-shortcut-trial \
  --protocol protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.1.json \
  --producer-repo-root ../neural-geometry
uv run --locked system-resonance-validate-neural-shortcut-cost-policy \
  --protocol protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.2.json \
  --producer-repo-root ../neural-geometry \
  --g3r-cost-ledger $NG_LAB_ROOT/system-resonance/g3r/2026-08-01-pythia410m-g3r-v0.1-hardened/cost/cost_ledger.json
uv run --locked system-resonance-validate-neural-shortcut-runner-conformance \
  --contract protocols/neural-geometry-pythia410m-g4-runner-conformance.v0.1.json \
  --producer-repo-root ../neural-geometry \
  --package-dir artifacts/reference/neural-geometry-pythia410m-g4-runner-conformance-package.v0.1 \
  --git-reference
uv run --locked system-resonance-validate-neural-model-snapshot-attestation \
  --contract protocols/neural-geometry-pythia410m-model-snapshot-attestation.v0.1.json \
  --cache-root $NG_LAB_ROOT/cache/huggingface/hub \
  --package-dir artifacts/reference/neural-geometry-pythia410m-model-snapshot-attestation-package.v0.1 \
  --git-reference
uv run --locked system-resonance-neural-g4-execution validate \
  --protocol protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.3.json \
  --package-dir artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/package \
  --git-reference \
  --output /outside-git/pythia410m-g4-primary-v0.3-audit-validation.json
uv run --locked system-resonance-validate-neural-atlas-admission \
  --protocol protocols/neural-geometry-pythia410m-g5-atlas-admission-readiness.v0.1.json \
  --repo-root . \
  --source-repo-root ../structural-observability
uv run --locked system-resonance-validate-neural-atlas-localization \
  --protocol protocols/neural-geometry-pythia410m-g5-fixed-map-localization-preregistration.v0.2.json \
  --repo-root . \
  --producer-repo-root ../neural-geometry
uv run --locked system-resonance-validate-neural-atlas-runner-conformance \
  --contract protocols/neural-geometry-pythia410m-g5-runner-conformance.v0.1.json \
  --producer-repo-root ../neural-geometry \
  --package-dir artifacts/reference/neural-geometry-pythia410m-g5-runner-conformance-package.v0.1 \
  --git-reference
uv run --locked system-resonance-validate-neural-atlas-execution-preflight \
  --protocol protocols/neural-geometry-pythia410m-g5-fixed-map-localization-execution-preflight.v0.3.json \
  --consumer-repo-root . \
  --producer-repo-root ../neural-geometry \
  --lab-root $NG_LAB_ROOT
uv run --locked system-resonance-validate-ladder \
  --ladder protocols/system-resonance-validation-trajectory.v0.7.json
```

Report the exact interpreter and command used. Do not commit, push, publish, or
promote results unless Zac explicitly requests the next boundary.

The preregistered R1.2 degradation and clipping protocols currently return
exit status `2` because their first-run scientific gates failed. Preserve that
outcome. A new protocol version is required for any changed fixture, threshold,
frame, or gate.

The preregistered G6 measurement-semantics protocol also returns exit status
`2`: its first run nullified the unique structural-observability safety claim.
Preserve the protocol hash, nullification, and severe viable-state coverage
cost. Do not reinterpret successful execution as a passed scientific gate.

The G3 retrospective adapter command also returns exit status `2`: its valid
structural audit found that the quarantined Pythia payload is only partially
compatible and cannot execute the frozen shortcut comparison. Preserve the
missing-field map and route repair through G3R rather than weakening G2.

G4 v0.1 and v0.2 remain preserved E1 preregistration and cost-policy records.
G4 v0.3 subsequently bound clean merged source commits, the complete
eight-file, 1,824,952,788-byte model attestation, the validated runner, and one
explicit authorization. Its one-shot primary is complete and the authorization
is consumed. The E2 candidate passed narrowly: macro normalized error
`0.49943623132091625` against tolerance `0.5`, exactly five of six primary
groups within tolerance, one retained group RMSE `1.2889467644094368`, and
lower error than all frozen controls. Direct replay error was zero. The fully
burdened recurring-60 FLOP profile passed with log shortcut gain
`0.4226459680384159` and break-even `39.31863005459756` queries. The six-query
upstream-byproduct profile remained unavailable. All four replication groups
remain unopened.

Preserve the complete committed package, preflight receipt, attempt receipt,
independent validation, outlier, controls, and both cost profiles. Never rerun,
refit, retune, or open replication under v0.3. A new protocol and explicit
authorization are required for scientific reproduction or replication. The
result supports only an exact-roster E2 candidate pocket of computational
reducibility; it does not establish resonance, transfer, measured operational
savings, scaling, allometry, mechanism, or product readiness. `--git-reference`
audit replay skips only original file mtimes, which Git cannot preserve; every
file, hash, size, split, record, control, cost formula, and independent replay
remains fail-closed.

The G5 v0.1 atlas-admission contract is an E1 readiness instrument, not an
execution preregistration or an upstream admission. It binds the merged G4
evidence and current Structural Observability atlas schema, reproduces an exact
`candidate_reducibility` proposal, and freezes two conceptual localization
axes plus finding-retention rules. It authorizes no model load, record
generation, refit, calibration, primary evaluation, replication, upstream
mutation, atlas admission, resonance-episode evaluation, or product promotion.
A new source-bound execution protocol and explicit one-shot authorization are
required before any G5 measurement. Preserve the exact G4 candidate even if
broader localization fails, and retain every continuous, partial, null,
negative, prompt-stratum, observer-ablation, and uncertain-boundary result.

G5 v0.2 freezes the next fixed-map localization question but remains
non-executing E1 evidence. It reuses only the 30 already opened G4 groups for
270 new cell-by-group observations across eight neighboring final-token cells
and one observer ablation; all four G4 replication groups remain sealed. The
G4 map, penalty, and normalizers cannot be refit or reselected. Each cell is
classified independently, all cells need not pass, and no fresh prompt-
distribution, scaling, or allometric claim is supported. Its historical source
audit remains immutable. The generic replay, observer, cost, and synthetic
package kernels were subsequently implemented, but a scientific model-running
entrypoint remains absent.

The G5 runner-conformance v0.1 contract binds merged Neural Geometry revision
`040047afc31911fddb907de8cc4bb1d3844b4e7b` and its transitive local helper
hashes. The reviewed synthetic package passed all 13 producer checks and all 15
independent Systems Resonance checks over nine cells and 270 records without
model access. This is E1 software-conformance evidence only. Preserve the
package, source hashes, independent numeric replay, mixed synthetic positive
and negative paths, and all false authorization flags.

G5 execution-preflight v0.3 binds the clean merged consumer commit, producer
revision, complete retained G4 evidence, model attestation, exact cell and
group roster, one reserved run ID, and outside-Git package paths. Its valid
preflight found that the merged producer exposes only synthetic conformance
entrypoints and cannot load the model, generate neural records, or publish the
scientific package. Preserve `execution_ready: false`, all false authorization
flags, and the two blockers: a separate merged scientific producer entrypoint
and explicit one-shot authorization. No model-cache access, model load,
neural-lab data access, record generation, replication, localization result,
scaling result, or allometry result has occurred.
