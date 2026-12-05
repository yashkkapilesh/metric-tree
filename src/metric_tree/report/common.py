"""Shared design tokens, fonts, text fitting and the plate-to-SVG drawing."""

from __future__ import annotations

import base64
from functools import lru_cache
from html import escape
from importlib import resources
from typing import Any

from ..models import Report

TOOL = "metric-tree"
REPO = "github.com/yashkkapilesh/metric-tree"

# Signature: sepia ink on herbarium paper.
SEPIA = "#5B3A1E"
PAPER = "#F4EFE6"  # herbarium paper, the field
SHEET = "#FBF8F2"
INK = "#111111"
INK_2 = "#555555"
FIELD_INK_2 = "#5C4E3D"
FIELD_RULE = "#D9CBB5"
RED = "#B3261E"  # red pencil for events that are not logged

SANS = ('"Schibsted Grotesk", ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, '
        'sans-serif')
MONO = '"JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace'

SANS_EM = {400: 0.50, 500: 0.52, 600: 0.54, 700: 0.55, 800: 0.56, 900: 0.58}

LEAF = "M0 0C5 -6 14 -7.5 22 0C14 7.5 5 6 0 0Z"
RIB = "M1.5 0Q11 -0.8 19 0"


def e(text: object) -> str:
    return escape(str(text), quote=True)


def pct(p: float | None) -> str:
    return "n/a" if p is None else f"{round(p * 100)}%"


def plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def figures(r: Report) -> list[tuple[str, str]]:
    """Key figures shown on every surface: (value, sentence-case label)."""
    t = r.tree
    bare = sum(1 for d in t.drivers if d.status == "unmeasurable")
    if not r.has_schema:
        return [(str(len(t.metrics)), "input metrics"), (str(len(t.drivers)), "drivers"),
                (str(len(t.leaves)), "events to log"),
                (str(sum(1 for f in r.features if f.driver)), "features linked to a driver")]
    return [(pct(r.measurability), "of leaves logged"),
            (str(r.count("missing") + r.count("silent")), "events missing or silent"),
            (f"{bare} of {len(t.drivers)}", "drivers with no signal"),
            (str(len(r.orphans)), "logged events that feed no metric")]


# --------------------------------------------------------------------------- text fitting


def truncate(text: str, max_chars: int) -> str:
    text = " ".join(str(text).split())
    if max_chars <= 0:
        return ""
    if len(text) <= max_chars:
        return text
    if max_chars == 1:
        return "…"
    return text[: max_chars - 1].rstrip() + "…"


def text_width(text: str, size: float, weight: int = 400) -> float:
    return len(text) * size * SANS_EM.get(weight, 0.55)


def chars_for(width: float, size: float, weight: int = 400) -> int:
    return max(1, int(width // (size * SANS_EM.get(weight, 0.55))))


def wrap(text: str, max_chars: int, max_lines: int) -> list[str]:
    lines: list[str] = []
    cur = ""
    for word in str(text).split():
        cand = f"{cur} {word}" if cur else word
        if len(cand) <= max_chars:
            cur = cand
            continue
        if cur:
            lines.append(cur)
        cur = word if len(word) <= max_chars else truncate(word, max_chars)
    if cur:
        lines.append(cur)
    if len(lines) > max_lines:
        lines = [*lines[: max_lines - 1], truncate(" ".join(lines[max_lines - 1:]), max_chars)]
    return lines or [""]


def fit_headline(text: str, width: float, sizes: tuple[int, ...], max_lines: int,
                 weight: int = 800) -> tuple[int, list[str]]:
    for size in sizes:
        lines = wrap(text, chars_for(width, size, weight), max_lines + 1)
        if len(lines) <= max_lines and not lines[-1].endswith("…"):
            return size, lines
    size = sizes[-1]
    return size, wrap(text, chars_for(width, size, weight), max_lines)


def fit_size(text: str, width: float, start: int, minimum: int, weight: int = 900) -> int:
    size = start
    while size > minimum and text_width(text, size, weight) > width:
        size -= 2
    return size


# --------------------------------------------------------------------------- fonts


@lru_cache(maxsize=4)
def _font_b64(name: str) -> str:
    data = resources.files("metric_tree").joinpath("assets", "fonts", name).read_bytes()
    return base64.b64encode(data).decode("ascii")


def font_face_css(mono: bool = True) -> str:
    css = ("@font-face{font-family:\"Schibsted Grotesk\";font-style:normal;"
           "font-weight:400 900;font-display:swap;src:url(data:font/woff2;base64,"
           f"{_font_b64('schibsted-grotesk.woff2')}) format(\"woff2\")}}")
    if mono:
        css += ("@font-face{font-family:\"JetBrains Mono\";font-style:normal;"
                "font-weight:400 700;font-display:swap;src:url(data:font/woff2;base64,"
                f"{_font_b64('jetbrains-mono.woff2')}) format(\"woff2\")}}")
    return css


# --------------------------------------------------------------------------- the plate


def plate_css(scope: str = "") -> str:
    """Classes used by the plate primitives. Colours come from CSS variables."""
    p = f"{scope} " if scope else ""
    return f"""
{p}.stem,{p}.branch,{p}.petiole,{p}.root,{p}.twig{{fill:none;stroke:var(--sepia);stroke-linecap:round}}
{p}.root{{stroke:var(--sepia-2)}}{p}.twig{{stroke:var(--sepia-2)}}
{p}.cut{{fill:none;stroke:var(--red);stroke-linecap:round}}
{p}.leaf-logged{{fill:var(--leaf);stroke:var(--sepia);stroke-width:.8}}
{p}.leaf-silent{{fill:var(--sheet);stroke:var(--sepia);stroke-width:1.3}}
{p}.leaf-unchecked{{fill:var(--sheet);stroke:var(--sepia);stroke-width:1.2;stroke-dasharray:2.5 2}}
{p}.leaf-bud{{fill:var(--sepia)}}
{p}.rib{{fill:none;stroke:var(--sheet);stroke-width:.9}}
{p}.rib-silent,{p}.rib-unchecked{{fill:none;stroke:var(--sepia);stroke-width:.7}}
{p}.node{{fill:var(--sepia)}}
{p}.tape{{fill:var(--tape);stroke:var(--tape-edge);stroke-width:1}}
{p}.label{{fill:var(--sheet);stroke:var(--sepia);stroke-width:1}}
{p}text{{fill:var(--ink)}}
{p}.mh,{p}.lh{{font-weight:700}}{p}.dh{{font-weight:600}}
{p}.ms,{p}.nsl,{p}.nsd,{p}.ea,{p}.kt,{p}.lk{{fill:var(--ink-2)}}
{p}.ns{{font-weight:800;letter-spacing:-.01em}}
{p}.ev-silent{{fill:var(--ink-2)}}{p}.ev-missing{{fill:var(--red)}}
{p}.m{{font-family:{MONO}}}
"""


def plate_svg(plate: dict[str, Any], label: str, cls: str = "plate", x: float = 0,
              y: float = 0, width: float | None = None, height: float | None = None,
              font: str = SANS) -> str:
    """Draw a plate (from ``layout.plate``) as an ``<svg>`` element."""
    w, h = plate["w"], plate["h"]
    size = ""
    if width is not None:
        size = f' x="{x}" y="{y}" width="{width}" height="{height}"'
    out = [f'<svg class="{cls}" viewBox="0 0 {w} {h}"{size} role="img" aria-label="{e(label)}" '
           f'font-family=\'{font}\'>']
    for it in plate["items"]:
        t = it["t"]
        if t == "path":
            out.append(f'<path class="{it["c"]}" stroke-width="{it["w"]}" d="{it["d"]}"/>')
        elif t == "leaf":
            k = it["k"]
            s = it["s"]
            rib = "rib" if s == "logged" else f"rib-{s}"
            tr = f'translate({it["x"]} {it["y"]}) rotate({it["a"]})' + (f" scale({k})" if k != 1 else "")
            body = f'<path class="leaf-{s}" d="{LEAF}"/>'
            if s != "bud":
                body += f'<path class="{rib}" d="{RIB}"/>'
            out.append(f'<g transform="{tr}">{body}</g>')
        elif t == "node":
            out.append(f'<circle class="node" cx="{it["x"]}" cy="{it["y"]}" r="{it["r"]}"/>')
        elif t == "rect":
            rot = (f' transform="rotate({it["a"]} {it["x"] + it["w"] / 2:.1f} '
                   f'{it["y"] + it["h"] / 2:.1f})"' if it.get("a") else "")
            out.append(f'<rect class="{it["c"]}" x="{it["x"]}" y="{it["y"]}" width="{it["w"]}" '
                       f'height="{it["h"]}"{rot}/>')
        elif t == "text":
            c = it["c"] + (" m" if it.get("m") else "")
            anchor = "" if it["a"] == "start" else f' text-anchor="{it["a"]}"'
            out.append(f'<text class="{c}" x="{it["x"]}" y="{it["y"]}" font-size="{it["z"]}"'
                       f'{anchor}>{e(it["v"])}</text>')
    out.append("</svg>")
    return "".join(out)


def plate_label(r: Report) -> str:
    t = r.tree
    parts = [f"Metric tree for {r.product}: north star {t.name}."]
    for m in t.metrics:
        parts.append(f"{m.name}: " + "; ".join(
            f"{d.name} ({', '.join(f'{x.name} {x.status}' for x in d.leaves)})"
            for d in m.drivers) + ".")
    return " ".join(parts)
