#!/usr/bin/env python3
"""Build the complete scholarly Markdown edition of System Resonance Draft 2.0.

The LaTeX files remain the typesetting source of record. This converter is
deliberately repository-local and dependency-free so the Markdown edition can
be regenerated without silently dropping endnotes, tables, equations, claim
qualifiers, or evidence-stage boundaries.
"""

from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field
from pathlib import Path


TITLE = "Toward a Theory of System Resonance"
SUBTITLE = (
    "Structural Pressure, Friction, Reducibility, and Bounded Resonance Episodes"
)

SOURCE_ORDER = [
    "sections/00_abstract.tex",
    "sections/01_introduction.tex",
    "sections/02_research_lineage.tex",
    "sections/03_scientific_context.tex",
    "sections/04_system_model.tex",
    "sections/05_friction.tex",
    "sections/06_resonance.tex",
    "sections/07_observability_reducibility.tex",
    "sections/08_horizon_architecture.tex",
    "sections/09_evidence_update.tex",
    "sections/09_research_program.tex",
    "sections/10_discussion.tex",
    "sections/11_conclusion.tex",
    "appendices/appendix_a_notation.tex",
    "appendices/appendix_b_claims.tex",
]


def balanced_argument(text: str, open_at: int) -> tuple[str, int]:
    """Return braced content and the index immediately after its closing brace."""
    if open_at >= len(text) or text[open_at] != "{":
        raise ValueError(f"expected '{{' at offset {open_at}")
    depth = 0
    for index in range(open_at, len(text)):
        char = text[index]
        if char == "{" and (index == 0 or text[index - 1] != "\\"):
            depth += 1
        elif char == "}" and (index == 0 or text[index - 1] != "\\"):
            depth -= 1
            if depth == 0:
                return text[open_at + 1 : index], index + 1
    raise ValueError(f"unclosed braced argument at offset {open_at}")


def replace_one_arg(text: str, command: str, transform) -> str:
    needle = f"\\{command}{{"
    while True:
        start = text.find(needle)
        if start < 0:
            return text
        open_at = start + len(needle) - 1
        content, end = balanced_argument(text, open_at)
        text = text[:start] + transform(content) + text[end:]


def replace_two_arg(text: str, command: str, transform) -> str:
    needle = f"\\{command}{{"
    while True:
        start = text.find(needle)
        if start < 0:
            return text
        first, after_first = balanced_argument(text, start + len(needle) - 1)
        cursor = after_first
        while cursor < len(text) and text[cursor].isspace():
            cursor += 1
        if cursor >= len(text) or text[cursor] != "{":
            return text
        second, end = balanced_argument(text, cursor)
        text = text[:start] + transform(first, second) + text[end:]


def remove_comments(text: str) -> str:
    lines = []
    for line in text.splitlines():
        match = re.search(r"(?<!\\)%", line)
        lines.append(line[: match.start()] if match else line)
    return "\n".join(lines)


def anchor_id(label: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", label.lower().replace(":", "-")).strip("-")


def slug(text: str) -> str:
    value = re.sub(r"\\[A-Za-z]+", "", text)
    value = re.sub(r"[^A-Za-z0-9]+", "-", value).strip("-").lower()
    return value


def iter_environments(text: str, name: str):
    begin = f"\\begin{{{name}}}"
    end = f"\\end{{{name}}}"
    cursor = 0
    while True:
        start = text.find(begin, cursor)
        if start < 0:
            return
        finish = text.find(end, start + len(begin))
        if finish < 0:
            raise ValueError(f"unclosed {name} environment")
        yield start, finish + len(end), text[start + len(begin) : finish]
        cursor = finish + len(end)


def equation_rows(body: str, environment: str) -> list[str]:
    if environment == "equation":
        return [body]
    return re.split(r"\\\\(?:\[[^]]*\])?", body)


@dataclass
class Metadata:
    labels: dict[str, str] = field(default_factory=dict)
    equation_numbers: dict[str, int] = field(default_factory=dict)
    table_numbers: dict[str, int] = field(default_factory=dict)
    figure_numbers: dict[str, int] = field(default_factory=dict)
    sections: list[tuple[str, str, str]] = field(default_factory=list)


def collect_metadata(sources: list[tuple[str, str]]) -> Metadata:
    metadata = Metadata()
    section_number = 0
    appendix_number = 0
    equation_number = 0
    table_number = 0
    figure_number = 0

    for relative, text in sources:
        appendix = relative.startswith("appendices/")
        heading_match = re.search(r"\\section(\*)?\{([^{}]+)\}", text)
        if heading_match:
            starred, heading = heading_match.groups()
            if starred:
                display = ""
            elif appendix:
                appendix_number += 1
                display = chr(64 + appendix_number)
            else:
                section_number += 1
                display = str(section_number)
            after = text[heading_match.end() : heading_match.end() + 120]
            label_match = re.search(r"\\label\{([^}]+)\}", after)
            label = label_match.group(1) if label_match else slug(heading)
            metadata.sections.append((display, heading, label))
            if display:
                metadata.labels[label] = display

        events = []
        for environment in ("equation", "align"):
            for start, _end, body in iter_environments(text, environment):
                events.append((start, "equation", environment, body))
        for environment in ("longtable", "table"):
            for start, _end, body in iter_environments(text, environment):
                events.append((start, "table", environment, body))
        for start, _end, body in iter_environments(text, "figure"):
            events.append((start, "figure", "figure", body))

        for _start, kind, environment, body in sorted(events):
            if kind == "equation":
                for row in equation_rows(body, environment):
                    if not row.strip() or "\\nonumber" in row:
                        continue
                    equation_number += 1
                    label_match = re.search(r"\\label\{([^}]+)\}", row)
                    if label_match:
                        label = label_match.group(1)
                        metadata.equation_numbers[label] = equation_number
                        metadata.labels[label] = str(equation_number)
            elif kind == "table":
                table_number += 1
                label_match = re.search(r"\\label\{([^}]+)\}", body)
                if label_match:
                    label = label_match.group(1)
                    metadata.table_numbers[label] = table_number
                    metadata.labels[label] = str(table_number)
            else:
                figure_number += 1
                label_match = re.search(r"\\label\{([^}]+)\}", body)
                if label_match:
                    label = label_match.group(1)
                    metadata.figure_numbers[label] = figure_number
                    metadata.labels[label] = str(figure_number)
    return metadata


@dataclass
class Converter:
    metadata: Metadata
    notes: list[str] = field(default_factory=list)
    definition_counts: dict[str, int] = field(default_factory=dict)
    hypothesis_count: int = 0
    current_section: str = ""
    equation_count: int = 0

    def extract_notes(self, text: str) -> str:
        needle = "\\endnote{"
        while True:
            start = text.find(needle)
            if start < 0:
                return text
            note, end = balanced_argument(text, start + len(needle) - 1)
            self.notes.append(note)
            text = text[:start] + f"[^note-{len(self.notes)}]" + text[end:]

    def replace_references(self, text: str) -> str:
        def eq_reference(match: re.Match[str]) -> str:
            label = match.group(1)
            display = self.metadata.labels.get(label, label)
            return f"[({display})](#{anchor_id(label)})"

        def reference(match: re.Match[str]) -> str:
            label = match.group(1)
            display = self.metadata.labels.get(label, label)
            return f"[{display}](#{anchor_id(label)})"

        text = re.sub(r"\\eqref\{([^}]+)\}", eq_reference, text)
        return re.sub(r"\\ref\{([^}]+)\}", reference, text)

    def convert_inline(self, text: str) -> str:
        text = self.replace_references(text)
        for _ in range(3):
            text = replace_one_arg(text, "textbf", lambda value: f"**{value}**")
            text = replace_one_arg(text, "emph", lambda value: f"*{value}*")
            text = replace_one_arg(text, "term", lambda value: f"*{value}*")
            text = replace_one_arg(
                text, "texttt", lambda value: "`" + value.replace(r"\_", "_") + "`"
            )
            text = replace_one_arg(text, "enquote", lambda value: f"“{value}”")
            text = replace_one_arg(text, "url", lambda value: f"[{value}]({value})")
            text = replace_one_arg(text, "vect", lambda value: rf"\boldsymbol{{{value}}}")

        replacements = {
            r"\Fric": r"\mathcal{F}",
            r"\Res": r"\mathcal{R}",
            r"\Task": r"\mathcal{T}",
            r"\Obs": r"\mathcal{O}",
            r"\SO": r"\mathrm{SO}",
            r"\Prob": r"\mathbb{P}",
            r"\KL": r"D_{\mathrm{KL}}",
            r"\given": r"\,\vert\,",
            r"\E": r"\mathbb{E}",
            r"\A": r"\mathcal{A}",
            r"\X": r"\mathcal{X}",
            r"\R": r"\mathbb{R}",
        }
        for source, target in replacements.items():
            text = re.sub(re.escape(source) + r"(?![A-Za-z])", lambda _match: target, text)

        text = text.replace(r"\(", "$" ).replace(r"\)", "$")
        text = text.replace(r"\[", "$$\n").replace(r"\]", "\n$$")
        text = text.replace("~", " ")
        text = text.replace(r"\%", "%").replace(r"\&", "&")
        text = text.replace("``", "“").replace("''", "”")
        text = text.replace(r'J\"urgen', "Jürgen").replace(r'Birkh\"auser', "Birkhäuser")
        # Preserve Markdown table delimiter rows while translating TeX dashes.
        text = text.replace("| --- ", "| @@MARKDOWN_TABLE_RULE@@ ")
        text = text.replace("---", "—").replace("--", "–")
        text = text.replace("| @@MARKDOWN_TABLE_RULE@@ ", "| --- ")
        return text

    def convert_headings(self, text: str, display: str, heading: str, label: str) -> str:
        heading_pattern = re.compile(r"\\section\*?\{" + re.escape(heading) + r"\}")
        prefix = f"{display}. " if display and not display.isalpha() else ""
        if display.isalpha():
            prefix = f"Appendix {display}. "
        replacement = f'<a id="{anchor_id(label)}"></a>\n\n## {prefix}{self.convert_inline(heading)}\n\n'
        text = heading_pattern.sub(replacement, text, count=1)
        text = re.sub(r"\\label\{" + re.escape(label) + r"\}", "", text, count=1)

        subsection = 0
        subsubsection = 0

        def replace_subheading(match: re.Match[str]) -> str:
            nonlocal subsection, subsubsection
            level, title_source = match.groups()
            title = self.convert_inline(title_source)
            if level == "subsection":
                subsection += 1
                subsubsection = 0
                number = f"{display}.{subsection}" if display else ""
                marks = "###"
            else:
                subsubsection += 1
                number = f"{display}.{subsection}.{subsubsection}" if display else ""
                marks = "####"
            return f"\n\n{marks} {number + '. ' if number else ''}{title}\n\n"

        text = re.sub(
            r"\\(subsection|subsubsection)\*?\{([^{}]+)\}",
            replace_subheading,
            text,
        )
        text = re.sub(
            r"\\paragraph\{([^{}]+)\}",
            lambda match: f"\n\n**{self.convert_inline(match.group(1))}** ",
            text,
        )
        return text

    def convert_equations(self, text: str) -> str:
        events = []
        for environment in ("equation", "align"):
            events.extend(
                (start, end, environment, body)
                for start, end, body in iter_environments(text, environment)
            )
        rendered = []
        cursor = 0
        for start, end, environment, body in sorted(events):
            rendered.append(text[cursor:start])
            label_match = re.search(r"\\label\{([^}]+)\}", body)
            label = label_match.group(1) if label_match else ""
            rows = equation_rows(body, environment)
            numbered_rows = [row for row in rows if row.strip() and "\\nonumber" not in row]
            row_numbers = []
            for _row in numbered_rows:
                self.equation_count += 1
                row_numbers.append(self.equation_count)
            body = re.sub(r"\\label\{[^}]+\}", "", body).strip()
            body = body.replace("\\nonumber", "")
            body = self.convert_inline(body)
            anchor = f'<a id="{anchor_id(label)}"></a>\n\n' if label else ""
            if label and self.metadata.equation_numbers.get(label) != row_numbers[-1]:
                raise ValueError(f"equation-number drift for {label}")

            if environment == "align" and len(numbered_rows) > 1:
                blocks = []
                for row, number in zip(numbered_rows, row_numbers):
                    row = re.sub(r"\\label\{[^}]+\}", "", row)
                    row = self.convert_inline(row.replace("&", "").strip())
                    blocks.append(f"$$\n{row}\n\\tag{{{number}}}\n$$")
                replacement = "\n\n" + anchor + "\n\n".join(blocks) + "\n\n"
            else:
                tag = f"\n\\tag{{{row_numbers[-1]}}}" if row_numbers else ""
                replacement = (
                    f"\n\n{anchor}$$\n\\begin{{aligned}}\n{body}\n"
                    f"\\end{{aligned}}{tag}\n$$\n\n"
                )
            rendered.append(replacement)
            cursor = end
        rendered.append(text[cursor:])
        return "".join(rendered)

    def convert_theorems(self, text: str) -> str:
        pattern = re.compile(r"\\begin\{(definition|proposition|hypothesis)\}(?:\[([^]]+)\])?")
        while True:
            match = pattern.search(text)
            if not match:
                return text
            kind, title = match.groups()
            end_token = f"\\end{{{kind}}}"
            end = text.find(end_token, match.end())
            if end < 0:
                raise ValueError(f"unclosed {kind} environment")
            if kind == "hypothesis":
                self.hypothesis_count += 1
                number = str(self.hypothesis_count)
            else:
                count = self.definition_counts.get(self.current_section, 0) + 1
                self.definition_counts[self.current_section] = count
                number = f"{self.current_section}.{count}"
            label = f"{kind.title()} {number}"
            if title:
                label += f" ({self.convert_inline(title)})"
            replacement = f"\n\n**{label}.**\n\n" + text[match.end() : end].strip() + "\n\n"
            text = text[: match.start()] + replacement + text[end + len(end_token) :]

    def convert_table_block(self, block: str, outer: str) -> str:
        caption_match = re.search(r"\\caption\{", block)
        caption = ""
        if caption_match:
            caption, _ = balanced_argument(block, caption_match.end() - 1)
        label_match = re.search(r"\\label\{([^}]+)\}", block)
        label = label_match.group(1) if label_match else ""

        if "\\endfoot" in block:
            header_source = block.split("\\toprule", 1)[1].split("\\midrule", 1)[0]
            body_source = block.rsplit("\\endfoot", 1)[1]
        else:
            header_source = block.split("\\toprule", 1)[1].split("\\midrule", 1)[0]
            body_source = block.split("\\midrule", 1)[1].split("\\bottomrule", 1)[0]

        def parse_rows(source: str) -> list[list[str]]:
            rows = []
            source = source.replace("\\addlinespace", "")
            for raw_row in re.split(r"\\\\\s*(?:\n|$)", source):
                raw_row = raw_row.strip()
                if not raw_row:
                    continue
                cells = [re.sub(r"\s+", " ", cell.strip()) for cell in raw_row.split("&")]
                rows.append([self.convert_inline(cell) for cell in cells])
            return rows

        headers = parse_rows(header_source)
        rows = parse_rows(body_source)
        if len(headers) != 1:
            raise ValueError(f"expected one header row in {outer}, found {len(headers)}")
        width = len(headers[0])
        if any(len(row) != width for row in rows):
            raise ValueError(f"table row width mismatch for {label or caption}")
        lines = [
            "| " + " | ".join(headers[0]) + " |",
            "| " + " | ".join(["---"] * width) + " |",
        ]
        lines.extend("| " + " | ".join(row) + " |" for row in rows)
        number = self.metadata.table_numbers.get(label)
        title = f"**Table {number}. {self.convert_inline(caption)}**" if number else ""
        anchor = f'<a id="{anchor_id(label)}"></a>' if label else ""
        return "\n\n" + "\n\n".join(part for part in (anchor, title) if part) + "\n\n" + "\n".join(lines) + "\n\n"

    def convert_tables(self, text: str) -> str:
        for environment in ("longtable", "table"):
            events = list(iter_environments(text, environment))
            for start, end, body in reversed(events):
                replacement = self.convert_table_block(body, environment)
                text = text[:start] + replacement + text[end:]
        return text

    def convert_figures(self, text: str) -> str:
        for start, end, body in reversed(list(iter_environments(text, "figure"))):
            caption_match = re.search(r"\\caption\{", body)
            caption = ""
            if caption_match:
                caption, _ = balanced_argument(body, caption_match.end() - 1)
            label_match = re.search(r"\\label\{([^}]+)\}", body)
            label = label_match.group(1) if label_match else ""
            inner = body
            if "\\small" in inner:
                inner = inner.split("\\small", 1)[1]
            inner = inner.split("\\caption", 1)[0]
            inner = re.sub(r"\\begin\{minipage\}\{[^}]+\}", "", inner)
            inner = inner.replace("\\end{minipage}", "")
            inner = re.sub(r"\\vspace\{[^}]+\}", "\n", inner)
            inner = inner.replace("\\centering", "").replace("\\raggedright", "")
            inner = inner.replace("\\fbox{", "").strip().rstrip("}").strip()
            inner = self.convert_inline(inner)
            inner = re.sub(r"\n{3,}", "\n\n", inner)
            quote = "\n".join("> " + line if line.strip() else ">" for line in inner.splitlines())
            number = self.metadata.figure_numbers.get(label)
            title = f"**Figure {number}. {self.convert_inline(caption)}**"
            replacement = f'\n\n<a id="{anchor_id(label)}"></a>\n\n{title}\n\n{quote}\n\n'
            text = text[:start] + replacement + text[end:]
        return text

    def convert_lists(self, text: str) -> str:
        for environment in ("enumerate", "itemize", "description"):
            while True:
                events = list(iter_environments(text, environment))
                if not events:
                    break
                start, end, body = events[-1]
                body = re.sub(r"^\[[^]]+\]", "", body.strip())
                items = re.split(r"\\item(?:\[([^]]+)\])?", body)
                converted = []
                for index in range(1, len(items), 2):
                    label = items[index]
                    item = re.sub(r"\s+", " ", items[index + 1].strip())
                    item = self.convert_inline(item)
                    if environment == "enumerate":
                        converted.append(f"{(index + 1) // 2}. {item}")
                    elif environment == "itemize":
                        converted.append(f"- {item}")
                    else:
                        converted.append(f"**{self.convert_inline(label or '')}** {item}")
                text = text[:start] + "\n\n" + "\n\n".join(converted) + "\n\n" + text[end:]
        return text

    def strip_wrappers(self, text: str) -> str:
        text = re.sub(r"\\addcontentsline\{[^}]+\}\{[^}]+\}\{[^}]+\}", "", text)
        text = re.sub(r"\\vspace\*?\{[^}]+\}", "", text)
        text = re.sub(r"\\setlength\{[^}]+\}\{[^}]+\}", "", text)
        text = re.sub(r"\\begin\{(singlespace|samepage|center|quote)\}", "", text)
        text = re.sub(r"\\end\{(singlespace|samepage|center|quote)\}", "", text)
        text = re.sub(r"\\begin\{minipage\}\{[^}]+\}", "", text)
        text = text.replace("\\end{minipage}", "")
        for command in ("small", "scriptsize", "centering", "raggedright", "noindent", "singlespacing"):
            text = re.sub(rf"\\{command}\b", "", text)
        text = replace_two_arg(text, "parbox", lambda _width, value: value)
        text = replace_one_arg(text, "fbox", lambda value: f"\n\n> {value.strip()}\n\n")
        return text

    def convert(self, text: str, display: str, heading: str, label: str) -> str:
        self.current_section = display or "0"
        text = remove_comments(text)
        text = self.extract_notes(text)
        text = self.convert_tables(text)
        text = self.convert_figures(text)
        text = self.convert_theorems(text)
        text = self.convert_equations(text)
        text = self.convert_lists(text)
        text = self.strip_wrappers(text)
        text = self.convert_headings(text, display, heading, label)
        text = re.sub(
            r"\\label\{([^}]+)\}",
            lambda match: f'<a id="{anchor_id(match.group(1))}"></a>',
            text,
        )
        text = self.convert_inline(text)
        text = re.sub(r"[ \t]+\n", "\n", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def convert_bibliography(self, text: str) -> str:
        text = remove_comments(text)
        entries = []
        needle = "\\bibentry{"
        cursor = 0
        while True:
            start = text.find(needle, cursor)
            if start < 0:
                break
            entry, end = balanced_argument(text, start + len(needle) - 1)
            entries.append((start, end, entry))
            cursor = end
        published_start = text.find("\\subsection*{Published and External Sources}")
        research_start = text.find("\\subsection*{Research Program Documents}")
        published = [entry for start, _end, entry in entries if published_start < start < research_start]
        research = [entry for start, _end, entry in entries if start > research_start]

        def render(group: list[str]) -> str:
            values = []
            for entry in group:
                value = re.sub(r"\s+", " ", self.convert_inline(entry).strip())
                values.append(f"- {value}")
            return "\n\n".join(values)

        return (
            '<a id="bibliography"></a>\n\n## Bibliography\n\n'
            "### Published and External Sources\n\n"
            + render(published)
            + "\n\n### Research Program Documents\n\n"
            + render(research)
        )


def build_markdown(root: Path) -> str:
    sources = [(relative, (root / relative).read_text()) for relative in SOURCE_ORDER]
    metadata = collect_metadata(sources)
    converter = Converter(metadata)

    title = f"""# {TITLE}

*{SUBTITLE}*

**Zachary C. Nickens**  
Resonance Systems / Invariant Dynamics

**Draft 2.0 — August 2, 2026**

**Research status.** This paper combines an E0 theoretical synthesis with E1
executable contracts and bounded E2 internal results from the Systems Resonance
research harness. The results calibrate instruments, preserve null and negative
outcomes, and establish one exact-roster candidate pocket of computational
reducibility. They do not establish a qualified resonance episode, external
domain validity, independent replication, mechanism, scaling, allometry, or
product readiness.

**Version note.** Draft 2.0 preserves Draft 1.5 as a genuine predecessor while
incorporating the reducibility-first correction, the exact eight-component
executable certificate, controlled Duffing and double-integrator findings, the
G6 measurement-semantics nullification, the narrow Pythia 410M G4 result, and
the blocked G5 localization boundary.

## Contents

- [Abstract](#abstract)
"""
    toc = []
    for display, heading, label in metadata.sections:
        if not display:
            continue
        prefix = f"Appendix {display}. " if display.isalpha() else f"{display}. "
        toc.append(f"- [{prefix}{heading}](#{anchor_id(label)})")
    toc.extend(["- [Endnotes](#endnotes)", "- [Bibliography](#bibliography)"])

    rendered = []
    for (relative, source), (display, heading, label) in zip(sources, metadata.sections):
        rendered.append(converter.convert(source, display, heading, label))

    notes = ['<a id="endnotes"></a>', "## Endnotes"]
    for index, note in enumerate(converter.notes, start=1):
        value = converter.convert_inline(re.sub(r"\s+", " ", note.strip()))
        notes.append(f"[^note-{index}]: {value}")

    bibliography = converter.convert_bibliography((root / "bibliography.tex").read_text())
    document = title + "\n".join(toc) + "\n\n" + "\n\n".join(rendered)
    document += "\n\n" + "\n\n".join(notes) + "\n\n" + bibliography + "\n"
    document = re.sub(r"\n{3,}", "\n\n", document)
    return document


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path(__file__).with_name("Toward-a-Theory-of-System-Resonance-Draft-2.0.md"),
    )
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    markdown = build_markdown(root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(markdown)
    print(args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
