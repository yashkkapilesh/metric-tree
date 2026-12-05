"""Self-contained HTML report (no JavaScript, strict CSP, light and dark).

Layout: a herbarium-paper band with the finding and key figures, then the plate (the tree as a
pressed specimen) on its sheet; then on white: what to log next, the full tree as a table,
features and their drivers, orphan events, why this business model, Mermaid, badge, method.
"""

from __future__ import annotations

from .. import __version__
from ..badge import badge_markdown, badge_url
from ..layout import plate
from ..models import Report
from .common import (
    MONO,
    REPO,
    SANS,
    TOOL,
    e,
    figures,
    font_face_css,
    plate_css,
    plate_label,
    plate_svg,
    plural,
)
from .mermaid import render_mermaid
from .presentation import enhance_report

CSP = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:"

LIGHT = {
    "paper": "#FFFFFF", "ink": "#111111", "ink-2": "#555555", "rule": "#E4E4E4",
    "field": "#F4EFE6", "field-ink-2": "#5C4E3D", "field-rule": "#D9CBB5",
    "sheet": "#FBF8F2", "sheet-edge": "#E2D6C2", "shadow": "#E3D7C3",
    "sepia": "#5B3A1E", "sepia-2": "#8A6B4E", "sepia-text": "#5B3A1E", "leaf": "#6E4A2A",
    "red": "#B3261E", "tape": "rgba(255,255,255,.62)", "tape-edge": "#D9CBB5",
    "focus": "#111111", "panel": "#FAF8F4",
}
DARK = {
    "paper": "#121212", "ink": "#F2F2F2", "ink-2": "#B9B9B9", "rule": "#2E2E2E",
    "field": "#1D1913", "field-ink-2": "#D4C6B2", "field-rule": "#3E3528",
    "sheet": "#17140F", "sheet-edge": "#3A3126", "shadow": "#0C0A07",
    "sepia": "#CFA57A", "sepia-2": "#9C8064", "sepia-text": "#E2B98E", "leaf": "#B98C60",
    "red": "#FF7A6E", "tape": "rgba(255,240,215,.10)", "tape-edge": "#4A4033",
    "focus": "#F2F2F2", "panel": "#1A1A1A",
}

STATUS_WORDS = {"logged": "logged", "silent": "in schema, never fired", "missing": "not logged",
                "unchecked": "not checked"}


def _vars(tokens: dict[str, str]) -> str:
    return ";".join(f"--{k}:{v}" for k, v in tokens.items())


def _css() -> str:
    dark = _vars(DARK)
    return font_face_css() + f"""
:root{{{_vars(LIGHT)};color-scheme:light}}
@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{{dark};color-scheme:dark}}}}
:root[data-theme=dark]{{{dark};color-scheme:dark}}
*,*::before,*::after{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%;text-size-adjust:100%}}
body{{margin:0;background:var(--paper);color:var(--ink);font:400 16px/1.55 {SANS};
-webkit-font-smoothing:antialiased;overflow-wrap:break-word}}
a{{color:inherit;text-underline-offset:3px;text-decoration-thickness:1px}}
a:focus-visible{{outline:2px solid var(--focus);outline-offset:2px;border-radius:2px}}
.mono,code{{font-family:{MONO};font-size:13px}}
.wrap{{width:min(1120px,100% - 2*max(5vw,16px));margin-inline:auto}}
.skip{{position:absolute;left:-9999px}}.skip:focus{{left:16px;top:16px;background:var(--paper);
padding:8px 12px;z-index:9}}
h1,h2,h3,p{{margin:0}}
h2{{font-size:24px;line-height:1.25;letter-spacing:-.01em;font-weight:700}}
h3{{font-size:16px;line-height:1.4;font-weight:700}}
.small{{font-size:13px;line-height:1.5;color:var(--ink-2)}}
.num{{font-variant-numeric:tabular-nums;text-align:right;white-space:nowrap}}
.band{{background:var(--field);padding:48px 0 64px;overflow:hidden}}
.lede{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,440px);gap:32px 64px;
align-items:end}}
.lede>*{{min-width:0}}
.meta{{font-size:13px;color:var(--field-ink-2);overflow-wrap:anywhere}}
h1{{font-size:52px;line-height:1.05;letter-spacing:-.02em;font-weight:800;margin:12px 0 20px;
max-width:18ch;text-wrap:balance}}
h1 .hero{{color:var(--sepia-text);white-space:nowrap}}
.context{{max-width:60ch}}
.figs{{display:grid;grid-template-columns:1fr 1fr;gap:0 32px;margin:0;padding:0}}
.figs div{{display:flex;flex-direction:column-reverse;justify-content:flex-end;padding:14px 0 16px;
border-top:1px solid var(--field-rule);min-width:0}}
.figs dd{{margin:0;font-size:44px;line-height:1;font-weight:800;letter-spacing:-.02em;
font-variant-numeric:tabular-nums}}
.figs dt{{font-size:13px;color:var(--field-ink-2);margin-top:8px}}
figure{{margin:0}}
.specimen{{margin-top:40px;background:var(--sheet);border:1px solid var(--sheet-edge);
box-shadow:6px 6px 0 var(--shadow);padding:24px 24px 16px}}
.specimen svg{{display:block;width:100%;height:auto}}
.specimen .narrow{{display:none}}
.specimen figcaption{{margin-top:12px;font-size:13px;color:var(--ink-2);max-width:72ch}}
{plate_css()}
main section{{padding:72px 0 0}}
.lead-in{{max-width:70ch;margin-top:8px;color:var(--ink-2)}}
.advice{{list-style:none;margin:24px 0 0;padding:0;display:grid;gap:0 48px;
grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr))}}
.advice li{{padding:16px 0 20px;border-top:1px solid var(--rule);min-width:0}}
.advice p{{margin-top:4px;color:var(--ink-2);max-width:62ch;overflow-wrap:anywhere}}
.scroll{{overflow-x:auto;margin-top:24px}}
table{{border-collapse:collapse;width:100%;font-size:13px;line-height:1.45}}
th,td{{text-align:left;padding:9px 12px 9px 0;border-bottom:1px solid var(--rule);vertical-align:top}}
th{{font-weight:600;color:var(--ink-2);border-bottom-color:var(--ink)}}
tr.mrow td{{padding-top:20px;font-size:16px;font-weight:700;border-bottom-color:var(--ink-2)}}
tr.mrow td small{{font-size:13px;font-weight:400;color:var(--ink-2);margin-left:8px}}
td.drv{{font-weight:600;min-width:150px}}
td.evn{{font-family:{MONO};overflow-wrap:anywhere}}
.st{{white-space:nowrap}}
.st-missing{{color:var(--red);font-weight:600}}.st-silent{{color:var(--ink-2);font-weight:600}}
.st-logged{{font-weight:600}}
.feat td:first-child{{max-width:52ch}}
.none{{color:var(--ink-2)}}
.method{{margin:24px 0 0;display:grid;grid-template-columns:minmax(0,220px) minmax(0,1fr);
gap:0 32px;max-width:960px}}
.method dt,.method dd{{padding:12px 0;border-top:1px solid var(--rule);margin:0}}
.method dt{{font-weight:600}}.method dd{{color:var(--ink-2);max-width:70ch}}
.snippet{{display:block;margin-top:16px;padding:12px 16px;background:var(--panel);
border:1px solid var(--rule);overflow-x:auto;white-space:pre;font-size:13px;line-height:1.5}}
.warn{{margin-top:16px;padding-left:20px;color:var(--ink-2);font-size:13px}}
.commentary{{max-width:70ch;margin-top:16px;white-space:pre-wrap}}
footer{{margin-top:96px;padding:24px 0 48px;border-top:1px solid var(--rule)}}
.lockup{{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:13px;align-items:baseline}}
.lockup b{{font-weight:700}}.lockup a{{color:var(--ink-2)}}
footer .small{{margin-top:8px;max-width:70ch}}
@media (max-width:1000px){{.lede{{grid-template-columns:minmax(0,1fr)}}}}
@media (max-width:720px){{
.specimen{{padding:12px 8px 12px;box-shadow:4px 4px 0 var(--shadow)}}
.specimen .wide{{display:none}}.specimen .narrow{{display:block}}
}}
@media (max-width:640px){{
.band{{padding:32px 0 40px}}
h1{{font-size:40px}}
.figs dd{{font-size:36px}}.figs{{gap:0 20px}}
.method{{grid-template-columns:minmax(0,1fr)}}.method dd{{border-top:0;padding-top:0}}
main section{{padding-top:56px}}
}}
"""


def _title_html(r: Report) -> str:
    title, hero = r.title, r.hero
    if hero and hero in title:
        i = title.index(hero)
        return e(title[:i]) + f'<span class="hero">{e(hero)}</span>' + e(title[i + len(hero):])
    return e(title)


def _meta(r: Report) -> str:
    srcs = " and ".join(f'<span class="mono">{e(s)}</span>' for s in r.sources)
    return f"{e(r.product)}: {e(r.model_name)} metric tree from {srcs}"


def _plate(r: Report) -> str:
    label = plate_label(r)
    if r.has_schema:
        cap = ("Each branch is an input metric, each twig a driver, each leaf an event. Solid "
               "leaves are logged; outline leaves are in the schema but never fired; bare stalks "
               "with a red cut are events nobody logs yet.")
    else:
        cap = ("Each branch is an input metric, each twig a driver, each dashed leaf an event to "
               "log. Add --events to check them against your schema.")
    return (f'<figure class="specimen">{plate_svg(plate(r, "wide"), label, "wide")}'
            f'{plate_svg(plate(r, "narrow"), label, "narrow")}'
            f"<figcaption>{e(cap)}</figcaption></figure>")


def _tree_table(r: Report) -> str:
    rows = []
    for m in r.tree.metrics:
        sub = (f"{m.logged} of {len(m.leaves)} logged" if r.has_schema
               else f"{len(m.leaves)} events")
        rows.append(f'<tr class="mrow"><td colspan="4">{e(m.name)}<small>{e(sub)} · '
                    f"{e(m.definition)}</small></td></tr>")
        for d in m.drivers:
            for i, x in enumerate(d.leaves):
                drv = (f'<td class="drv" rowspan="{len(d.leaves)}">{e(d.name)}</td>' if i == 0
                       else "")
                found = ""
                if x.match:
                    found = f'<span class="mono">{e(x.match)}</span>'
                    if x.kind != "exact":
                        found += f' <span class="small">({e(x.kind)})</span>'
                    if x.count is not None:
                        found += f' <span class="small">{x.count:,.0f} in period</span>'
                rows.append(f'<tr>{drv}<td class="evn">{e(x.name)}</td>'
                            f'<td class="st st-{x.status}">{e(STATUS_WORDS[x.status])}</td>'
                            f"<td>{found or '<span class=none>–</span>'}</td></tr>")
    return ('<div class="scroll"><table><thead><tr><th>Driver</th><th>Event (leaf)</th>'
            "<th>Status</th><th>Matched in your schema</th></tr></thead><tbody>"
            + "".join(rows) + "</tbody></table></div>")


def _features(r: Report) -> str:
    if not r.features:
        return ""
    rows = "".join(
        f"<tr><td>{e(f.text)}</td><td>{e(f.driver) if f.driver else '<span class=st-missing>no driver</span>'}</td>"
        f"<td>{e(f.metric) if f.metric else '–'}</td></tr>" for f in r.features)
    linked = sum(1 for f in r.features if f.driver)
    return f"""<section aria-labelledby="feat">
<h2 id="feat">Features and the metric they move</h2>
<p class="lead-in">{linked} of {len(r.features)} features in the description map to a driver
by the words they share. A feature with no driver has no path to the north star yet.</p>
<div class="scroll"><table class="feat"><thead><tr><th>Feature</th><th>Driver</th>
<th>Input metric</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>"""


def _orphans(r: Report) -> str:
    if not r.orphans:
        return ""
    rows = "".join(
        f'<tr><td class="evn">{e(o.name)}</td><td class="num">'
        f'{"–" if o.count is None else f"{o.count:,.0f}"}</td>'
        f"<td>{e(o.suggestion) if o.suggestion else '<span class=none>no obvious home</span>'}</td></tr>"
        for o in r.orphans)
    return f"""<section aria-labelledby="orph">
<h2 id="orph">Logged events that feed no metric</h2>
<p class="lead-in">{plural(len(r.orphans), 'event is', 'events are')} in your schema but not on
the tree. Attach them to a driver in a custom template, or stop paying to collect them.</p>
<div class="scroll"><table><thead><tr><th>Event</th><th class="num">Volume</th>
<th>Closest driver</th></tr></thead><tbody>{rows}</tbody></table></div>
</section>"""


def _models(r: Report) -> str:
    rows = []
    for s in r.scores:
        hits = ", ".join(f"{h} ×{n}" for h, n in s.hits[:6]) or "–"
        mark = " (chosen)" if s.id == r.model_id else ""
        rows.append(f"<tr><td>{e(s.name)}{mark}</td><td class=\"num\">{s.score:g}</td>"
                    f"<td>{e(hits)}</td></tr>")
    return ('<div class="scroll"><table><thead><tr><th>Template</th><th class="num">Score</th>'
            "<th>Strongest signals</th></tr></thead><tbody>" + "".join(rows)
            + "</tbody></table></div>")


def _method() -> str:
    items = [
        ("Business model", "Each template has weighted keywords. Their hits in the description "
         "(stemmed, at most 3 per keyword) plus half a point per schema event that matches one "
         "of the template's events give a score; the highest wins. 'Business model:' in the "
         "description or --model overrides it."),
        ("Matching", "A leaf is logged when a schema event has its name or an alias after "
         "normalising case and separators ('Order Completed' = order_completed), the same "
         "stemmed words in any order, or at least two thirds of its words."),
        ("Silent", "Matched, but the schema gives a volume of 0 for the period."),
        ("Measurable", "Logged leaves divided by all leaves. A driver with no logged leaf has "
         "no signal; a metric is only as measurable as its drivers."),
        ("Features", "Bullets under a Features, Roadmap, Scope or Bets heading, linked to the "
         "driver whose keywords and words they share most (keywords count twice; a link needs "
         "two points)."),
    ]
    return '<dl class="method">' + "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in items) \
        + "</dl>"


@enhance_report
def render_html(r: Report) -> str:
    figs = '<dl class="figs">' + "".join(f"<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>"
                                         for v, k in figures(r)) + "</dl>"
    advice = "".join(f"<li><h3>{e(h)}</h3><p>{e(t)}</p></li>" for h, t in r.advice)
    t = r.tree
    llm = ""
    if r.llm_note:
        llm = (f'<section aria-labelledby="llm"><h2 id="llm">Commentary</h2>'
               f'<p class="lead-in">{e(r.llm_note)}</p>'
               f'<p class="commentary">{e(r.llm_commentary)}</p></section>')
    warnings = ""
    if r.warnings:
        warnings = ('<section aria-labelledby="warn"><h2 id="warn">Warnings</h2><ul class="warn">'
                    + "".join(f"<li>{e(w)}</li>" for w in r.warnings) + "</ul></section>")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light dark">
<title>{e(r.title)}: metric-tree</title>
<style>{_css()}</style>
</head>
<body>
<a class="skip" href="#next">Skip to what to log next</a>
<header class="band">
<div class="wrap">
<div class="lede">
<div>
<p class="meta">{_meta(r)}</p>
<h1>{_title_html(r)}</h1>
<p class="context">{e(r.context)}</p>
</div>
{figs}
</div>
{_plate(r)}
</div>
</header>
<main class="wrap">
<section aria-labelledby="next">
<h2 id="next">What to log next</h2>
<ul class="advice">{advice}</ul>
</section>
<section aria-labelledby="tree">
<h2 id="tree">The tree, leaf by leaf</h2>
<p class="lead-in"><b>{e(t.name)}</b>: {e(t.definition)}. Formula: {e(t.formula)}.</p>
{_tree_table(r)}
</section>
{_features(r)}
{_orphans(r)}
<section aria-labelledby="model">
<h2 id="model">Why {e(r.model_name)}</h2>
<p class="lead-in">Chosen by {e(r.chosen_by)}. Scores for every template in the library:</p>
{_models(r)}
</section>
{llm}
<section aria-labelledby="mmd">
<h2 id="mmd">Mermaid</h2>
<p class="lead-in">Paste into any Markdown file on GitHub, Notion or a docs site to render the
tree.</p>
<code class="snippet">{e(render_mermaid(r))}</code>
</section>
<section aria-labelledby="how">
<h2 id="how">How it works</h2>
<p class="lead-in">Rules and word matching, no model. Same files, same tree, every run.</p>
{_method()}
</section>
<section aria-labelledby="badge">
<h2 id="badge">Badge</h2>
<code class="snippet">{e(badge_markdown(r))}</code>
<p class="small" style="margin-top:8px;overflow-wrap:anywhere">Image URL:
<span class="mono">{e(badge_url(r))}</span></p>
</section>
{warnings}
</main>
<footer class="wrap">
<p class="lockup"><b>{TOOL}</b><span>Part of the PM tools family</span>
<a href="https://{REPO}">{REPO}</a></p>
<p class="small">Generated locally by metric-tree {e(__version__)}. This file has no
JavaScript and loads nothing from the network.</p>
</footer>
</body>
</html>
"""
