"""Small builders shared by the tests."""

from __future__ import annotations

from pathlib import Path

from metric_tree.engine import analyze
from metric_tree.load import load_description, load_events, parse_description, parse_events
from metric_tree.models import Report
from metric_tree.templates import library

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"
NAMES = ("saas", "marketplace", "consumer-subscription", "ecommerce", "devtool")


def events_file(name: str) -> Path:
    return next(p for p in sorted((EXAMPLES / name).iterdir()) if p.name.startswith("events."))


def example(name: str = "saas") -> Report:
    ev = events_file(name)
    return analyze(load_description(EXAMPLES / name / "product.md"), load_events(ev), library(),
                   events_source=ev.name)


def quick(md: str, events: str | None = None, source: str = "events.csv", **kw) -> Report:
    evs = parse_events(events, source) if events is not None else None
    return analyze(parse_description(md), evs, library(), events_source=source if evs else "",
                   **kw)
