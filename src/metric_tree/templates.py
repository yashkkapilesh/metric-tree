"""The business-model template library. Each template is a JSON file:

``{"id", "name", "keywords": {word or phrase: weight}, "north_star": {...},
"metrics": [{"id", "name", "definition", "drivers": [{"id", "name", "keywords": [...],
"events": [{"name", "aliases": [...]}]}]}]}``

Bundled templates live in ``templates/``; ``--templates DIR`` adds or overrides by id.
"""

from __future__ import annotations

import json
from importlib import resources
from pathlib import Path
from typing import Any

from .load import InputError

MAX_TEMPLATE = 512 * 1024


def validate(t: Any, where: str = "template") -> dict[str, Any]:
    def need(cond: bool, msg: str) -> None:
        if not cond:
            raise InputError(f"{where}: {msg}")

    need(isinstance(t, dict), "must be a JSON object")
    for k in ("id", "name", "north_star", "metrics"):
        need(k in t, f"missing '{k}'")
    need(isinstance(t["north_star"], dict) and t["north_star"].get("name"),
         "north_star needs a name")
    need(isinstance(t["metrics"], list) and t["metrics"], "needs at least one metric")
    for m in t["metrics"]:
        need(isinstance(m, dict) and m.get("name") and isinstance(m.get("drivers"), list)
             and m["drivers"], "each metric needs a name and drivers")
        for d in m["drivers"]:
            need(isinstance(d, dict) and d.get("name") and isinstance(d.get("events"), list)
                 and d["events"], f"driver in '{m['name']}' needs a name and events")
            for e in d["events"]:
                need(isinstance(e, dict) and e.get("name"), "each event needs a name")
    t.setdefault("keywords", {})
    t.setdefault("order", 99)
    return t


def bundled() -> list[dict[str, Any]]:
    root = resources.files("metric_tree").joinpath("templates")
    out = [validate(json.loads(f.read_text(encoding="utf-8")), f.name)
           for f in root.iterdir() if f.name.endswith(".json")]
    return sorted(out, key=lambda t: (t["order"], t["id"]))


def load_file(path: str | Path) -> dict[str, Any]:
    p = Path(path)
    if p.stat().st_size > MAX_TEMPLATE:
        raise InputError(f"{p.name} is larger than 512 KiB")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise InputError(f"{p.name} is not valid JSON: {exc.msg}") from None
    return validate(data, p.name)


def library(extra_dir: str | Path | None = None) -> list[dict[str, Any]]:
    lib = {t["id"]: t for t in bundled()}
    if extra_dir:
        d = Path(extra_dir)
        if not d.is_dir():
            raise InputError(f"no such templates folder: {extra_dir}")
        for f in sorted(d.glob("*.json")):
            t = load_file(f)
            lib[t["id"]] = t
    return sorted(lib.values(), key=lambda t: (t["order"], t["id"]))
