"""SVG share card (1200x630): the finding on the left, the pressed specimen on its sheet on
the right. Self-contained: the sans font embedded, no external images, every string escaped
and fitted with an ellipsis."""

from __future__ import annotations

from ..layout import plate
from ..models import Report
from .common import (
    FIELD_INK_2,
    FIELD_RULE,
    INK,
    INK_2,
    PAPER,
    REPO,
    SANS,
    SEPIA,
    SHEET,
    TOOL,
    chars_for,
    e,
    fit_headline,
    fit_size,
    font_face_css,
    plate_css,
    plate_label,
    plate_svg,
    truncate,
)

W, H, M = 1200, 630, 64
SX, SW, SB = 624, 536, 548  # sheet x, width, bottom
TEXT_W = SX - M - 48
VARS = (f":root{{--sepia:{SEPIA};--sepia-2:#8A6B4E;--leaf:#6E4A2A;--sheet:{SHEET};"
        f"--red:#B3261E;--ink:{INK};--ink-2:{INK_2};--tape:rgba(255,255,255,.7);"
        f"--tape-edge:{FIELD_RULE}}}")


def headline(r: Report) -> str:
    if r.measurability is None:
        return f"events to log for {r.tree.name}"
    return f"of the {r.tree.name} tree is logged"


def render_svg(r: Report) -> str:
    hero = r.hero
    hero_size = fit_size(hero, TEXT_W, 150, 96, 900)
    size, lines = fit_headline(headline(r), TEXT_W, (48, 44, 40, 36, 32), 2)
    top = f"{r.product}: {r.model_name} metric tree"
    if len(top) > chars_for(TEXT_W, 24, 700):
        top = f"{r.product}: {r.model_name}"
    top = truncate(top, chars_for(TEXT_W, 24, 700))
    head_y = 326
    head = "".join(
        f'<text x="{M}" y="{head_y + i * (size + 4)}" font-size="{size}" font-weight="800" '
        f'fill="{INK}" letter-spacing="-1">{e(line)}</text>' for i, line in enumerate(lines))
    figs = card_figures(r)
    col = TEXT_W // 3
    fig_y = head_y + (len(lines) - 1) * (size + 4) + 84
    fig_txt = "".join(
        f'<text x="{M + i * col}" y="{fig_y}" font-size="36" font-weight="800" fill="{INK}" '
        f'letter-spacing="-0.5">{e(truncate(v, chars_for(col - 24, 36, 800)))}</text>'
        + "".join(f'<text x="{M + i * col}" y="{fig_y + 26 + j * 21}" font-size="18" '
                  f'fill="{INK_2}">{e(t)}</text>'
                  for j, t in enumerate(_lines(lab, chars_for(col - 24, 18), 2)))
        for i, (v, lab) in enumerate(figs))
    rules = "".join(
        f'<line x1="{M + i * col - 20}" y1="{fig_y - 38}" x2="{M + i * col - 20}" '
        f'y2="{fig_y + 46}" stroke="{FIELD_RULE}" stroke-width="1.5"/>' for i in (1, 2))
    pl = plate(r, "card")
    box_w, box_h = SW - 40, SB - 36
    k = min(box_w / pl["w"], box_h / pl["h"], 1.4)
    pw, ph = pl["w"] * k, pl["h"] * k
    px = SX + 20 + (box_w - pw) / 2
    py = SB - 14 - ph
    label = f"{r.title}. {r.context}"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{e(label)}">
<title>{e(r.title)}</title>
<style>{font_face_css(mono=False)}{VARS}{plate_css()}</style>
<rect width="{W}" height="{H}" fill="{PAPER}"/>
<g font-family='{SANS}'>
<text x="{M}" y="100" font-size="24" font-weight="700" fill="{INK}">{e(top)}</text>
<text x="{M}" y="252" font-size="{hero_size}" font-weight="900" fill="{SEPIA}" letter-spacing="-4">{e(hero)}</text>
{head}
{rules}
{fig_txt}
<text x="{M}" y="{H - 36}" font-size="20" fill="{INK}"><tspan font-weight="700">{TOOL}</tspan><tspan dx="16" fill="{FIELD_INK_2}">Part of the PM tools family</tspan><tspan dx="16" fill="{FIELD_INK_2}">{REPO}</tspan></text>
<rect x="{SX + 6}" y="-10" width="{SW}" height="{SB + 16}" fill="#E3D7C3"/>
<rect x="{SX}" y="-10" width="{SW}" height="{SB + 10}" fill="{SHEET}" stroke="#E2D6C2"/>
{plate_svg(pl, plate_label(r), "plate", round(px, 1), round(py, 1), round(pw, 1), round(ph, 1), SANS)}
</g>
</svg>
"""


def card_figures(r: Report) -> list[tuple[str, str]]:
    t = r.tree
    if not r.has_schema:
        return [(str(len(t.metrics)), "input metrics"), (str(len(t.drivers)), "drivers"),
                (str(sum(1 for f in r.features if f.driver)), "features linked")]
    bare = sum(1 for d in t.drivers if d.status == "unmeasurable")
    miss = r.count("missing") + r.count("silent")
    return [(str(miss), "event missing or silent" if miss == 1 else "events missing or silent"),
            (str(bare), "driver with no signal" if bare == 1 else "drivers with no signal"), (str(len(r.orphans)), "orphan events")]


def _lines(text: str, n: int, k: int) -> list[str]:
    from .common import wrap

    return wrap(text, n, k)
