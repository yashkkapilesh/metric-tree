"""The offline web viewer: one self-contained HTML file.

It shows metric-tree JSON reports. The bundled examples are embedded; you can open any JSON
written by ``metric-tree -f json``. The plate is drawn from the same primitives the Python
renderer uses, so it matches the HTML report exactly.
"""

from __future__ import annotations

import json
from importlib import resources

from ..report.common import font_face_css, plate_css
from ..report.html import DARK, LIGHT

EXAMPLES = ("saas", "marketplace", "consumer-subscription", "ecommerce", "devtool")


def _read(*parts: str) -> str:
    return resources.files("metric_tree").joinpath(*parts).read_text(encoding="utf-8")


def _script_safe(text: str) -> str:
    return text.replace("</", "<\\/")


def example_reports() -> list[dict]:
    from ..cli import demo_paths
    from ..engine import analyze
    from ..load import load_description, load_events
    from ..report.jsonout import report_dict
    from ..templates import library

    out = []
    lib = library()
    for name in EXAMPLES:
        md, ev = demo_paths(name)
        r = analyze(load_description(md), load_events(ev), lib, events_source=ev.rsplit("/", 1)[-1])
        out.append(report_dict(r))
    return out


def build_viewer() -> str:
    def v(t: dict[str, str]) -> str:
        return ";".join(f"--{k}:{x}" for k, x in t.items())

    css = (f":root{{{v(LIGHT)};color-scheme:light}}"
           f"@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{{v(DARK)};"
           f"color-scheme:dark}}}}:root[data-theme=dark]{{{v(DARK)};color-scheme:dark}}"
           f":root[data-theme=light]{{{v(LIGHT)};color-scheme:light}}")
    html = _read("viewer", "index.html")
    parts = {
        "/*FONTS*/": font_face_css(),
        "/*STYLE*/": css + _read("viewer", "style.css") + plate_css(),
        "/*EXAMPLES*/": "window.MT_EXAMPLES = " + _script_safe(
            json.dumps(example_reports(), ensure_ascii=False, separators=(",", ":"))) + ";",
        "/*APP*/": _script_safe(_read("viewer", "app.js")),
    }
    for marker, content in parts.items():
        html = html.replace(marker, content, 1)
    return html
