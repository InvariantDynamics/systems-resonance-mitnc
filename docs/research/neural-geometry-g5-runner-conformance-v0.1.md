# G5 localization runner conformance v0.1

## Decision

The source-bound producer and independent Systems Resonance consumer pass the
synthetic G5 localization runner gate. This resolves the software-conformance
blocker locally. It does not authorize a Pythia load or a G5 localization
measurement. A new source-bound execution protocol, a clean merged consumer
commit, and explicit one-shot authorization remain required.

## Boundary

This is E1 instrument evidence. The measured object is a deterministic package
of 270 synthetic four-vector records: nine predeclared layer/observer cells by
the 30 already opened G4 groups. The package contains no prompt text, logits,
hidden states, model outputs, model cache paths, or lab data. All four G4
replication groups remain sealed.

The contract binds Neural Geometry revision
`040047afc31911fddb907de8cc4bb1d3844b4e7b`, which is merged into
`origin/main`, plus SHA-256 hashes for the G5 runner, its three local helper
surfaces, `pyproject.toml`, and `uv.lock`. The consumer validates those files
from the immutable Git revision rather than importing producer code.

The historical v0.2 capability audit remains unchanged. It correctly records
what was missing when that design was frozen. This additive contract records
that the producer implementation now exists and can be independently tested.

## Independent replay

The consumer reconstructs rather than trusts:

- the exact nine-cell and 30-group roster;
- all 270 deterministic input, target, replay, flat-control, and cost records;
- the generic layer-interval and terminal-layer-normalization self-test
  expectations;
- the final-token and penultimate-token observer self-test expectations;
- the unchanged G4 affine map and normalizers;
- candidate, persistence, frozen-training-mean, permutation, and flat-feature
  errors for each cell;
- every cell classification and continuous group/component error;
- the fully burdened recurring-60 cell-specific FLOP profile; and
- all 13 producer conformance checks.

The reference fixture intentionally produces seven synthetic
`candidate_fixed_map_neighbor` classifications and two synthetic
`no_observed_fixed_map_neighbor` classifications. That mixture exercises
positive and retained-negative reporting paths. It says nothing about Pythia,
the real G5 cells, reducibility transfer, or resonance.

## Package and SRE controls

The reviewed reference package contains exactly seven files totaling 657,241
bytes. The producer staged it atomically outside Git, rejected overwrites,
wrote an attempt receipt outside the package, hashed every artifact, and wrote
the manifest last. The committed copy is validated with `--git-reference`
because Git does not preserve original file modification times.

The consumer rejects:

- missing, extra, or symlinked package paths;
- hash or size drift;
- a changed source revision or transitive helper hash;
- rehashed fixture, result, cost, check, or provenance tampering;
- non-finite or dimensionally invalid values;
- any replication record or raw-neural payload marker;
- blended cost profiles or synthetic allometry claims; and
- any model, measurement, replication, atlas, resonance, or product
  authorization.

Cross-repository CI uses a full-history, credential-nonpersistent checkout of
the private Neural Geometry sibling so immutable source revisions remain
available after its `main` branch advances. The exact cross-repository tests
remain conditional on the scoped read token; CI reports the skipped boundary
when that secret is unavailable.

## Validation result

The producer ran under CPython 3.12.13 with NumPy 2.4.5, Torch 2.12.0, and no
model load. The independent consumer ran under CPython 3.12.13 with NumPy
2.5.1 and reproduced the package across the version boundary.

| Check | Result |
| --- | ---: |
| Producer checks | `13/13` |
| Independent consumer checks | `15/15` |
| Cells | `9` |
| Synthetic records | `270` |
| Model loaded | `false` |
| Scientific gate evaluated | `false` |
| Replication opened | `false` |
| G5 execution authorized | `false` |

Contract SHA-256:
`a20cf2431a16f479a9164e6ecac255ef863c78084108d35f589e0486f44f32fc`.

Schema SHA-256:
`f3a3f955662a07e4115a447e3a326dbf4f27e6593893e60fb30b3df4eeb6c3b4`.

Reference manifest SHA-256:
`b0851d125f85d30db740a7138fa7eb0635176203c1b557f75078d90354c3026d`.

The machine-readable reference receipt is
`artifacts/reference/neural-geometry-pythia410m-g5-runner-conformance.v0.1.json`;
it records the producer and consumer environments, package identity, attempt
receipt hash, commands, and false authorization flags.

The exact independent validation command is:

```bash
uv run --locked system-resonance-validate-neural-atlas-runner-conformance \
  --contract protocols/neural-geometry-pythia410m-g5-runner-conformance.v0.1.json \
  --producer-repo-root ../neural-geometry \
  --package-dir artifacts/reference/neural-geometry-pythia410m-g5-runner-conformance-package.v0.1 \
  --git-reference
```

## Stop condition and next gate

Stop here before model loading. The next possible slice is a new G5 execution
protocol that binds the merged producer and consumer revisions, the model
snapshot, this conformance package, one run identifier, and explicit one-shot
authorization. That decision remains separate. This conformance result does
not test fresh-prompt transfer, parameter-count scaling, empirical scaling,
allometry, mechanism, operational savings, atlas admission, or resonance.
