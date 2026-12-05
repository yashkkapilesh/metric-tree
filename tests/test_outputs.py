import json
import re

from metric_tree.badge import badge_url, color_for, message
from metric_tree.layout import plate, wrap_ident
from metric_tree.report import render
from metric_tree.report.card import render_svg
from metric_tree.report.common import fit_headline, truncate, wrap
from metric_tree.report.html import render_html
from metric_tree.report.mermaid import render_mermaid
from metric_tree.report.text import render_text

from helpers import EXAMPLES, NAMES, example, quick

EVIL = '<script>alert(1)</script>"&|x'


def evil_report():
    md = f"# {EVIL}\nNorth star: {EVIL}\nA saas tool.\n## Features\n- {EVIL}\n"
    return quick(md, f"event\n{EVIL}\nSign Up\n")


def test_html_is_self_contained_and_strict():
    html = render_html(example())
    assert "default-src 'none'" in html and "font-src data:" in html
    assert "<script" not in html
    assert not re.search(r"(src|href)=\"(https?:)?//(?!github\.com)", html)
    assert "data:font/woff2;base64," in html
    assert 'is <span class="hero">58%</span> measurable' in html
    assert "prefers-color-scheme:dark" in html and "data-theme=dark" in html


def test_everything_escapes_input():
    r = evil_report()
    for out in (render_html(r), render_svg(r)):
        assert "<script>alert" not in out and "&lt;script&gt;" in out
    md = render(r, "md")
    assert "<script>" not in md and "\\|x" in md
    mmd = render_mermaid(r)
    assert "<script>" not in mmd and '"&' not in mmd.replace('"]', "")


def test_svg_card_frame_and_fitting():
    svg = render_svg(example())
    assert svg.startswith('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" '
                          'viewBox="0 0 1200 630"')
    assert '<rect width="1200" height="630"' in svg
    assert "github.com/yashkkapilesh/metric-tree" in svg
    long = quick("# " + "Very long product name " * 6 + "\nNorth star: " + "Weekly huge "
                 * 12 + "\nsaas")
    assert "…" in render_svg(long)


def test_text_fitting_helpers():
    assert truncate("a  b   c", 10) == "a b c"
    assert truncate("abcdefghij", 5) == "abcd…"
    assert wrap("one two three four five", 9, 2) == ["one two", "three fo…"]
    size, lines = fit_headline("of the Weekly active teams tree is logged", 504, (48, 44), 2)
    assert size in (48, 44) and len(lines) == 2
    assert wrap_ident("subscription_cancelled", 110, 13) == ["subscription_", "cancelled"]


def _boxes(p):
    """Rough text boxes from plate primitives."""
    out = []
    for it in p["items"]:
        if it["t"] != "text":
            continue
        w = len(it["v"]) * it["z"] * (0.6 if it.get("m") else 0.56)
        x0 = {"start": it["x"], "end": it["x"] - w, "middle": it["x"] - w / 2}[it["a"]]
        out.append((x0, it["y"] - it["z"] * 0.8, x0 + w, it["y"] + it["z"] * 0.2, it["v"]))
    return out


def test_plate_labels_never_overlap_and_stay_inside():
    big_md = "# Big\nsaas\n"
    reports = [example(n) for n in NAMES] + [quick(big_md)]
    for r in reports:
        for mode in ("wide", "narrow", "card"):
            p = plate(r, mode)
            boxes = _boxes(p)
            for b in boxes:
                assert b[0] >= -1 and b[2] <= p["w"] + 1, (mode, b)
                assert b[3] <= p["h"]
            for i, a in enumerate(boxes):
                for b in boxes[i + 1:]:
                    overlap = a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
                    assert not overlap, (mode, a[4], b[4])


def test_plate_marks_status_by_shape():
    p = plate(example(), "wide")
    leaves = [it for it in p["items"] if it["t"] == "leaf" and it["s"] != "bud"]
    cuts = [it for it in p["items"] if it.get("c") == "cut"]
    r = example()
    assert len([x for x in leaves if x["s"] == "logged"]) >= r.count("logged")
    assert len(cuts) >= r.count("missing")


def test_terminal_fits_80_columns_and_respects_color():
    r = example()
    plain = render_text(r)
    assert max(len(line) for line in plain.splitlines()) <= 80
    assert "\033[" not in plain
    assert "\033[1;38;5;130m58%" in render_text(r, color=True)
    assert plain.splitlines()[2] == "Weekly active teams is 58% measurable"


def test_json_shape():
    data = json.loads(render(example(), "json"))
    assert data["summary"]["leaves"] == 19 and data["summary"]["logged"] == 11
    assert data["model"]["id"] == "saas"
    assert set(data["plate"]) == {"wide", "narrow"}
    assert data["badge"]["url"].startswith("https://img.shields.io/badge/")


def test_mermaid_structure():
    mmd = render_mermaid(example())
    assert mmd.startswith("flowchart TD\n  ns([\"Weekly active teams\"])")
    assert ":::missing" in mmd and "classDef logged" in mmd


def test_badge():
    r = example()
    assert message(r) == "58% measurable" and color_for(r) == "orange"
    assert badge_url(r).endswith("-orange")
    assert color_for(quick("# x\nsaas")) == "lightgrey"


def test_examples_are_up_to_date():
    for n in NAMES:
        r = example(n)
        out = EXAMPLES / n / "output"
        for fmt, ext in (("html", "html"), ("md", "md"), ("json", "json"), ("svg", "svg"),
                         ("text", "txt"), ("mermaid", "mmd")):
            assert (out / f"metric-tree.{ext}").read_text(encoding="utf-8") == render(r, fmt), (n, ext)
