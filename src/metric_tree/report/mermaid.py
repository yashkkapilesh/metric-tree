"""Mermaid flowchart of the tree. Labels are sanitised so input cannot break the syntax."""

from __future__ import annotations

import re

from ..models import Report


def _lab(text: str) -> str:
    text = re.sub(r"[\"`<>{}\[\]|#;]", " ", str(text))
    return " ".join(text.split())[:80] or "-"


def render_mermaid(r: Report) -> str:
    t = r.tree
    out = ["flowchart TD", f'  ns(["{_lab(t.name)}"])']
    for i, m in enumerate(t.metrics):
        mid = f"m{i}"
        out.append(f'  ns --> {mid}["{_lab(m.name)}"]')
        for j, d in enumerate(m.drivers):
            did = f"{mid}d{j}"
            out.append(f'  {mid} --> {did}("{_lab(d.name)}")')
            for k, x in enumerate(d.leaves):
                out.append(f'  {did} --> {did}e{k}["{_lab(x.name)}"]:::{x.status}')
    out += ["  classDef logged fill:#6E4A2A,color:#ffffff,stroke:#5B3A1E",
            "  classDef silent fill:#FBF8F2,color:#555555,stroke:#5B3A1E",
            "  classDef missing fill:#FFFFFF,color:#B3261E,stroke:#B3261E,stroke-dasharray:4 3",
            "  classDef unchecked fill:#FBF8F2,color:#111111,stroke:#5B3A1E,stroke-dasharray:3 2"]
    return "\n".join(out) + "\n"
