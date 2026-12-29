#!/usr/bin/env python3
"""Fail-closed structural checks for the Draft 2.0 Markdown edition."""

from __future__ import annotations

import argparse
import hashlib
import re
from pathlib import Path


EXPECTED_SECTIONS = [
    "## Abstract",
    "## 1. Introduction",
    "## 2. Position within the Existing Research Program",
    "## 3. Scientific Context and Construct Boundaries",
    "## 4. System, Task, Observer Frame, and Structural Pressure",
    "## 5. Friction as Burden, Excess, and Observation",
    "## 6. A Task-Conditioned Resonance Certificate",
    "## 7. Observability, Reducibility, and Navigability",
    "## 8. Horizon and TypedWorld as an Applied Research Architecture",
    "## 9. Implemented Evidence and Theory Revision",
    "## 10. A Falsifiable Research Program",
    "## 11. Discussion and Limitations",
    "## 12. Conclusion",
    "## Appendix A. Notation and Construct Glossary",
    "## Appendix B. Claim Ledger and Evidence Requirements",
    "## Endnotes",
    "## Bibliography",
]

REQUIRED_CLAIM_BOUNDARIES = [
    "exact eight-component",
    "No resonance episode has yet been admitted.",
    "The four replication groups remain sealed.",
    "Explicit one-shot authorization is also absent.",
    "execution preflight found that the merged producer exposes only synthetic entrypoints",
    "The current structural-observability score uniquely prevents clipping-induced false certificates in the double-integrator family. | Nullified at E2 by G6",
    "0.49943623132091625",
    "1.2889467644094368",
    "39.31863005459756",
    "1,824,952,788-byte model snapshot",
    "It does not establish a stable region, transfer, mechanism, scaling, allometry, or resonance.",
]

FORBIDDEN_SOURCE_COMMANDS = [
    r"\input",
    r"\section",
    r"\subsection",
    r"\endnote",
    r"\bibentry",
    r"\caption",
    r"\label",
    r"\eqref",
    r"\ref",
    r"\textbf",
    r"\emph",
    r"\texttt",
    r"\item",
    r"\toprule",
    r"\bottomrule",
    r"\endhead",
    r"\endfoot",
]


def fail(message: str) -> None:
    raise SystemExit(f"FAIL: {message}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("markdown", type=Path)
    parser.add_argument("--delivery-copy", type=Path)
    args = parser.parse_args()

    data = args.markdown.read_bytes()
    text = data.decode("utf-8")
    normalized = re.sub(r"\s+", " ", text)

    if len(data) < 160_000 or len(text.split()) < 20_000:
        fail("document is unexpectedly small")
    for heading in EXPECTED_SECTIONS:
        if text.count(heading) != 1:
            fail(f"missing or duplicated heading: {heading}")
    for claim in REQUIRED_CLAIM_BOUNDARIES:
        if claim not in normalized:
            fail(f"missing claim boundary: {claim}")
    for command in FORBIDDEN_SOURCE_COMMANDS:
        if command in text:
            fail(f"unconverted source command remains: {command}")
    if "mathbb{R}ightarrow" in text:
        fail("a custom macro replacement corrupted Rightarrow")

    definitions = set(re.findall(r"^\[\^note-(\d+)\]:", text, flags=re.MULTILINE))
    references = set(re.findall(r"\[\^note-(\d+)\](?!:)", text))
    expected_notes = {str(index) for index in range(1, 23)}
    if definitions != expected_notes or references != expected_notes:
        fail("the 22 endnote references and definitions do not match")

    anchors = set(re.findall(r'<a id="([^"]+)"></a>', text))
    internal_links = set(re.findall(r"\]\(#([^)]+)\)", text))
    missing_targets = sorted(internal_links - anchors)
    if missing_targets:
        fail(f"internal links lack anchors: {', '.join(missing_targets)}")

    if len(re.findall(r"^\| ---", text, flags=re.MULTILINE)) != 5:
        fail("expected exactly five Markdown tables")
    if len(re.findall(r"^\*\*Table [1-5]\.", text, flags=re.MULTILINE)) != 5:
        fail("table captions are incomplete")
    if text.count("**Hypothesis ") != 7:
        fail("expected seven hypotheses")
    if "#### 5.2.1. Estimating the conditional minimum" not in text:
        fail("subsubsection numbering drifted")

    bibliography = text.split("## Bibliography", 1)[1]
    if len(re.findall(r"^- ", bibliography, flags=re.MULTILINE)) != 31:
        fail("bibliography entry count differs from the source edition")

    if args.delivery_copy and args.delivery_copy.read_bytes() != data:
        fail("delivery copy is not byte-identical to the canonical Markdown")

    digest = hashlib.sha256(data).hexdigest()
    print(f"PASS: {args.markdown.resolve()}")
    print(f"SHA-256: {digest}")
    print(f"Bytes: {len(data)}")
    print(f"Words: {len(text.split())}")
    print("Endnotes: 22; tables: 5; hypotheses: 7; internal links: resolved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
