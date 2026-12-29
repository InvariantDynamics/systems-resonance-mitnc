# Draft 2.0 Validation Record

PDF validation date: 2026-08-02

Markdown validation date: 2026-08-03

## Build

Interpreter:

    python3

Command:

    python3 \
      <latex-compile-script> \
      ./paper/system-resonance-paper-draft-v2/main.tex \
      --compiler tectonic \
      --output-directory ./paper/system-resonance-paper-draft-v2/build

Resolved compiler:

    tectonic

Result: exit 0.

## Final artifacts

PDF:

    ./output/pdf/Toward-a-Theory-of-System-Resonance-Draft-2.0.pdf

PDF SHA-256:

    93e70007ed4919bee359266ac11b0cca5f7073cb4b1a90f3241be551e1cb107b

PDF size and layout:

- 304,876 bytes
- 81 pages
- US Letter, 612 by 792 points
- PDF 1.5

Source archive:

    ./output/source/System-Resonance-Paper-Draft-2.0-Source.zip

Source archive SHA-256:

    2107919dc30defb911b91b2fc7c4b9f3ae8ff2b3e2d0c21fecf1e8c50ac6ad9b

The archive contains 19 source files and excludes the ignored build directory
and this validation record. ZIP integrity passed.

Markdown delivery artifact:

    ./output/markdown/Toward-a-Theory-of-System-Resonance-Draft-2.0.md

Canonical Markdown source artifact:

    ./paper/system-resonance-paper-draft-v2/Toward-a-Theory-of-System-Resonance-Draft-2.0.md

Markdown SHA-256:

    764684a850eafbb1662f234d23f8229fb9fd8252d508787f80c1cf15e8321e6c

Markdown size:

- 165,914 bytes
- 3,534 lines
- 21,105 whitespace-delimited words
- canonical and delivery copies are byte-identical

## Markdown generation and validation

Interpreter:

    /opt/homebrew/bin/python3 (Python 3.14.6)

Commands:

    /opt/homebrew/bin/python3 \
      ./paper/system-resonance-paper-draft-v2/build_markdown.py
    /opt/homebrew/bin/python3 \
      ./paper/system-resonance-paper-draft-v2/build_markdown.py \
      --output ./output/markdown/Toward-a-Theory-of-System-Resonance-Draft-2.0.md
    /opt/homebrew/bin/python3 \
      ./paper/system-resonance-paper-draft-v2/validate_markdown.py \
      ./paper/system-resonance-paper-draft-v2/Toward-a-Theory-of-System-Resonance-Draft-2.0.md \
      --delivery-copy ./output/markdown/Toward-a-Theory-of-System-Resonance-Draft-2.0.md

Result: all commands exited 0.

The validation confirmed 17 top-level manuscript/end-matter headings, 57
numbered equations, five complete tables, seven hypotheses, 22 matched endnote
references and definitions, 31 bibliography entries, and no missing internal
link target. It also rejected unconverted structural LaTeX commands and checked
the G6, G4, G5, replication, resonance, scaling, mechanism, and savings claim
boundaries.

## Content checks

The final PDF was reopened with the bundled pypdf runtime:

- all 81 pages contain extractable text;
- no unresolved double-question-mark references were found;
- Draft 2.0 metadata and title-page text are present;
- the implemented-evidence section is present;
- the G6 nullification is present;
- the exact G4 macro-error value is present; and
- the revised claim ledger is present.

## Visual checks

All 81 pages were rendered with the bundled Poppler pdftoppm executable at 110
DPI. Six contact sheets were inspected for global page flow. The title page,
two-page abstract, revised shortcut-gain equation, eight-component certificate,
implemented-evidence table and prose, claim-ledger tables, endnotes, and
bibliography were additionally inspected at page resolution.

No clipped text, overlapping elements, broken tables, black glyph blocks,
header/footer collisions, or unreadable section transitions were found.

## Scientific checks

- The certificate has exactly eight components.
- Recovery cost remains separate from return probability.
- Task gain is bound to an admissible computational shortcut.
- Historical Duffing and double-integrator work remains instrument evidence,
  not retroactive resonance evidence.
- The G6 unique-observability safety claim remains nullified.
- G4 remains candidate reducibility only, with its outlier and unavailable
  byproduct profile retained.
- G5 remains unexecuted and blocked.
- No replication, resonance episode, transfer, scaling, allometry, mechanism,
  measured savings, or product-readiness claim was introduced.
