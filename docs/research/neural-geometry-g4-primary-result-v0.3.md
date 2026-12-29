# Neural Geometry G4 primary result v0.3

Result state: `confirmatory_pass`

Evidence stage: `E2` internally controlled, exact-roster result

Finding: `candidate_reducibility_cold_start_recurring_60`

Replication state: unopened and unauthorized under v0.3

## Decision

Retain the result as a positive but narrow candidate pocket of computational
reducibility. Continue only through a new frozen protocol. Do not rerun v0.3,
refit on the six primary groups, infer the unavailable byproduct profile, admit
a resonance episode, or claim transfer, scaling, allometry, or mechanism.

The candidate passed exactly the preregistered five-of-six coverage minimum.
Its macro error was only `0.00056376867908375` below the `0.5` threshold, and
one primary group had RMSE `1.2889467644094368`. Its advantage over the
strongest control, unchanged layer-12 persistence, was approximately nine
percent. Those facts make the positive result worth preserving and worth
challenging; they do not justify broad language.

## Frozen question and boundary

Protocol v0.3 asked whether one affine-ridge map could predict the ordered
layer-24 vector `[PS, SO, LGD, PSE]` from the corresponding layer-12 vector on
untouched Pythia 410M prompt groups while beating frozen controls and producing
positive fully burdened shortcut gain at 60 recurring queries.

The bound surface was:

- model: `EleutherAI/pythia-410m-deduped`;
- model revision: `c4fc8d586d62df497f1f9b69d66d3ca419992d3e`;
- model byte roster: 8 files and `1,824,952,788` bytes;
- producer: Neural Geometry commit
  `9339a31c012e8f34692290c00570efdaf54591c5`;
- consumer implementation: Systems Resonance commit
  `f423a90fc45bfdac283ed91c1fd947bc885e900e`;
- execution binding: Systems Resonance commit
  `47e1db8cf30d602d798e6679ea3b4c06c105a0fa`;
- roster: 34 hash-bound prompt groups;
- generated roles: 15 training, 9 calibration, and 6 primary groups;
- unopened roles: 4 replication groups;
- shortcut family: one 4-to-4 affine ridge with penalties
  `[1e-6, 1e-4, 1e-2, 1, 100]`;
- selection: training-only normalization, calibration-only penalty selection,
  and no primary refit;
- target-permutation seed: `73021`;
- primary gate: macro normalized RMSE at most `0.5`, at least five of six
  groups within `0.5`, direct replay within `1e-4`, and superiority to the
  training-mean and target-permutation controls;
- resource gate: positive fully burdened FLOP gain at 60 recurring queries;
- byproduct gate: unavailable because the 24 training and calibration targets
  were generated for G4 rather than independently upstream.

The protocol SHA-256 was
`dc720be716118976558c59f0ef6100f524759f51a2ed9bcbe12179d3421c7c32`.
The authorization was consumed when the attempt receipt was written before the
first model-load attempt at `2026-08-01T23:49:06.916789Z`.

## Primary result

| Measure | Frozen gate or comparison | Observed result | Disposition |
| --- | ---: | ---: | --- |
| Candidate macro error | `<= 0.5` | `0.49943623132091625` | Pass, narrow margin |
| Groups within tolerance | `>= 5 of 6` | `5 of 6` | Pass at minimum coverage |
| Maximum primary-group RMSE | Continuous finding | `1.2889467644094368` | Material outlier retained |
| Selected ridge penalty | Calibration only | `1.0` | Selection frozen before primary |
| Direct replay max absolute error | `<= 0.0001` | `0.0` | Pass |
| Layer-12 persistence error | Candidate must be lower | `0.5488824054621864` | Candidate better |
| Training-mean error | Candidate must be lower | `0.7967564131105913` | Candidate better |
| Flat-feature ablation error | Attribution comparison | `0.7959706559883136` | Geometry features matter here |
| Target-permutation error | Candidate must be lower | `0.8117945180916429` | Candidate better |

The six primary group RMSE values, in the frozen evaluation order, were:

```text
0.4159858169084419
0.19241579889881727
0.4041146080170147
0.34978686845465573
1.2889467644094368
0.3453675312371312
```

The result supports a useful prediction under this exact frame. It does not
show that each metric is independently predicted equally well, that every
prompt family belongs to the same pocket, or that a more complex shortcut is
needed for the outlier. Those are follow-up questions, not post hoc repairs to
this result.

## Cost result

The fully burdened 60-query profile passed:

| Cost measure | Observed value |
| --- | ---: |
| Baseline FLOP estimate | `5,378,195,496,960` |
| Shortcut FLOP estimate | `3,524,388,480,078.6665` |
| Log shortcut gain | `0.4226459680384159` |
| Baseline-to-shortcut ratio | `1.5259939496908002` |
| Implied fractional FLOP reduction | `0.34468940705654705` |
| Break-even query count | `39.31863005459756` |

This is deterministic FLOP accounting under the frozen estimator. It is not a
wall-clock, energy, financial, memory, or carbon result. Runtime, memory, I/O,
and storage were explicitly not blended into the FLOP scalar. The conditional
six-query upstream-byproduct profile was reported as unavailable, with no gain
or break-even value. It must remain unavailable for this execution.

The protocol's `shortcut_gain` is the natural logarithm of the
baseline-to-shortcut ratio, not a percentage. Under the same estimates, the
corresponding fractional FLOP reduction is approximately `34.47%`.

## SRE execution record

The run used CPython `3.12.13` on macOS `26.5.2` build `25F84`, arm64, an
Apple M5 Max with `38,654,705,664` bytes of physical memory, CPU execution, and
native model `float32` precision. The model-producing Neural Geometry
environment used:

```text
uv 0.12.0
numpy 2.4.5
torch 2.12.0
transformers 5.8.1
huggingface_hub 1.15.0
tokenizers 0.22.2
```

The independently replaying Systems Resonance environment resolved NumPy
`2.5.1` on Python `3.12.13` and used Hugging Face verifier `1.14.0`. A fresh
checkout at the result-reference commit independently reproduced the stored
analysis and cost result under that consumer lock. Producer and consumer
versions are kept separate rather than presented as one environment.

The Systems Resonance and Neural Geometry `uv.lock` SHA-256 values at the
execution commits were, respectively:

```text
2319786933a8a2d516c6f8744e6ae1c15a8ef39d813513d256edc240a404dafd
1ae6b2fd25f78a25176fc5bb799153cd74e2f80f103807ebcea5a3b82d067bd7
```

The completed run generated 30 group records, opened zero replication groups,
and persisted no raw prompt text, logits, or hidden states. Phase timings were:

| Phase | Seconds |
| --- | ---: |
| Model load | `2.8248130419960944` |
| Record generation | `38.78638412599685` |
| Direct replay | `17.144690328961588` |
| Shortcut and primary analysis | `0.026092249994690064` |

Peak RSS was `2,072,412,160` bytes. The post-run SRE check reported only
`0.25 MB` swap in use. All 13 package checks passed, the package was atomically
published, and the independent consumer recomputed the analysis and cost
result without model load.

## Durable artifact set

The complete small package and its prerequisites are committed under
`artifacts/reference/`; the model cache is not.

| Artifact | Git path | SHA-256 |
| --- | --- | --- |
| Primary package manifest | `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/package/package_manifest.json` | `fcc45a54aa752560c378599731200868c9c5a2dc3e6d10a2476f79f0f6b9b179` |
| Execution preflight receipt | `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/receipts/execution-preflight.json` | `87fb9c4222df0a08b3a51903bc9dba63a0be91acb1271f052db7f1e30573bac0` |
| One-shot attempt receipt | `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/receipts/one-shot-attempt.json` | `76d9d95d77fffa981a820cd3d05c8f8a13b10a6d215b58e0af86e877343d8148` |
| Independent consumer receipt | `artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/receipts/consumer-validation.json` | `a2ae31326b767690df43f63755d0b846ebefe9ffe76d46e0c0cf4d4af655930d` |
| Model-attestation package manifest | `artifacts/reference/neural-geometry-pythia410m-model-snapshot-attestation-package.v0.1/package_manifest.json` | `050468e3d0b578546ab4b6d76ea4592a6b99391f8e57c3f1e643386d50ff8fcc` |
| Runner-conformance package manifest | `artifacts/reference/neural-geometry-pythia410m-g4-runner-conformance-package.v0.1/package_manifest.json` | `3d4ac88660d8ffaadf761a8b760d449a925833f25f9f734ba691b5572e578114` |

The primary package contains its pre-model-load split lock, all 30 derived
group records, full continuous candidate and control results, component cost
ledger, conformance checks, provenance, telemetry, and the package manifest
written last. The records contain prompt identifiers and derived vectors but
not prompt text or raw model states.

## Audit replay from Git

Audit replay validates the retained result without model loading and without
consuming another scientific authorization:

From a checkout containing this committed reference artifact, run:

```bash
uv sync --locked
uv run --locked system-resonance-neural-g4-execution validate \
  --protocol protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.3.json \
  --package-dir artifacts/reference/neural-geometry-pythia410m-g4-primary.v0.3/package \
  --git-reference \
  --output /outside-git/pythia410m-g4-primary-v0.3-audit-validation.json
```

The package remains bound to execution-binding commit `47e1db8`, the unchanged
v0.3 protocol hash, and consumer implementation commit `f423a90`. The explicit
`--git-reference` mode skips only the original filesystem-mtime ordering check,
which Git cannot preserve. It still requires the exact closed file set, every
manifest hash and size, the atomic-publication record, split and roster locks,
all 30 records, every control, and full independent numerical and cost replay.
The numerical replay requires exact structure, categories, booleans, and
integers and permits only `1e-12` relative or absolute floating-point roundoff
across BLAS backends. This portability tolerance is more than eight orders of
magnitude smaller than the candidate's distance below the frozen `0.5`
threshold and cannot change a discrete gate disposition.

The model bytes can be recovered independently from the frozen Hub revision:

```bash
hf download EleutherAI/pythia-410m-deduped \
  --revision c4fc8d586d62df497f1f9b69d66d3ca419992d3e \
  --cache-dir /path/to/huggingface/hub

uv run --locked system-resonance-validate-neural-model-snapshot-attestation \
  --contract protocols/neural-geometry-pythia410m-model-snapshot-attestation.v0.1.json \
  --cache-root /path/to/huggingface/hub \
  --package-dir artifacts/reference/neural-geometry-pythia410m-model-snapshot-attestation-package.v0.1 \
  --git-reference
```

That check requires exactly the eight attested files and rejects missing,
extra, redirected, or byte-drifted cache content.

## Exact historical execution commands

The execution used clean detached worktrees because the ordinary Neural
Geometry checkout contained unrelated uncommitted work. Dependency setup was
completed before the authorization boundary.

```bash
# Systems Resonance preflight; no model load.
uv run --locked system-resonance-neural-g4-execution preflight \
  --protocol protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.3.json \
  --producer-repo-root /tmp/g4-neural-clean.pSd3kw \
  --consumer-repo-root /tmp/g4-systems-clean.mXRaox \
  --attestation-package $NG_LAB_ROOT/system-resonance/g4/2026-08-01-pythia410m-model-snapshot-attestation-v0.1-rerun1 \
  --runner-conformance-package $NG_LAB_ROOT/system-resonance/g4/2026-08-01-pythia410m-g4-runner-conformance-v0.1-merged \
  --cache-root $NG_LAB_ROOT/cache/huggingface/hub \
  --output $NG_LAB_ROOT/system-resonance/g4/2026-08-01-pythia410m-g4-primary-v0.3-preflight.json

# Neural Geometry one-shot execution; authorization consumed before model load.
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 \
WANDB_MODE=offline TOKENIZERS_PARALLELISM=false PYTHONHASHSEED=0 \
uv run --locked ng-run-system-resonance-g4-primary \
  --repo-root /tmp/g4-neural-clean.pSd3kw \
  --consumer-repo-root /tmp/g4-systems-clean.mXRaox \
  --protocol /tmp/g4-systems-clean.mXRaox/protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.3.json \
  --preflight $NG_LAB_ROOT/system-resonance/g4/2026-08-01-pythia410m-g4-primary-v0.3-preflight.json \
  --attestation-package $NG_LAB_ROOT/system-resonance/g4/2026-08-01-pythia410m-model-snapshot-attestation-v0.1-rerun1 \
  --hf-hub-cache $NG_LAB_ROOT/cache/huggingface/hub \
  --output-dir $NG_LAB_ROOT/system-resonance/g4/2026-08-01-pythia410m-g4-primary-v0.3

# Independent consumer validation; no model load.
uv run --locked system-resonance-neural-g4-execution validate \
  --protocol protocols/neural-geometry-pythia410m-affine-ridge-shortcut-trial.v0.3.json \
  --package-dir $NG_LAB_ROOT/system-resonance/g4/2026-08-01-pythia410m-g4-primary-v0.3 \
  --output $NG_LAB_ROOT/system-resonance/g4/2026-08-01-pythia410m-g4-primary-v0.3-consumer-validation.json
```

## Scientific replication boundary

The retained files make the result auditable and the procedure reproducible;
they do not authorize another v0.3 model-load attempt. Protocol v0.3 is spent.
A scientific reproduction or the opening of the four frozen replication groups
requires a new protocol identifier, new one-shot run identifier, new clean
output paths, re-bound current commits, a reviewed model-attestation receipt,
and explicit authorization.

The new protocol must preserve, before any new held-out access:

- the 4-to-4 affine-ridge family and five-penalty grid;
- training-only normalization and calibration-only selection;
- the `0.5` tolerance and declared coverage rule;
- direct replay, training mean, target permutation, layer-12 persistence, and
  flat-feature controls;
- continuous per-group reporting, including failures and outliers;
- separate, non-blended cost profiles;
- the unavailable status of any profile lacking independent lineage; and
- the prohibition on transfer, resonance, scale, or allometry claims from a
  single exact-roster result.

Replication failure would narrow or close generalization from this candidate;
it would not retroactively change the recorded v0.3 measurements. Replication
success would strengthen stability for this bounded query, not establish a
resonance episode.
