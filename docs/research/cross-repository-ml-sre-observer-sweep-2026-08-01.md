# Cross-Repository ML and SRE Observer Sweep

Date: 2026-08-01

Repositories in scope:

- `InvariantDynamics/systems-resonance`
- `InvariantDynamics/neural-geometry`
- `InvariantDynamics/structural-observability`

## Decision

Continue, but only to G4 protocol planning. The G3R producer instrument is now
executable and independently validated at E1. Nothing in this sweep establishes
a shortcut, computational-reducibility pocket, resonance episode, scale law,
or allometric relation. The next scientific expenditure should remain the
smallest preregistered prospective shortcut trial that can preserve positive,
negative, null, component, coverage, and cost-only outcomes.

The SRE decision is conditional. Neural Geometry has a strong offline CI
control surface. Systems Resonance now has an equivalent local workflow ready
to publish. Structural Observability's experiment code passes when supplied
the required environment, but its scientific validation path is not yet a
durable CI or dependency contract. Repository-governance and supply-chain
controls also remain incomplete across the three repositories.

## Observer frames

| Question | ML and AI engineering observer | SRE observer |
| --- | --- | --- |
| Correct object | Are system, frame, query, target, baseline, split, and evidence semantics explicit? | Can the exact object be located, hash-verified, retained, and replayed after the originating process exits? |
| Leakage | Are target, future, primary, and replication fields excluded from observer inputs? | Do filesystem layout, logs, telemetry, caches, and failure reports preserve that boundary operationally? |
| Reproducibility | Are protocol, seeds, model revision, metric order, tolerance, and controls frozen? | Are interpreter, lockfile, source state, command, artifact manifest, runtime, resource use, and exit semantics recorded? |
| Failure | Is a negative or null result retained without claim inflation? | Does the job fail closed, avoid partial publication and overwrite, leave diagnostics, and distinguish invalid execution from a failed scientific gate? |
| Scale | Does the design define system size, response, cost, coverage, and held-out prediction? | Can runtime, memory, storage, queueing, retry, and artifact growth be measured before increasing model or dataset size? |
| Promotion | Is evidence stage at or below the supported claim? | Are review, CI, branch policy, rollback, retention, and release authority enforced before remote or product promotion? |

## Changes made in this slice

### Neural Geometry

- Added an atomic, non-overwriting G3R package producer with pre-generation
  split lock, permanent dry-run exclusion, exact one-to-one group linkage, and
  separate observer, target, and baseline-private records.
- Added a direct layer-12-to-layer-24 replay that preserves model-native private
  state and independently verifies both state and ordered metric-vector output.
- Added target/future-field leakage rejection, exact package-tree and hash
  validation, transitive producer-source hashing, worktree-state binding,
  operation telemetry, component cost plumbing, and failure receipts.
- Hardened package intake so internal symlinks are rejected before any package
  content read, and made standalone validation-report publication atomic and
  non-overwriting.
- Registered both producer and validator commands in project governance and
  documented their validation boundary.

### Systems Resonance

- Added the frozen G3R protocol and independent consumer validator. The consumer
  reads SafeTensors headers rather than tensor payloads and requires a separate
  successful Neural Geometry replay report.
- Completed G3R in validation trajectory v0.3 and routed the next decision to
  G4 protocol planning only.
- Added a small reviewed reference receipt while retaining model tensors and
  full records in the outside-Git Neural Geometry lab.
- Added a least-privilege CI workflow with pinned actions, locked `uv`
  installation, Python 3.11 and 3.12 validation, the full unit suite, current
  ladder validation, whitespace checks, timeouts, concurrency control, and a
  checksum-verified Gitleaks history scan.

### Structural Observability

No files were changed. The local checkout is six commits behind `origin/main`
and contains four groups of untracked user materials, including a ZIP and an
extracted package. The sweep used read-only Git and a detached temporary
worktree of `origin/main`, then removed only that temporary worktree. Updating,
ignoring, relocating, or committing the user's local materials would require a
separate scoped decision.

## Findings ordered by operational severity

### P1 — Default-branch policy is not enforced

GitHub reports `main` as unprotected in all three private repositories.
Systems Resonance and Neural Geometry have no active rulesets. Structural
Observability has two branch rulesets named `main` and `protect-main`, but both
have enforcement disabled. All repositories currently allow merge commits,
squash merges, and rebases, and none automatically deletes merged branches.

Impact: required CI, review, signed history, and force-push/deletion controls
can be bypassed by a direct write to `main`. This is especially material once a
repository emits claim-bearing evidence or tag-triggered releases.

Recommended control: explicitly choose and enable required checks and review
rules after the new Systems Resonance workflow has a successful remote run.
This sweep did not change branch protection or repository permissions because
those are externally visible authority changes.

### P1 — Structural experiment validation is absent from CI and unlocked

Structural Observability's remote workflows build documents, create issues, or
publish tag releases. None runs the six experiment test modules on
`origin/main`. Its `experiments/requirements.txt` uses broad, unpinned package
requirements and has no committed lockfile or declared interpreter version.

A dependency-free system-Python attempt produced eleven passing tests plus five
collection import errors for missing `numpy` and `jsonschema`; that was an
environment failure, not a scientific result. The exact experiment suite then
passed 72 tests in a detached `origin/main` worktree when run with explicit
transient `numpy` and `jsonschema>=4.20,<5` dependencies.

Impact: a clean operator or runner cannot deterministically reproduce the test
environment, and scientific contract drift can merge while document CI remains
green.

Recommended control: add a locked environment and an offline experiment CI job
covering all six modules, protocol validation, diff hygiene, and failure-class
semantics. Do this from a clean checkout based on current `origin/main`, not the
stale local worktree.

### P1 — Structural release supply chain is insufficiently pinned

The document workflow uses `ubuntu-latest`, a mutable container tag, and
mutable major action tags. The tag-release workflow uses mutable action tags,
downloads a Pandoc Debian package without validating its checksum, installs
unpinned apt packages, and grants `contents: write`. Neither workflow declares
concurrency control or a job timeout.

Impact: upstream action, runner, container, or package drift can alter build or
release behavior without a repository change. The release job has enough
authority to publish artifacts when a matching tag appears.

Recommended control: pin runner images, containers, and actions by immutable
digest or commit; verify the Pandoc artifact checksum; add explicit timeouts and
concurrency; and preserve the write permission only on the release job.

### P2 — Systems Resonance CI is implemented but not yet remote evidence

GitHub reports no workflow runs for Systems Resonance because the workflow is
currently an uncommitted local change. Its local tests and ladder can validate
the implementation, but branch policy should not require the check until the
workflow is pushed and has completed successfully on GitHub.

### P2 — The producer reference is hash-bound to a dirty worktree

The final G3R reference binds ten transitive producer inputs, origin commit
`5ee48fbe46f6ee25629bedf48a7f70d1883cccbc`, and the complete dirty-worktree
status digest. Both validators confirmed that the current state matched those
hashes. This is adequate for E1 instrument evidence and visible as a warning;
it is not the preferred basis for G4 claim-bearing execution.

Recommended control: after the Neural Geometry and Systems Resonance changes
are reviewed and merged, reproduce the G3R conformance run from clean commits
before opening any G4 primary split.

### P2 — The pinned model revision is not a byte-level model attestation

G3R records the Hugging Face model ID and immutable revision and requires a
local snapshot for offline execution. It does not currently record or verify a
complete digest manifest for the cached configuration, tokenizer, and model
weight files. Producer and replay validators load the same local snapshot, so
exact replay establishes internal execution consistency but cannot by itself
detect a locally altered snapshot that remains under the pinned cache path.

Recommended control: before G4, add a versioned model-snapshot attestation that
verifies the complete resolved file set against trusted content digests. Treat
this as a new protocol/gate version rather than silently changing completed
G3R v0.1.

### P2 — Metric semantics and scale remain open scientific dependencies

G3R maps the G2 family names to the existing canonical-v0 adapter components
only to make the ordered interface executable. It does not validate formal-v1
metric semantics, domain relevance, topology, behavior, mechanism, or safety.
The run also measures one model, two groups, two queries, one device, and one
resource profile. It supplies no model-size scaling, transfer, physical
similarity, or allometric evidence.

Recommended control: G4 must freeze the shortcut family and real cost formulas.
Later scaling work must declare size and response variables, measure runtime,
memory, and storage across held-out sizes, compare non-power-law alternatives,
and replicate across at least two system families before using allometric
language.

### P2 — Structural local state is stale and easy to contaminate

The local Structural Observability `main` is zero commits ahead and six behind
`origin/main`, with untracked harness configuration, Markdown, ZIP, and
extracted-package content. Its `.gitignore` is oriented to document byproducts
and does not exclude local ZIP/package imports. The remote history also contains
several large tracked PDFs, images, archives, and notebooks. A read-only
`git worktree prune --dry-run --verbose` also identified four stale worktree
metadata records whose target directories no longer exist; Systems Resonance
and Neural Geometry reported no prunable worktree metadata.

Impact: an indiscriminate add or update can mix user source material with an
unrelated CI repair, while large binary history increases clone and scanning
cost.

Recommended control: inventory and classify the untracked materials first,
then prune only the four confirmed stale metadata records and do CI hardening
in a clean branch/worktree. Treat existing tracked binaries as a later
repository-storage decision rather than rewriting history during a scientific
change.

## Current repository and CI state

| Repository | Local versus `origin/main` | Working paths | Remote CI state |
| --- | --- | ---: | --- |
| Systems Resonance | `0 ahead / 0 behind` | 14 changed or untracked paths at final validation | No workflow runs; new CI remains local |
| Neural Geometry | HEAD equals `origin/main` on `codex/stage2e-known-geometry-primary-evaluation` | 16 changed or untracked paths, including preserved Stage 2E work | Latest main CI passed at `5ee48fbe` ([run 30701168742](https://github.com/InvariantDynamics/neural-geometry-mitnc/actions/runs/30701168742)) |
| Structural Observability | `0 ahead / 6 behind` | 4 untracked path groups | Document build runs pass; experiment tests are absent from CI |

## Reference validation evidence

- Neural Geometry: the offline `no-model` gate passed 851 tests, prompt-set
  validation, known-geometry preregistration/generator/analysis/calibration and
  primary-evaluator preflight checks, project governance, diff hygiene, and
  documentation scans.
- G3R: producer and independent consumer each passed 14 required checks; both
  groups had zero observed state and ordered-vector replay error at tolerance
  `0.0001`.
- Structural Observability: 72 experiment tests passed from a detached
  `origin/main` worktree with explicit transient dependencies.
- Systems Resonance: `uv sync --locked` completed, all 115 tests passed under
  both Python 3.11.15 and 3.12.13, validation trajectory v0.3 passed and selected
  G4 under both interpreters, the new workflow passed YAML parsing and
  `actionlint` v1.7.7, Gitleaks v8.30.1 found no leaks in the four-commit
  history, and `git diff --check` passed.

## Next bounded actions

1. Review and publish the Neural Geometry and Systems Resonance changes, then
   require the resulting successful CI checks only after they exist remotely.
2. Build Structural Observability's locked experiment CI from a clean current
   worktree, separately from the user's untracked materials.
3. Preregister G4 without executing it. Freeze one small shortcut family,
   direct baseline, actual cost formulas, access-matched null, tolerance,
   coverage floor, untouched split, resource stop conditions, and outcome
   taxonomy.
4. Re-run G3R from clean merged commits immediately before any G4 claim-bearing
   generation.
