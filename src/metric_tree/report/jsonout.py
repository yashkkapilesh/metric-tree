"""JSON output. Includes the plate primitives so the web viewer can draw the same picture."""

from __future__ import annotations

import json
from typing import Any

from .. import __version__
from ..badge import badge_markdown, badge_url, message
from ..layout import plate, sheet_id
from ..models import Report


def report_dict(r: Report, plates: bool = True) -> dict[str, Any]:
    t = r.tree
    data: dict[str, Any] = {
        "tool": "metric-tree", "version": __version__,
        "product": r.product, "sources": r.sources, "sheet": sheet_id(r),
        "model": {"id": r.model_id, "name": r.model_name, "chosen_by": r.chosen_by,
                  "scores": [{"id": s.id, "name": s.name, "score": s.score,
                              "signals": [list(h) for h in s.hits]} for s in r.scores]},
        "finding": r.title, "hero": r.hero, "context": r.context,
        "summary": {
            "leaves": len(t.leaves), "logged": r.count("logged"), "silent": r.count("silent"),
            "missing": r.count("missing"), "unchecked": r.count("unchecked"),
            "measurability": None if r.measurability is None else round(r.measurability, 4),
            "metrics": len(t.metrics), "drivers": len(t.drivers),
            "unmeasurable_drivers": sum(1 for d in t.drivers if d.status == "unmeasurable"),
            "schema_events": r.schema_count if r.has_schema else None,
            "orphans": len(r.orphans),
            "features": len(r.features),
            "unlinked_features": sum(1 for f in r.features if not f.driver),
        },
        "tree": {"id": t.id, "name": t.name, "definition": t.definition, "formula": t.formula,
                 "metrics": [{"id": m.id, "name": m.name, "definition": m.definition,
                              "status": m.status, "logged": m.logged, "leaves": len(m.leaves),
                              "drivers": [{"id": d.id, "name": d.name, "status": d.status,
                                           "features": d.features,
                                           "events": [{"name": x.name, "status": x.status,
                                                       "match": x.match or None,
                                                       "match_kind": x.kind or None,
                                                       "count": x.count}
                                                      for x in d.leaves]}
                                          for d in m.drivers]} for m in t.metrics]},
        "orphans": [{"event": o.name, "count": o.count, "suggested_driver": o.suggestion or None}
                    for o in r.orphans],
        "features": [{"text": f.text, "driver": f.driver or None, "metric": f.metric or None}
                     for f in r.features],
        "advice": [{"title": h, "detail": d} for h, d in r.advice],
        "warnings": r.warnings,
        "badge": {"message": message(r), "url": badge_url(r), "markdown": badge_markdown(r)},
    }
    if r.llm_commentary:
        data["llm"] = {"note": r.llm_note, "commentary": r.llm_commentary}
    if plates:
        data["plate"] = {"wide": plate(r, "wide"), "narrow": plate(r, "narrow")}
    return data


def render_json(r: Report) -> str:
    return json.dumps(report_dict(r), ensure_ascii=False, indent=1) + "\n"
