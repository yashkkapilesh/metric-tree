# Contributing to metric-tree

Thanks for helping PMs connect features to outcomes. Contributions of every size are welcome:
an event alias your analytics tool uses, a new business-model template, a fix to the plate
layout, or a bug report with a few made-up lines that reproduce it.

## Dev setup

```bash
git clone https://github.com/yashkkapilesh/metric-tree && cd metric-tree
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
metric-tree --demo
```

Runtime code must stay **standard library only** (Python 3.10+). `pytest` and `ruff` are
dev-only. Node 20+ is optional; with it, a test syntax-checks the viewer script.

## Run the checks

```bash
ruff check .
python -m pytest -q
# if your change affects output, regenerate the committed examples and the viewer:
for ex in saas marketplace consumer-subscription ecommerce devtool; do
  ev=$(ls examples/$ex | grep '^events\.')
  (cd examples/$ex && metric-tree product.md --events $ev -q --out-dir output)
done
metric-tree --viewer web/index.html
```

If the HTML or card changes, refresh `docs/report.png` and `docs/card.png` (1280×800 and
1200×630 at device scale factor 2) with Playwright or any browser. To record a terminal demo,
run `vhs docs/demo.tape` ([vhs](https://github.com/charmbracelet/vhs)).

The bundled demos (`src/metric_tree/demo/`) are copies of `examples/*/product.md` and the
event files; a test fails if they drift.

## Project layout

| Module | What it does |
|---|---|
| `load.py` | Markdown description parsing, event schema parsing (JSON and CSV column aliases) |
| `text.py` | Event-name normalisation, the stemmer and synonyms |
| `templates.py`, `templates/*.json` | The business-model library |
| `engine.py` | Model choice, tree building, matching, orphans, features, finding, advice |
| `layout.py` | The herbarium plate as drawing primitives (shared by HTML, card and viewer) |
| `report/` | Text, Markdown, JSON, Mermaid, HTML report and SVG card |
| `viewer/` | Offline viewer sources |
| `llm.py` | Optional BYOK commentary |

## How to add a template (the main way to extend metric-tree)

1. Copy `src/metric_tree/templates/saas.json` to a new file with a new `id`.
2. Write the north star (`name`, `definition`, `formula`), 3 to 5 input metrics, 1 to 3
   drivers each, and 1 to 3 events per driver. Give every event the `aliases` you see in real
   tracking plans, and every driver `keywords` that features about it would use.
3. Add model `keywords` with weights (3 for words only this model uses, 1 for shared words).
4. Add a test in `tests/test_engine.py` with a two-line description that should pick it.

Teams can also keep private templates outside the package: `metric-tree --templates DIR`.

## How to add an event alias or schema column

Event aliases go in the template JSON. Column names for CSV and JSON schemas are in
`NAME_COLS` and `COUNT_COLS` in `load.py`; add a test in `tests/test_load.py`.

## Style

Small functions, type hints, no new dependencies, sentence case in all user-facing text.
