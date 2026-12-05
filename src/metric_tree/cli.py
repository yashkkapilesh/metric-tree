"""Command-line interface: ``metric-tree product.md --events events.csv``."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from . import __version__
from .badge import badge_markdown
from .engine import analyze
from .load import InputError, load_description, load_events
from .models import Report
from .report import FORMATS, render
from .templates import library, load_file

DEMO_DIR = Path(__file__).parent / "demo"
DEMOS = ("saas", "marketplace", "consumer-subscription", "ecommerce", "devtool")

EPILOG = """examples:
  metric-tree --demo                                  keyless demo (B2B SaaS example)
  metric-tree --demo marketplace                      other bundled examples: """ + ", ".join(DEMOS[1:]) + """
  metric-tree product.md                              the tree and the events to log
  metric-tree product.md --events events.csv          check the tree against your schema
  metric-tree product.md --events plan.json --out-dir metric-tree
  metric-tree product.md --events events.csv --fail-under 80
  metric-tree --list-models
  metric-tree --viewer viewer.html                    write the offline web viewer

exit codes: 0 ok, 1 gate failed (--fail-under), 2 usage or input error
"""


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="metric-tree",
        description="North-star decomposition for PMs: turn a product description into a "
                    "metric tree (north star, input metrics, drivers, events) from a library "
                    "of business-model templates, and check every leaf against your event "
                    "schema. Deterministic, local, stdlib-only.",
        epilog=EPILOG, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("description", nargs="?", help="product description (Markdown)")
    p.add_argument("-e", "--events", metavar="FILE",
                   help="event schema: JSON (list, object, tracking plan) or CSV export")
    p.add_argument("-f", "--format", choices=FORMATS, default="text", help="stdout format")
    p.add_argument("-o", "--output", metavar="FILE", help="write the --format output to FILE")
    p.add_argument("--out-dir", metavar="DIR",
                   help="write HTML, Markdown, JSON, Mermaid, SVG card, text and badge into DIR")
    p.add_argument("--model", default="auto",
                   help="business-model template id (default: chosen by keyword score)")
    p.add_argument("--tree", metavar="FILE", help="use your own tree (template JSON)")
    p.add_argument("--templates", metavar="DIR", help="add or override templates from DIR")
    p.add_argument("--north-star", metavar="NAME", help="rename the north star")
    p.add_argument("--list-models", action="store_true", help="list the template library")
    p.add_argument("--fail-under", type=float, metavar="PCT",
                   help="exit 1 if less than PCT%% of leaves are logged")
    p.add_argument("--summary", metavar="FILE",
                   help="append the Markdown report to FILE (e.g. $GITHUB_STEP_SUMMARY)")
    p.add_argument("--viewer", metavar="FILE",
                   help="write the self-contained offline web viewer to FILE")
    p.add_argument("--llm", action="store_true",
                   help="optional BYOK commentary (sends tree names, orphans and features)")
    p.add_argument("--provider", choices=("auto", "anthropic", "openai", "ollama"),
                   default="auto", help="LLM provider (default: from env vars)")
    p.add_argument("--llm-model", dest="llm_model",
                   help="LLM model name (or env METRIC_TREE_MODEL)")
    p.add_argument("--demo", nargs="?", const="saas", choices=DEMOS, metavar="EXAMPLE",
                   help="run on a bundled example (no key, no network)")
    p.add_argument("--no-color", action="store_true", help="disable ANSI colours")
    p.add_argument("-q", "--quiet", action="store_true", help="only print errors and gate result")
    p.add_argument("--version", action="version", version=f"metric-tree {__version__}")
    return p


def _write(path: str | Path, text: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def write_out_dir(report: Report, out_dir: str, stem: str = "metric-tree") -> None:
    root = Path(out_dir)
    for fmt, ext in (("html", "html"), ("md", "md"), ("json", "json"), ("svg", "svg"),
                     ("text", "txt"), ("mermaid", "mmd")):
        _write(root / f"{stem}.{ext}", render(report, fmt))
    _write(root / f"{stem}.badge.md", badge_markdown(report) + "\n")


def demo_paths(name: str) -> tuple[str, str]:
    d = DEMO_DIR / name
    ev = next(p for p in sorted(d.iterdir()) if p.name.startswith("events."))
    return str(d / "product.md"), str(ev)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    err = lambda m: print(f"metric-tree: error: {m}", file=sys.stderr)  # noqa: E731
    try:
        lib = library(args.templates)
    except (InputError, OSError) as exc:
        err(exc)
        return 2
    if args.list_models:
        for t in lib:
            n = sum(len(d["events"]) for m in t["metrics"] for d in m["drivers"])
            print(f"{t['id']:<24}{t['name']:<24}{t['north_star']['name']} ({n} events)")
        return 0
    if args.viewer:
        from .viewer import build_viewer

        _write(args.viewer, build_viewer())
        if not args.quiet:
            print(f"metric-tree: wrote the offline viewer to {args.viewer}", file=sys.stderr)
        if not (args.description or args.demo):
            return 0
    if args.demo:
        args.description, args.events = demo_paths(args.demo)
    if not args.description:
        parser.print_usage(sys.stderr)
        err("give a product description (Markdown) or try `metric-tree --demo`")
        return 2
    try:
        desc = load_description(args.description)
        if args.north_star:
            desc.north_star = " ".join(args.north_star.split())[:80]
        events = load_events(args.events) if args.events else None
        custom = load_file(args.tree) if args.tree else None
        report = analyze(desc, events, lib, args.model, custom,
                         Path(args.events).name if args.events else "")
    except (InputError, OSError, ValueError) as exc:
        err(exc)
        return 2
    if args.llm:
        from .llm import LLMError, apply_llm

        try:
            apply_llm(report, args.provider, args.llm_model,
                      notify=(lambda _m: None) if args.quiet else None)
        except LLMError as exc:
            err(exc)
            return 2
    color = (not args.no_color and not os.environ.get("NO_COLOR") and sys.stdout.isatty()
             and not args.output)
    output = render(report, args.format, color=color)
    if args.output:
        _write(args.output, output)
    elif not args.quiet:
        sys.stdout.write(output)
    if args.out_dir:
        write_out_dir(report, args.out_dir)
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as fh:
            fh.write(render(report, "md"))
    if args.fail_under is not None:
        m = report.measurability
        if m is None:
            err("--fail-under needs --events")
            return 2
        if m * 100 < args.fail_under:
            print(f"metric-tree: gate failed: {m * 100:.0f}% measurable < {args.fail_under:g}%",
                  file=sys.stderr)
            return 1
    return 0
