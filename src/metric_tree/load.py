"""Read the product description (Markdown) and the event schema (JSON or CSV).

Inputs are untrusted: size-capped, parsed with ``json`` and ``csv`` only, never evaluated.
"""

from __future__ import annotations

import csv
import io
import json
import re
from pathlib import Path

from .models import Description, SchemaEvent
from .text import normalize_event

MAX_DESC = 1024 * 1024
MAX_SCHEMA = 5 * 1024 * 1024
MAX_EVENTS = 5000
MAX_FEATURES = 40

NAME_COLS = ("event", "event_name", "name", "event_type", "key", "event_key", "action")
COUNT_COLS = ("count", "volume", "volume_30_days", "volume_30d", "events_30d", "last_30_days",
              "30_day_volume", "30d_volume", "total", "events", "occurrences", "volume_last_30_days")
DESC_COLS = ("description", "desc", "definition", "notes")
FEATURE_HEAD = re.compile(r"feature|capabilit|what (it|we) (do|does|will|build)|build|scope|roadmap|"
                          r"initiative|bets?\b|launch", re.I)
KV = re.compile(r"^\s*(?:[-*]\s*)?\**(north[ -]?star(?: metric)?|business model|model|product)"
                r"\**\s*:\s*\**(.+?)\**\s*$", re.I)


class InputError(ValueError):
    pass


def _read(path: str | Path, cap: int) -> str:
    p = Path(path)
    if not p.is_file():
        raise InputError(f"no such file: {path}")
    if p.stat().st_size > cap:
        raise InputError(f"{p.name} is larger than {cap // 1024 // 1024 or 1} MiB")
    return p.read_text(encoding="utf-8-sig", errors="replace")


def _plain(text: str) -> str:
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[*_]{1,3}([^*_]+)[*_]{1,3}", r"\1", text)
    return " ".join(text.split())


def parse_description(text: str, source: str = "product.md") -> Description:
    text = text[:MAX_DESC]
    name, ns, model = "", "", ""
    features: list[str] = []
    in_features = False
    for raw in text.splitlines():
        line = raw.rstrip()
        h = re.match(r"^(#{1,6})\s+(.*)$", line)
        if h:
            title = _plain(h.group(2))
            if len(h.group(1)) == 1 and not name:
                name = title
            in_features = bool(FEATURE_HEAD.search(title))
            continue
        kv = KV.match(line)
        if kv:
            key, val = kv.group(1).lower(), _plain(kv.group(2))
            if key.startswith("north"):
                ns = ns or val
            elif "model" in key:
                model = model or val
            elif key == "product" and not name:
                name = val
            continue
        item = re.match(r"^\s{0,3}(?:[-*+]|\d+[.)])\s+(.*)$", line)
        if in_features and item and len(features) < MAX_FEATURES:
            f = _plain(item.group(1))
            if f:
                features.append(f[:160])
    return Description(name=(name or "Your product")[:80], text=text, source=source,
                       north_star=ns[:80], model=model[:40], features=features)


def load_description(path: str | Path) -> Description:
    return parse_description(_read(path, MAX_DESC), Path(path).name)


def _num(v: object) -> float | None:
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip().replace(",", "").replace("_", "")
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*([kKmM]?)", s)
    if not m:
        return None
    mult = {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1)
    return float(m.group(1)) * mult


def _col(header: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", header.lower()).strip("_")


def _event(name: object, count: object = None, desc: object = "") -> SchemaEvent | None:
    n = " ".join(str(name or "").split())[:120]
    key = normalize_event(n)
    if not key:
        return None
    return SchemaEvent(name=n, key=key, count=_num(count), description=str(desc or "")[:200])


def _from_obj(obj: dict, name: object = None) -> SchemaEvent | None:
    low = {_col(str(k)): v for k, v in obj.items()}
    if name is None:
        name = next((low[c] for c in NAME_COLS if low.get(c)), None)
    count = next((low[c] for c in COUNT_COLS if c in low), None)
    desc = next((low[c] for c in DESC_COLS if c in low), "")
    return _event(name, count, desc)


def parse_events_json(text: str) -> list[SchemaEvent]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InputError(f"event schema is not valid JSON: {exc.msg} (line {exc.lineno})") from None
    if isinstance(data, dict):
        rules = data.get("rules")
        if isinstance(rules, dict) and "events" in rules:
            data = rules["events"]
        elif "events" in data:
            data = data["events"]
    out: list[SchemaEvent] = []
    if isinstance(data, dict):
        for k, v in data.items():
            ev = _from_obj(v, k) if isinstance(v, dict) else _event(k, v if not isinstance(v, (list, dict)) else None)
            if ev:
                out.append(ev)
    elif isinstance(data, list):
        for item in data:
            ev = _from_obj(item) if isinstance(item, dict) else _event(item)
            if ev:
                out.append(ev)
    else:
        raise InputError("event schema JSON must be a list or an object of events")
    return out


def parse_events_csv(text: str) -> list[SchemaEvent]:
    sample = text[:4096]
    delim = "\t" if sample.count("\t") > sample.count(",") else (
        ";" if sample.count(";") > sample.count(",") else ",")
    rows = list(csv.reader(io.StringIO(text), delimiter=delim))
    if not rows:
        return []
    head = [_col(h) for h in rows[0]]
    ni = next((head.index(c) for c in NAME_COLS if c in head), None)
    if ni is None:  # no header: first column is the name
        ni, start = 0, 0
        ci = next((i for i, v in enumerate(rows[0]) if i and _num(v) is not None), None)
        di = None
    else:
        start = 1
        ci = next((head.index(c) for c in COUNT_COLS if c in head), None)
        di = next((head.index(c) for c in DESC_COLS if c in head), None)
    out = []
    for row in rows[start:]:
        if len(row) <= ni:
            continue
        ev = _event(row[ni], row[ci] if ci is not None and ci < len(row) else None,
                    row[di] if di is not None and di < len(row) else "")
        if ev:
            out.append(ev)
    return out


def parse_events(text: str, source: str = "events") -> list[SchemaEvent]:
    stripped = text.lstrip()
    events = (parse_events_json(text) if source.lower().endswith(".json") or
              stripped[:1] in "[{" else parse_events_csv(text))
    seen: dict[str, SchemaEvent] = {}
    for ev in events:  # first spelling wins; counts of duplicates add up
        if ev.key in seen:
            if ev.count is not None:
                seen[ev.key].count = (seen[ev.key].count or 0) + ev.count
        else:
            seen[ev.key] = ev
    if len(seen) > MAX_EVENTS:
        raise InputError(f"event schema has more than {MAX_EVENTS} events")
    return list(seen.values())


def load_events(path: str | Path) -> list[SchemaEvent]:
    return parse_events(_read(path, MAX_SCHEMA), Path(path).name)
