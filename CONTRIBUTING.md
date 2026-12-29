# Contributing to Systems Resonance

This repository is distributed under the **MIT + No Capture License (`MITNC-1.1`)** (`SPDX-License-Identifier: LicenseRef-MITNC-1.1`). It is source-available, not OSI open source.

By submitting a pull request or patch you confirm you hold the rights to contribute under `MITNC-1.1`, add no secrets or private data, and are not acting for an Excluded Party as defined in Section 2 of `LICENSE`.

## Local Validation

```sh
uv sync --locked --group dev
uv run --locked --group dev pytest -q \
  --ignore=tests/test_neural_shortcut_trial.py \
  --ignore=tests/test_neural_shortcut_cost_policy.py \
  --ignore=tests/test_neural_shortcut_runner_conformance.py \
  --ignore=tests/test_neural_model_snapshot_attestation.py \
  --ignore=tests/test_neural_atlas_runner_conformance.py \
  --ignore=tests/test_neural_atlas_execution_preflight.py
uv run --locked system-resonance-validate-ladder --ladder protocols/system-resonance-validation-trajectory.v0.7.json
```

The ignored suites require the historical private `neural-geometry` sibling checkout at the exact revisions pinned in the contracts.

## Evidence Discipline

- Preserve claim ceilings (E0–E5) and the fail-closed boundary.
- Never delete or rewrite recorded negative results, invalidated protocols, or consumed one-shot records.
- Do not invoke one-shot authorization flags.

## License

See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
