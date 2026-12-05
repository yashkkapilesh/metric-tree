"""Terminal output: a bold finding, aligned figures and the tree as an outline. 80 columns.
Colour only when asked: the headline number in sepia, missing events in red, silent in yellow.
"""

from __future__ import annotations

import textwrap

from ..models import Report
from .common import figures

WIDTH = 80
_SEPIA = "38;5;130"
_MARK = {"logged": ("logged", "0"), "silent": ("never fired", "33"),
         "missing": ("not logged", "31"), "unchecked": ("to log", "2")}


def _wrap(text: str, indent: str = "") -> list[str]:
    return textwrap.wrap(" ".join(text.split()), WIDTH, initial_indent=indent,
                         subsequent_indent=indent, break_on_hyphens=False) or [""]


def _cut(text: str, n: int) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"


def render_text(r: Report, color: bool = False) -> str:
    def sgr(code: str, text: str) -> str:
        return f"\033[{code}m{text}\033[0m" if color and code != "0" else text

    t = r.tree
    lines = [f"metric-tree  {' + '.join(r.sources)}  ({r.model_name})", ""]
    if color and r.hero in r.title:
        i = r.title.index(r.hero)
        lines.append(sgr("1", r.title[:i]) + sgr("1;" + _SEPIA, r.hero)
                     + sgr("1", r.title[i + len(r.hero):]))
    else:
        lines.append(sgr("1", r.title))
    lines += _wrap(r.context)
    lines.append("")
    lines += [f"  {v:>9}  {k}" for v, k in figures(r)]
    lines += ["", sgr("1", f"{_cut(t.name, 60)}  (north star)")]
    for mi, m in enumerate(t.metrics):
        last_m = mi == len(t.metrics) - 1
        sub = f"{m.logged}/{len(m.leaves)}" if r.has_schema else f"{len(m.leaves)} events"
        head = f"{'└─' if last_m else '├─'} {_cut(m.name, 50)}"
        lines.append(f"{head:<66}{sub:>14}")
        pre = "   " if last_m else "│  "
        for di, d in enumerate(m.drivers):
            last_d = di == len(m.drivers) - 1
            lines.append(f"{pre}{'└─' if last_d else '├─'} {_cut(d.name, 60)}")
            pre2 = pre + ("   " if last_d else "│  ")
            for x in d.leaves:
                word, code = _MARK[x.status]
                left = f"{pre2}· {_cut(x.name, 52 - len(pre2))}"
                lines.append(f"{left:<66}" + sgr(code, f"{word:>14}"))
    if r.orphans:
        lines += ["", sgr("1", f"Logged events that feed no metric ({len(r.orphans)})")]
        lines += _wrap(", ".join(o.name for o in r.orphans), "  ")
    if r.features:
        lines += ["", sgr("1", "Features")]
        for f in r.features:
            to = f.driver or sgr("31", "no driver")
            lines.append(f"  {_cut(f.text, 46):<48}{to}")
    lines += ["", sgr("1", "What to log next")]
    for i, (h, d) in enumerate(r.advice, 1):
        lines += _wrap(f"{i}. {h}.", "  ")
        lines += _wrap(d, "     ")
    for w in r.warnings:
        lines += _wrap(sgr("33", "warning: ") + w if color else "warning: " + w)
    if r.llm_note:
        lines += ["", *_wrap(r.llm_note)]
        for para in r.llm_commentary.split("\n"):
            lines += _wrap(para, "  ") if para.strip() else [""]
    return "\n".join(line.rstrip() for line in lines) + "\n"
