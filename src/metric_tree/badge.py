"""shields.io static badge: 'metric tree | 58% measurable'."""

from __future__ import annotations

from urllib.parse import quote

from .models import Report


def color_for(r: Report) -> str:
    m = r.measurability
    if m is None:
        return "lightgrey"
    if m >= 0.95:
        return "brightgreen"
    if m >= 0.8:
        return "green"
    if m >= 0.65:
        return "yellow"
    if m >= 0.5:
        return "orange"
    return "red"


def message(r: Report) -> str:
    m = r.measurability
    if m is None:
        return f"{len(r.tree.leaves)} events to log"
    return f"{round(m * 100)}% measurable"


def _esc(part: str) -> str:
    return quote(part.replace("-", "--").replace("_", "__"), safe="")


def badge_url(r: Report) -> str:
    return f"https://img.shields.io/badge/{_esc('metric tree')}-{_esc(message(r))}-{color_for(r)}"


def badge_markdown(r: Report, link: str = "") -> str:
    img = f"![metric tree: {message(r)}]({badge_url(r)})"
    return f"[{img}]({link})" if link else img
