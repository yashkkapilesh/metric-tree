"""Markdown report (for PR comments, job summaries and docs), with a Mermaid block."""

from __future__ import annotations

from ..badge import badge_markdown
from ..models import Report
from .common import figures
from .mermaid import render_mermaid

WORDS = {"logged": "logged", "silent": "never fired", "missing": "**not logged**",
         "unchecked": "not checked"}


def md(text: object) -> str:
    return str(text).replace("<", "&lt;").replace("|", "\\|").replace("\n", " ")


def render_markdown(r: Report) -> str:
    t = r.tree
    out = [f"# {md(r.title)}", "", md(r.context), "", badge_markdown(r), ""]
    out += ["| " + " | ".join(md(k) for _, k in figures(r)) + " |",
            "|" + "---:|" * len(figures(r)),
            "| " + " | ".join(md(v) for v, _ in figures(r)) + " |", ""]
    out += [f"**{md(r.product)}**: {md(r.model_name)} tree (chosen by {md(r.chosen_by)}). "
            f"North star: **{md(t.name)}**, {md(t.definition)}.", ""]
    out += ["## What to log next", ""]
    out += [f"- **{md(h)}.** {md(d)}" for h, d in r.advice]
    out += ["", "## The tree", "", "```mermaid", render_mermaid(r).rstrip(), "```", ""]
    out += ["| Input metric | Driver | Event | Status | Matched as |", "|---|---|---|---|---|"]
    for m in t.metrics:
        for d in m.drivers:
            for x in d.leaves:
                out.append(f"| {md(m.name)} | {md(d.name)} | `{md(x.name)}` | {WORDS[x.status]} | "
                           f"{md(x.match) if x.match else '–'} |")
    if r.features:
        out += ["", "## Features and the metric they move", "", "| Feature | Driver |", "|---|---|"]
        out += [f"| {md(f.text)} | {md(f.driver) if f.driver else '**no driver**'} |"
                for f in r.features]
    if r.orphans:
        out += ["", "## Logged events that feed no metric", "",
                ", ".join(f"`{md(o.name)}`" for o in r.orphans)]
    if r.llm_commentary:
        out += ["", "## Commentary", "", md(r.llm_note), "", r.llm_commentary.replace("<", "&lt;")]
    out += ["", "<sub>Generated locally by [metric-tree](https://github.com/yashkkapilesh/"
            "metric-tree), part of the PM tools family.</sub>", ""]
    return "\n".join(out)
