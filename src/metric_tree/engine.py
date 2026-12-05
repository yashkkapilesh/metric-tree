"""The deterministic core.

1. Choose a business model: keyword weights from each template counted in the description
   (stemmed words and phrases, each capped at 3 hits) plus half a point per schema event that
   exactly matches one of the template's events (capped at 6 points). Highest score wins; ties
   go to the library order. ``Business model:`` in the description or ``--model`` overrides.
2. Build the tree: north star -> input metrics -> drivers -> events (leaves).
3. Match every leaf to the event schema: exact name or alias (1.0), the same stemmed words in
   any order (0.9), or a token Jaccard of at least 2/3 (0.8 x Jaccard). A matched event with
   a count of 0 is *silent*; no match is *missing*.
4. Schema events that match no leaf are orphans; each gets the driver whose vocabulary it
   overlaps most as a suggestion.
5. Features from the description are linked to the driver whose vocabulary they overlap most
   (driver keywords count 2, other driver words 1; a link needs 2 points).
"""

from __future__ import annotations

import re
from typing import Any

from .models import (
    Description,
    Driver,
    Feature,
    Leaf,
    Metric,
    ModelScore,
    Orphan,
    Report,
    SchemaEvent,
    Tree,
)
from .text import content_stems, event_tokens, normalize_event, stem, words

CAP = 3
EVENT_POINTS = 0.5
EVENT_CAP = 6.0
FEATURE_MIN = 2
# Verb stems that say nothing about where an orphan event belongs.
GENERIC = frozenset({"open", "view", "click", "creat", "start", "complet", "add", "updat", "sent",
                     "send", "submit", "chang", "show", "toggl", "appli", "perform", "edit",
                     "delet", "clos", "select", "load", "fail", "succe"})


def score_models(desc: Description, events: list[SchemaEvent],
                 lib: list[dict[str, Any]]) -> list[ModelScore]:
    toks = [stem(w) for w in words(desc.text)]
    flat = " " + " ".join(words(desc.text)) + " "
    keys = {e.key for e in events}
    out = []
    for t in lib:
        score, hits = 0.0, []
        for kw, weight in t.get("keywords", {}).items():
            kw_words = words(kw)
            if len(kw_words) > 1 or "-" in kw:
                n = flat.count(" " + " ".join(kw_words) + " ")
            else:
                s = stem(kw)
                n = sum(1 for x in toks if x == s)
            if n:
                hits.append((kw, min(n, CAP)))
                score += float(weight) * min(n, CAP)
        ev_hits = 0
        for m in t["metrics"]:
            for d in m["drivers"]:
                for e in d["events"]:
                    names = {normalize_event(e["name"]), *(normalize_event(a)
                                                           for a in e.get("aliases", []))}
                    if names & keys:
                        ev_hits += 1
        if ev_hits:
            hits.append(("matching events", ev_hits))
            score += min(EVENT_CAP, EVENT_POINTS * ev_hits)
        hits.sort(key=lambda h: (-h[1], h[0]))
        out.append(ModelScore(t["id"], t["name"], round(score, 2), hits))
    order = {t["id"]: i for i, t in enumerate(lib)}
    return sorted(out, key=lambda s: (-s.score, order[s.id]))


def _find_model(name: str, lib: list[dict[str, Any]]) -> dict[str, Any] | None:
    key = normalize_event(name)
    for t in lib:
        if key in (t["id"], normalize_event(t["name"])):
            return t
    for t in lib:  # loose: "two-sided marketplace" -> marketplace
        if t["id"] in key or normalize_event(t["name"]) in key:
            return t
    return None


def build_tree(t: dict[str, Any], north_star: str = "") -> Tree:
    ns = t["north_star"]
    metrics = []
    for m in t["metrics"]:
        drivers = [Driver(id=d.get("id") or normalize_event(d["name"]), name=d["name"],
                          keywords=list(d.get("keywords", [])),
                          leaves=[Leaf(name=normalize_event(e["name"]),
                                       aliases=[normalize_event(a) for a in e.get("aliases", [])])
                                  for e in d["events"]])
                   for d in m["drivers"]]
        metrics.append(Metric(id=m.get("id") or normalize_event(m["name"]), name=m["name"],
                              definition=m.get("definition", ""), drivers=drivers))
    return Tree(id=ns.get("id", "north_star"), name=north_star or ns["name"],
                definition=ns.get("definition", ""), formula=ns.get("formula", ""),
                metrics=metrics)


def match_leaf(leaf: Leaf, events: list[SchemaEvent]) -> tuple[SchemaEvent | None, str, float]:
    names = {leaf.name, *leaf.aliases}
    for ev in events:
        if ev.key in names:
            return ev, "exact", 1.0
    toks = event_tokens(leaf.name)
    alias_toks = [event_tokens(a) for a in leaf.aliases]
    best: tuple[SchemaEvent | None, str, float] = (None, "", 0.0)
    for ev in events:
        et = event_tokens(ev.key)
        if et == toks or et in alias_toks:
            return ev, "same words", 0.9
        if {x for x in et if x.isdigit()} != {x for x in toks if x.isdigit()}:
            continue  # v1 and v2 events are different events
        j = len(et & toks) / len(et | toks) if et | toks else 0.0
        if j >= 2 / 3 and 0.8 * j > best[2]:
            best = (ev, "similar", round(0.8 * j, 3))
    return best


def _vocab(d: Driver) -> tuple[set[str], set[str]]:
    strong = {stem(k) for k in d.keywords for k in words(k)}
    weak = content_stems(d.name)
    for leaf in d.leaves:
        weak |= event_tokens(leaf.name)
    return strong, weak - strong


def best_driver(text_stems: set[str], tree: Tree, minimum: int) -> tuple[Driver | None, Metric | None]:
    best, best_m, top = None, None, 0
    for m in tree.metrics:
        for d in m.drivers:
            strong, weak = _vocab(d)
            s = 2 * len(text_stems & strong) + len(text_stems & weak)
            if s > top:
                best, best_m, top = d, m, s
    return (best, best_m) if top >= minimum else (None, None)


def analyze(desc: Description, events: list[SchemaEvent] | None, lib: list[dict[str, Any]],
            model: str = "auto", custom: dict[str, Any] | None = None,
            events_source: str = "") -> Report:
    has_schema = events is not None
    events = events or []
    warnings: list[str] = []
    scores = score_models(desc, events, lib)
    if custom is not None:
        tmpl, chosen = custom, "custom tree file"
    elif model and model != "auto":
        tmpl = _find_model(model, lib)
        if tmpl is None:
            raise ValueError(f"unknown model '{model}'; try one of: "
                             + ", ".join(t["id"] for t in lib))
        chosen = "--model flag"
    elif desc.model and _find_model(desc.model, lib):
        tmpl, chosen = _find_model(desc.model, lib), "stated in the description"
    else:
        tmpl = next(t for t in lib if t["id"] == scores[0].id)
        chosen = "keyword score"
        if scores[0].score == 0:
            chosen = "default (no keywords matched)"
            warnings.append("No business-model keywords found; using the first template. "
                            "Add 'Business model: ...' to the description or pass --model.")
    assert tmpl is not None
    tree = build_tree(tmpl, desc.north_star)

    used: set[str] = set()
    for leaf in tree.leaves:
        if not has_schema:
            continue
        ev, kind, score = match_leaf(leaf, events)
        if ev is None:
            leaf.status = "missing"
            continue
        used.add(ev.key)
        leaf.match, leaf.kind, leaf.score, leaf.count = ev.name, kind, score, ev.count
        leaf.status = "silent" if ev.count is not None and ev.count <= 0 else "logged"

    orphans = []
    for ev in events:
        if ev.key in used:
            continue
        d, _ = best_driver(event_tokens(ev.key) - GENERIC, tree, 1)
        orphans.append(Orphan(ev.name, ev.count, d.name if d else ""))
    orphans.sort(key=lambda o: (-(o.count or 0), o.name.lower()))

    feats = []
    for f in desc.features:
        d, m = best_driver(content_stems(f), tree, FEATURE_MIN)
        if d and m:
            d.features.append(f)
            feats.append(Feature(f, d.name, m.name))
        else:
            feats.append(Feature(f))

    report = Report(product=desc.name, sources=[desc.source] + ([events_source] if events_source
                                                                 else []),
                    model_id=tmpl["id"], model_name=tmpl["name"], chosen_by=chosen,
                    scores=scores, tree=tree, has_schema=has_schema, schema_count=len(events),
                    orphans=orphans, features=feats, warnings=warnings)
    finish(report)
    return report


def _list(items: list[str], n: int = 3) -> str:
    items = items[:n] if len(items) <= n else [*items[: n - 1], f"{len(items) - n + 1} more"]
    if len(items) == 1:
        return items[0]
    return ", ".join(items[:-1]) + " and " + items[-1]


def plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def finish(r: Report) -> None:
    """Write the finding, the context sentence and the advice."""
    tree, leaves = r.tree, r.tree.leaves
    total = len(leaves)
    if r.measurability is None:
        r.hero = str(total)
        r.title = f"{tree.name} breaks down into {r.hero} events to log"
        r.context = (f"A {r.model_name} tree for {r.product}: {len(tree.metrics)} input metrics, "
                     f"{len(tree.drivers)} drivers and {total} events. Add an event schema "
                     "(--events) to check which of them you already log.")
    else:
        pct = round(r.measurability * 100)
        r.hero = f"{pct}%"
        r.title = f"{tree.name} is {r.hero} measurable"
        logged, missing, silent = r.count("logged"), r.count("missing"), r.count("silent")
        bare = [d.name for d in tree.drivers if d.status == "unmeasurable"]
        parts = [f"{logged} of {total} events in the {r.model_name} tree are logged."]
        if missing:
            tail = f", so {_list(bare, 2)} can't be measured at all" if bare else ""
            parts.append(f"{plural(missing, 'event is', 'events are')} missing{tail}.")
        if silent:
            parts.append(f"{plural(silent, 'event is', 'events are')} in the schema but never fired.")
        if r.orphans:
            parts.append(f"{plural(len(r.orphans), 'logged event feeds', 'logged events feed')} "
                         "no metric.")
        r.context = " ".join(parts)
    r.advice = advise(r)


def advise(r: Report) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    tree = r.tree
    for m in tree.metrics:
        for d in m.drivers:
            if d.status == "unmeasurable":
                ev = [x.name for x in d.leaves]
                out.append((f"Instrument {d.name.lower()}",
                            f"Log {_list(ev, 3)}. Until then {m.name.lower()} has no signal "
                            f"from {d.name.lower()}."))
    partial = [(x, d) for d in tree.drivers if d.status == "partly measured"
               for x in d.leaves if x.status == "missing"]
    if partial:
        names = [x.name for x, _ in partial]
        out.append(("Fill the gaps in half-measured drivers",
                    f"Add {_list(names, 4)} to complete drivers you already track."))
    silent = [x for x in tree.leaves if x.status == "silent"]
    if silent:
        out.append((f"Check why {plural(len(silent), 'event never fires', 'events never fire')}",
                    f"{_list([x.match for x in silent], 3)} "
                    f"{'is' if len(silent) == 1 else 'are'} in the schema with zero volume. "
                    "Either the tracking call is broken or the feature is unused."))
    weak = [x for x in tree.leaves if x.kind == "similar"]
    if weak:
        out.append(("Confirm the fuzzy matches",
                    "; ".join(f"{x.match} was read as {x.name}" for x in weak[:3])
                    + ". Rename the event or add an alias in a custom template if this is wrong."))
    if r.orphans:
        sug = [o for o in r.orphans if o.suggestion][:3]
        hint = (" Likely homes: " + "; ".join(f"{o.name} under {o.suggestion}" for o in sug) + "."
                if sug else "")
        out.append((f"Connect or retire {plural(len(r.orphans), 'orphan event', 'orphan events')}",
                    "They are logged but feed no metric in the tree." + hint))
    loose = [f.text for f in r.features if not f.driver]
    if loose:
        short = [re.split(r"[:.]\s", t)[0][:48] for t in loose]
        out.append((f"Give {plural(len(loose), 'feature', 'features')} a metric",
                    f"{_list(short, 3)} {'does' if len(loose) == 1 else 'do'} not map to any "
                    "driver. Name the input metric each one should move before you build it."))
    if not out:
        out.append(("Keep the tree honest", "Every leaf is logged. Review the tree each quarter "
                    "and when a new feature ships, add its event before launch."))
    return out[:6]
