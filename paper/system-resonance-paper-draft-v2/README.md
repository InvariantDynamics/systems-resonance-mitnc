# Toward a Theory of System Resonance - Draft 2.0

This directory contains the LaTeX source for:

> Zachary C. Nickens, “Toward a Theory of System Resonance: Structural
> Pressure, Friction, Reducibility, and Bounded Resonance Episodes,” Draft 2.0,
> August 2, 2026.

## Research status

Draft 2.0 combines E0 theory, E1 executable contracts, and bounded E2 internal
results. It reports instrument calibration, preserved failed gates, a
measurement-semantics nullification, and one exact-roster neural candidate
pocket of computational reducibility. It does not report a qualified resonance
episode, external domain validation, independent replication, mechanism,
scaling, allometry, or product readiness.

The four frozen G4 replication groups remain sealed. G5 scientific execution is
blocked by the absence of a merged model-running producer entrypoint and
explicit one-shot authorization.

The complete scholarly Markdown edition is
[Toward-a-Theory-of-System-Resonance-Draft-2.0.md](Toward-a-Theory-of-System-Resonance-Draft-2.0.md).
It preserves the numbered sections and equations, five tables, the figure,
definitions and hypotheses, all 22 endnotes, the claim ledger, and the
bibliography. A byte-identical delivery copy is under `output/markdown/`.

## Version history

- Draft 1.0 - July 29, 2026: initial formal theory and staged research program.
- Draft 1.5 - July 29, 2026: estimator-bounded extrinsic friction,
  non-additive burden comparison, adaptive horizons, expanded notation, and a
  stricter claim ledger.
- Draft 2.0 - August 2, 2026: reducibility-first admission, exact
  eight-component certificate semantics, implemented evidence section,
  nullified unique-observability safety claim, G4 candidate reducibility
  result, and the blocked G5 boundary.

The Draft 1.5 PDF and source package remain immutable predecessors. See
../README.md for their hashes and the import lineage.

## Build

The manuscript uses Chicago-style endnotes and a manually maintained
bibliography, so it does not require BibTeX or Biber. Compile with the bundled
Tectonic wrapper:

    python3 \
      <latex-compile-script> \
      /absolute/path/to/main.tex \
      --compiler tectonic \
      --output-directory /absolute/path/to/build

The reviewed delivery PDF is copied to
../../../output/pdf/Toward-a-Theory-of-System-Resonance-Draft-2.0.pdf after
compilation and visual QA.

## Markdown build

Regenerate the canonical Markdown edition with the system Python interpreter:

    python3 build_markdown.py

Generate the delivery copy and validate both artifacts with:

    python3 build_markdown.py \
      --output ../../../output/markdown/Toward-a-Theory-of-System-Resonance-Draft-2.0.md
    python3 validate_markdown.py \
      Toward-a-Theory-of-System-Resonance-Draft-2.0.md \
      --delivery-copy ../../../output/markdown/Toward-a-Theory-of-System-Resonance-Draft-2.0.md

The LaTeX files remain the typesetting source of record. The dependency-free
converter makes the Markdown edition reproducible and fails if equation
numbering drifts from a labeled source equation. The validator checks document
completeness, endnotes, tables, hypotheses, internal links, bibliography count,
and the result's scientific claim boundaries.
