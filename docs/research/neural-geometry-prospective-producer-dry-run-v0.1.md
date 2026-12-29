# Neural Geometry Prospective Producer Dry Run v0.1

## Goal and decision boundary

G3R repairs the producer defects exposed by the G3 retrospective audit without
opening a shortcut search. Its sole decision is whether Neural Geometry can
produce a complete, replayable, leakage-separated package for the frozen
layer-12-to-layer-24 query. A pass establishes an E1 instrument. A failure
preserves the individual schema, linkage, replay, cost, provenance, and
operational findings and routes them back to G3R repair.

G3R does not estimate whether a shortcut exists. It does not generate future
training, calibration, primary, or replication groups. It does not establish
that the metric vector is scientifically valid, that Pythia contains a pocket
of reducibility, that the full system is resonant, or that any behavior scales.

## Why the producer is being repaired prospectively

The historical Pythia 410M payload retained useful layer-12 and layer-24
structure but lacked thirteen linkages and controls required for a fair
comparison. Retrofitting guessed semantics into those artifacts would make the
experiment look more complete while weakening it. G3R instead uses two fresh
schema probes that are permanently excluded from every later split:

- `g3r_schema_dry_run__weekdays_v0`, a positive schema probe; and
- `g3r_schema_dry_run__weekdays_shuffled_labels_v0`, a shuffled-label schema
  probe.

The frozen G2 split algorithm is executed and recorded before the model is
loaded, but each computed role is overridden by an immutable
`permanently_excluded_g3r_schema_probe` disposition. This tests the assignment
plumbing without consuming a future group.

## ML and AI engineering observer frame

The ML observer asks whether the measured objects and access boundaries are
well defined. G3R therefore emits three one-to-one record families keyed by the
same stable group ID:

1. Observer records expose layer-12 cluster states, attention masks, position
   IDs, row-to-prompt identity, and fixed model configuration.
2. Target records expose an independently generated ordered layer-24 vector.
   They are produced by the full model forward path before replay begins and
   are never available to the shortcut boundary.
3. Baseline-private records preserve full-sequence layer-12 residual state,
   the independently generated layer-24 target state, masks, positions, and the
   pinned blocks 13 through 24. These tensors exist only to reproduce and audit
   the direct baseline.

G2 named four target families but did not bind the names to concrete output
fields. G3R closes that instrumentation gap explicitly, without pretending to
close scientific metric validation. For this dry run only, the vector maps the
existing model-facing Canonical SNO Metrics v0 adapter as:

| Ordered family | Implemented component |
| --- | --- |
| projection shadow | `PS` |
| structural observability | `SO` |
| local geometry distortion | `LGD` |
| observer metric error | `PSE` |

This mapping makes the software interface testable. It remains an adapter-level
proxy and cannot support formal-v1, topology, domain, behavior, mechanism, or
safety claims. Any future change to these semantics requires a new protocol
version before G4.

## SRE observer frame

The SRE observer asks whether the experiment can be operated, diagnosed,
repeated, and failed safely. The package therefore adds controls that were not
visible from an ML-only frame:

- generation occurs in a unique staging directory and publishes by atomic
  rename only after prepublication validation;
- an existing output directory is never overwritten;
- `package_manifest.json` is written last and binds the exact file set, sizes,
  and SHA-256 digests;
- symlinks, extra files, missing files, and hash drift fail closed;
- provenance records the origin commit, remote, runtime versions, lockfile,
  hardware, exact producer-source hashes, and a digest of the worktree state;
- a dirty worktree remains a visible warning and is accepted only when the
  source files and status are hash-bound;
- phase timings, peak resident memory, device, precision, group count, and
  query count are recorded without prompts or raw model outputs;
- the producer validator independently reloads the pinned local model and
  replays the stored layer-12 state; and
- the Systems Resonance consumer independently checks the package, producer
  validation report, current source hashes, current worktree digest, and
  observer-to-target privacy boundary.

These checks distinguish three outcomes: invalid execution (`1`), valid
execution with a failed scientific or conformance gate (`2`), and a passing E1
instrument gate (`0`). Warnings do not erase useful findings and do not become
hard failures unless they make the package irreproducible or leak target data.

## Cost accounting boundary

The dry run records component-level FLOP estimates for baseline execution,
baseline verification, and observer-frame construction. Shortcut training,
inference, and verification are explicitly zero because G3R forbids a
shortcut; each zero carries a reason rather than masquerading as a free path.
G4 must freeze the selected shortcut family and replace those zeros with actual
formulas before any cost ratio or shortcut gain can be interpreted.

This design tests that cost records can be linked and amortized without
pretending that the future comparison has already been priced. Wall-clock
timings remain operational diagnostics, not a claim-bearing cost unit.

## Reference execution result

The final fresh run completed on 2026-08-01 with package ID
`g3r_dry_run_767e51780e4b405a85acc5e9c2140a80`. The Neural Geometry producer
validator and the independent Systems Resonance consumer each passed all 14
required checks over two permanently excluded groups. Independent reload and
replay observed zero maximum absolute error for both the layer-24 state and the
ordered metric vector in both groups, against the frozen absolute tolerance of
`0.0001`.

The run used the pinned `EleutherAI/pythia-410m-deduped` revision on CPU. It
recorded 1,327,480,832 bytes peak resident memory, two groups, two queries, and
separate timings for split lock, model load, full forward, replay, contract
validation, artifact writing, and package validation. These resource values
describe this workstation run only; they are not a computational scaling or
allometric result.

Two implementation failures were useful findings rather than discarded noise:

- prepublication validation rejected a target-layer field exposed in the
  observer metadata, so the field was removed rather than the detector being
  weakened; and
- independent reload exposed a persisted-versus-native tensor dtype mismatch,
  so replay storage was changed to preserve the model-native private state; and
- the SRE sweep found that internal package symlinks were detected only after
  some content reads, so both validators were changed to reject them before
  opening package content and to publish validation reports atomically.

The final package remained outside Git. The reviewed reference receipt stores
its package, manifest, producer-validation, consumer-validation, source-state,
and protocol hashes in
`artifacts/reference/neural-geometry-pythia410m-g3r-dry-run.v0.1.json`. The
producer worktree was dirty because it contained this implementation and other
preserved in-progress work; that condition is an explicit warning, and the run
is accepted only because ten transitive producer inputs and the complete Git
status were hash-bound and independently rechecked.

One provenance limitation remains: the local Hugging Face snapshot is pinned by
model ID and revision but is not bound by a complete byte-level digest manifest
for its resolved configuration, tokenizer, and weights. The producer and replay
validator load the same snapshot, so zero replay error proves internal execution
consistency, not independent authenticity of every cached model byte. G4 must
add that attestation through a new versioned gate rather than changing the
completed G3R v0.1 protocol retrospectively.

## Interpretation policy

A passing G3R result means:

- the cross-repository producer and consumer contracts agree;
- observer, target, and replay-private records link exactly;
- the direct replay reproduces the independently generated target within the
  frozen tolerance;
- the observer boundary excludes target and future-statistic fields; and
- the package is reproducible enough to plan G4.

It does not mean that G4 should be large. The next decision remains the
smallest preregistered shortcut trial capable of returning a useful positive,
negative, null, component-level, or cost-only finding. A no-shortcut result
does not imply global irreducibility, and a shortcut result does not imply a
resonance episode until a positive reducibility record is immutably bound to a
passing eight-component certificate.

## Validation and rollback

The Neural Geometry producer commands live in that repository's
`docs/validation.md`. The Systems Resonance consumer command is:

```bash
uv run --locked system-resonance-validate-neural-dry-run \
  --protocol protocols/neural-geometry-pythia410m-prospective-dry-run.v0.1.json \
  --package-dir /outside-git/pythia410m-g3r \
  --producer-validation /outside-git/pythia410m-g3r-producer-validation.json \
  --producer-repo-root ../neural-geometry \
  --output /outside-git/pythia410m-g3r-consumer-validation.json
```

Rollback is additive: retain the failed package and report, correct the
producer or protocol under a new version when semantics or gates change, and
remove only the new entry points and G3R stage wiring if the instrument is
abandoned. Historical G2 and G3 artifacts remain unchanged.
