"""Herbarium plate layout: the metric tree drawn as a pressed specimen.

Pure geometry, no SVG. ``plate(report, mode)`` returns ``{"w", "h", "items"}`` where every
item is a drawing primitive (``path``, ``leaf``, ``text``, ``rect``). The SVG renderer and the
web viewer both draw these same primitives, so the picture is identical everywhere.

The plant grows from the north star at the root. Each input metric is a branch off the stem,
each driver a twig, each event a leaf at the end of a stalk. Logged events are solid leaves,
logged events with no volume are dry outline leaves, events missing from the schema are bare
stalks with a cut mark. Labels sit in a column outside the plant, one row per leaf, so nothing
can overlap whatever the size of the tree: every row has its own height, long names wrap.

Modes: ``wide`` (two-sided, 1120 units, the report), ``narrow`` (one-sided, 360 units, phones)
and ``card`` (one-sided, metric labels only, for the share card).
"""

from __future__ import annotations

import math
import zlib
from typing import Any

from .models import Leaf, Metric, Report

SANS_EM = {400: 0.56, 600: 0.57, 700: 0.58, 800: 0.6}
MONO_EM = 0.6

CONFIGS: dict[str, dict[str, Any]] = {
    "wide": {"w": 1120, "cx": 560, "sides": 2, "metric": 118, "driver": 214, "leaf": 304,
             "leaf_len": 22, "label_pad": 8, "margin": 8, "top": 16, "compact": False,
             "mh": 17, "dh": 13, "ev": 13, "gap": 22},
    "narrow": {"w": 360, "cx": 22, "sides": 1, "metric": 46, "driver": 100, "leaf": 146,
               "leaf_len": 18, "label_pad": 6, "margin": 4, "top": 40, "compact": False,
               "mh": 16, "dh": 13, "ev": 13, "gap": 20},
    "card": {"w": 520, "cx": 34, "sides": 1, "metric": 60, "driver": 124, "leaf": 180,
             "leaf_len": 15, "label_pad": 10, "margin": 4, "top": 34, "compact": True,
             "mh": 19, "dh": 0, "ev": 0, "gap": 16},
}


def text_w(text: str, size: float, weight: int = 400, mono: bool = False) -> float:
    return len(text) * size * (MONO_EM if mono else SANS_EM.get(weight, 0.55))


def wrap_words(text: str, width: float, size: float, weight: int, lines: int = 2) -> list[str]:
    n = max(4, int(width // (size * SANS_EM.get(weight, 0.55))))
    out: list[str] = []
    cur = ""
    for word in text.split():
        cand = f"{cur} {word}" if cur else word
        if len(cand) <= n:
            cur = cand
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    out = [ellipsize(x, n) for x in out]
    if len(out) > lines:
        out = [*out[: lines - 1], ellipsize(" ".join(out[lines - 1:]), n)]
    return out or [""]


def ellipsize(text: str, n: int) -> str:
    return text if len(text) <= n else text[: max(1, n - 1)].rstrip(" _.") + "…"


def wrap_ident(text: str, width: float, size: float, lines: int = 2) -> list[str]:
    """Wrap an event identifier after '_' or '.', in mono."""
    n = max(4, int(width // (size * MONO_EM)))
    if len(text) <= n:
        return [text]
    parts, cur, out = [], "", []
    for ch in text:
        cur += ch
        if ch in "_.":
            parts.append(cur)
            cur = ""
    if cur:
        parts.append(cur)
    cur = ""
    for p in parts:
        if len(cur) + len(p) <= n or not cur:
            cur += p
        else:
            out.append(cur)
            cur = p
    out.append(cur)
    out = [ellipsize(x, n) for x in out]
    if len(out) > lines:
        out = [*out[: lines - 1], ellipsize("".join(out[lines - 1:]), n)]
    return out


def sheet_id(report: Report) -> str:
    return f"MT-{zlib.crc32((report.product + report.model_id).encode('utf-8')) & 0xFFFF:04X}"


def _r(v: float) -> float:
    return round(v, 1)


def _sides(metrics: list[Metric], n: int) -> list[list[Metric]]:
    if n == 1:
        return [metrics]
    sides: list[list[Metric]] = [[], []]
    weight = [0, 0]
    for m in metrics:
        i = 0 if weight[0] <= weight[1] else 1
        sides[i].append(m)
        weight[i] += len(m.leaves) + len(m.drivers) + 2
    return sides


def _leaf_label(leaf: Leaf) -> str:
    return leaf.match if leaf.match and leaf.kind == "exact" and leaf.match != leaf.name else ""


def plate(report: Report, mode: str = "wide") -> dict[str, Any]:
    cfg = CONFIGS[mode]
    W, cx, top = cfg["w"], cfg["cx"], cfg["top"]
    compact = cfg["compact"]
    items: list[dict[str, Any]] = []
    attach: list[tuple[float, int]] = []  # (y on the stem, leaves above incl. this branch)
    branches: list[dict[str, Any]] = []
    bottoms = [float(top)]
    leaf_len = cfg["leaf_len"]
    side_lists = _sides(report.tree.metrics, cfg["sides"])
    for si, metrics in enumerate(side_lists):
        s = 1 if (cfg["sides"] == 1 or si == 1) else -1
        X = lambda dx, s=s: cx + s * dx  # noqa: E731
        label_x = X(cfg["leaf"] + leaf_len + cfg["label_pad"])
        label_w = (W - cfg["margin"] - label_x) if s > 0 else (label_x - cfg["margin"])
        anchor = "start" if s > 0 else "end"
        y = float(top)
        for m in metrics:
            band_top = y
            texts: list[dict[str, Any]] = []
            mlines = wrap_words(m.name, label_w, cfg["mh"], 700)
            for i, line in enumerate(mlines):
                texts.append({"t": "text", "x": _r(label_x), "y": _r(y + cfg["mh"] + i * (cfg["mh"] + 4)),
                              "v": line, "c": "mh", "a": anchor})
            y += len(mlines) * (cfg["mh"] + 4)
            if not compact:
                if report.has_schema:
                    sub = f"{m.logged} of {len(m.leaves)} events logged"
                else:
                    sub = f"{len(m.leaves)} events to log"
                texts.append({"t": "text", "x": _r(label_x), "y": _r(y + 14), "v": sub, "c": "ms",
                              "a": anchor})
                y += 24
            else:
                y += 4
            label_end = y
            if compact:
                y = band_top + 4
            driver_pts = []
            for d in m.drivers:
                if not compact:
                    for line in wrap_words(d.name, label_w, cfg["dh"], 600):
                        texts.append({"t": "text", "x": _r(label_x), "y": _r(y + 14), "v": line,
                                      "c": "dh", "a": anchor})
                        y += 17
                    y += 1
                leaf_pts = []
                for leaf in d.leaves:
                    if compact:
                        h = 13.0
                        ly = y + h / 2
                    else:
                        extra = _leaf_label(leaf)
                        lines = wrap_ident(leaf.name, label_w, cfg["ev"])
                        h = max(19.0, len(lines) * 16 + 3 + (15 if extra else 0))
                        ly = y + 9.5
                        for i, line in enumerate(lines):
                            texts.append({"t": "text", "x": _r(label_x), "y": _r(y + 14 + i * 16),
                                          "v": line, "c": "ev-" + leaf.status, "a": anchor,
                                          "m": 1})
                        if extra:
                            texts.append({"t": "text", "x": _r(label_x),
                                          "y": _r(y + 14 + len(lines) * 16), "v": ellipsize("as " + extra, int(label_w // (13 * 0.56))),
                                          "c": "ea", "a": anchor})
                    leaf_pts.append((ly, leaf))
                    y += h
                dy = sum(p[0] for p in leaf_pts) / len(leaf_pts)
                driver_pts.append((dy, d, leaf_pts))
                y += 4 if compact else 6
            if compact:
                y = max(y, label_end)
            my = sum(p[0] for p in driver_pts) / len(driver_pts)
            n_leaves = len(m.leaves)
            ay = my + (26 if compact else 34)
            branches.append({"s": s, "my": my, "ay": ay, "m": m, "drivers": driver_pts,
                             "X": X, "texts": texts, "n": n_leaves})
            attach.append((ay, n_leaves))
            y += cfg["gap"]
            bottoms.append(y)
        bottoms.append(y)

    # The stem: from just above the highest branch to the base, thicker where more hangs above.
    y_base = max(max(bottoms) - cfg["gap"] + 10, max(a for a, _ in attach) + 24)
    apex = min(a for a, _ in attach) - (30 if not compact else 22)
    pts = sorted(attach)
    total = sum(n for _, n in pts)
    ys = [apex] + [a for a, _ in pts] + [y_base]
    above = 0
    for i in range(len(ys) - 1):
        y1, y2 = ys[i], ys[i + 1]
        if y2 - y1 < 0.5:
            if i > 0:
                above += pts[i - 1][1]
            continue
        w = 1.4 + 4.6 * (above / total if total else 0)
        bend = 3 if i % 2 else -3
        items.append({"t": "path", "d": f"M{_r(cx)} {_r(y1)}Q{_r(cx + bend)} {_r((y1 + y2) / 2)} "
                      f"{_r(cx)} {_r(y2)}", "c": "stem", "w": _r(w)})
        if i < len(pts):
            above += pts[i][1]
    # Terminal bud at the apex.
    items.append({"t": "leaf", "x": _r(cx), "y": _r(apex + 2), "a": -90, "k": 0.55, "s": "bud"})

    for b in branches:
        s, X, m = b["s"], b["X"], b["m"]
        mx, my, ay = X(cfg["metric"]), b["my"], b["ay"]
        w = 1.2 + 2.4 * b["n"] / max(1, total)
        k = (mx - cx) * 0.45
        items.append({"t": "path", "c": "branch", "w": _r(w + 0.6),
                      "d": f"M{_r(cx)} {_r(ay)}C{_r(cx + k)} {_r(ay - 4)} {_r(mx - k)} {_r(my + 8)} "
                           f"{_r(mx)} {_r(my)}"})
        for dy, _d, leaf_pts in b["drivers"]:
            dx = X(cfg["driver"])
            k2 = (dx - mx) * 0.5
            items.append({"t": "path", "c": "branch", "w": _r(1.1 + 0.25 * len(leaf_pts)),
                          "d": f"M{_r(mx)} {_r(my)}C{_r(mx + k2)} {_r(my)} {_r(dx - k2)} {_r(dy)} "
                               f"{_r(dx)} {_r(dy)}"})
            for ly, leaf in leaf_pts:
                lx = X(cfg["leaf"])
                k3 = (lx - dx) * 0.55
                missing = leaf.status == "missing"
                end_x = lx + s * (leaf_len * 0.45) if missing else lx
                items.append({"t": "path", "c": "twig" if missing else "petiole", "w": 1,
                              "d": f"M{_r(dx)} {_r(dy)}C{_r(dx + k3)} {_r(dy)} {_r(lx - k3)} {_r(ly)} "
                                   f"{_r(end_x)} {_r(ly)}"})
                if missing:
                    items.append({"t": "path", "c": "cut", "w": 1.6,
                                  "d": f"M{_r(end_x - 3)} {_r(ly - 4)}L{_r(end_x + 3)} {_r(ly + 4)}"})
                else:
                    tilt = math.degrees(math.atan2(ly - dy, abs(lx - dx))) * 0.5
                    ang = tilt if s > 0 else 180 - tilt
                    items.append({"t": "leaf", "x": _r(lx), "y": _r(ly), "a": round(ang),
                                  "k": round(leaf_len / 22, 2), "s": leaf.status})
            items.append({"t": "node", "x": _r(dx), "y": _r(dy), "r": 2.2})
        items.append({"t": "node", "x": _r(mx), "y": _r(my), "r": 3.2})
        items.extend(b["texts"])

    # Paper tape holding the stem near the base and across the lowest branch.
    items.append({"t": "rect", "c": "tape", "x": _r(cx - 22), "y": _r(y_base - 26), "w": 44,
                  "h": 12, "a": -4})
    if branches:
        low = max(branches, key=lambda b: b["ay"])
        tx = cx + low["s"] * cfg["metric"] * 0.5
        items.append({"t": "rect", "c": "tape", "x": _r(tx - 16), "y": _r(low["ay"] - 12),
                      "w": 32, "h": 11, "a": 18 if low["s"] > 0 else -18})

    # Roots: deterministic, from the north star's name.
    seed = zlib.crc32(report.tree.name.encode("utf-8"))
    spread = (26, 58, 88, 40, 70) if cfg["sides"] == 2 else (18, 36, 52, 28, 44)
    depth = 40 if not compact else 30
    for i, sp in enumerate(spread):
        side = -1 if i % 2 == 0 else 1
        if cfg["sides"] == 1 and side < 0:
            sp = sp * 0.4
        jitter = (seed >> (i * 3)) % 9
        ex, ey = cx + side * sp, y_base + depth - jitter
        items.append({"t": "path", "c": "root", "w": 1.4 if i < 3 else 0.9,
                      "d": f"M{_r(cx)} {_r(y_base)}C{_r(cx + side * 4)} {_r(y_base + 14)} "
                           f"{_r(ex - side * sp * 0.4)} {_r(ey - 10)} {_r(ex)} {_r(ey)}"})

    t = report.tree
    status = (f"{report.count('logged')} of {len(t.leaves)} logged" if report.has_schema
              else f"{len(t.leaves)} to log")
    if mode == "wide":
        y0 = y_base + depth + 20
        items.append({"t": "text", "x": cx, "y": _r(y0 + 12), "v": "North star", "c": "nsl",
                      "a": "middle"})
        name = ellipsize(t.name, int(440 // (26 * SANS_EM[800])))
        items.append({"t": "text", "x": cx, "y": _r(y0 + 42), "v": name, "c": "ns", "a": "middle"})
        defn = ellipsize(t.definition, int(460 // (13 * SANS_EM[400])))
        items.append({"t": "text", "x": cx, "y": _r(y0 + 64), "v": defn, "c": "nsd",
                      "a": "middle"})
        items.extend(_label_box(report, W - 8 - 264, y0 - 6, 264, status))
        items.extend(_key(8, y0 + 4, report.has_schema))
        h = y0 + 128
    elif mode == "narrow":
        y0 = y_base + depth + 14
        items.append({"t": "text", "x": 4, "y": _r(y0 + 12), "v": "North star", "c": "nsl",
                      "a": "start"})
        nl = wrap_words(t.name, W - 8, 22, 800)
        for i, line in enumerate(nl):
            items.append({"t": "text", "x": 4, "y": _r(y0 + 38 + i * 26), "v": line, "c": "ns",
                          "a": "start"})
        y1 = y0 + 38 + (len(nl) - 1) * 26
        dl = wrap_words(t.definition, W - 8, 13, 400, 3)
        for i, line in enumerate(dl):
            items.append({"t": "text", "x": 4, "y": _r(y1 + 22 + i * 18), "v": line, "c": "nsd",
                          "a": "start"})
        y2 = y1 + 22 + len(dl) * 18 + 8
        items.extend(_key(4, y2, report.has_schema))
        items.extend(_label_box(report, 4, y2 + 76, W - 8, status))
        h = y2 + 76 + 124
    else:  # card
        y0 = y_base + depth + 12
        nl = wrap_words(t.name, 250, 20, 800)
        for i, line in enumerate(nl):
            items.append({"t": "text", "x": 4, "y": _r(y0 + 18 + i * 24), "v": line, "c": "ns",
                          "a": "start"})
        lw = 262
        items.extend(_label_box(report, W - lw - 4, y0 - 4, lw, status, small=True))
        h = y0 + 96
    sizes = {"mh": cfg["mh"], "ns": {"wide": 26, "narrow": 22, "card": 20}[mode]}
    for it in items:
        if it["t"] == "text":
            it["z"] = sizes.get(it["c"], 13)
    return {"w": W, "h": _r(h), "items": items}


def _label_box(report: Report, x: float, y: float, w: float, status: str,
               small: bool = False) -> list[dict[str, Any]]:
    rows = [("Specimen", report.product), ("Model", report.model_name), ("Leaves", status),
            ("Sheet", sheet_id(report))]
    if small:
        rows = [("Model", report.model_name), ("Leaves", status), ("Sheet", sheet_id(report))]
    lh = 17
    h = 34 + lh * len(rows)
    out: list[dict[str, Any]] = [{"t": "rect", "c": "label", "x": _r(x), "y": _r(y), "w": _r(w),
                                  "h": h, "a": 0}]
    out.append({"t": "text", "x": _r(x + 12), "y": _r(y + 22), "v": "metric-tree herbarium",
                "c": "lh", "a": "start"})
    n = int((w - 24 - 9 * 13 * MONO_EM) // (13 * MONO_EM))
    for i, (k, v) in enumerate(rows):
        yy = y + 22 + lh * (i + 1) + 2
        out.append({"t": "text", "x": _r(x + 12), "y": _r(yy), "v": k, "c": "lk", "a": "start",
                    "m": 1})
        out.append({"t": "text", "x": _r(x + 12 + 9 * 13 * MONO_EM), "y": _r(yy),
                    "v": ellipsize(v, max(4, n)), "c": "lv", "a": "start", "m": 1})
    return out


def _key(x: float, y: float, has_schema: bool) -> list[dict[str, Any]]:
    if not has_schema:
        rows = [("unchecked", "Event to log (no schema given)")]
    else:
        rows = [("logged", "Logged event"), ("silent", "In the schema, never fired"),
                ("missing", "Not logged: bare stalk")]
    out: list[dict[str, Any]] = []
    for i, (status, text) in enumerate(rows):
        yy = y + 10 + i * 22
        if status == "missing":
            out.append({"t": "path", "c": "twig", "w": 1, "d": f"M{_r(x)} {_r(yy)}H{_r(x + 12)}"})
            out.append({"t": "path", "c": "cut", "w": 1.6,
                        "d": f"M{_r(x + 9)} {_r(yy - 4)}L{_r(x + 15)} {_r(yy + 4)}"})
        else:
            out.append({"t": "leaf", "x": _r(x), "y": _r(yy), "a": 0, "k": 0.8, "s": status})
        out.append({"t": "text", "x": _r(x + 28), "y": _r(yy + 4.5), "v": text, "c": "kt",
                    "a": "start"})
    return out
