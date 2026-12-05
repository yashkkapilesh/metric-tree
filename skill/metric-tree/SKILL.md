---
name: metric-tree
description: Builds a north-star metric tree (north star, input metrics, drivers, events) from a product description and checks every leaf against the team's event schema or tracking plan, flagging unmeasurable drivers, events that never fire and logged events that feed no metric. Outputs Mermaid, HTML, SVG and JSON. Use when asked to define a north star metric, decompose a metric, build a KPI or metric tree, connect features to outcomes, audit a tracking plan against goals, find what to instrument next, or draw a metrics diagram.
---

# metric-tree: north-star decomposition

The tree and the coverage numbers come from a deterministic CLI. Do not invent the tree or
compute coverage yourself: run the tool, then add your commentary on top.

## 1. Run the CLI (deterministic, local, no API key)

```bash
pip install metric-tree                # or: pipx install metric-tree (stdlib only)
metric-tree product.md --events events.csv -f json -o /tmp/tree.json
metric-tree product.md --events events.csv --out-dir metric-tree    # HTML, MD, Mermaid, SVG card, badge
metric-tree product.md -f mermaid        # no schema yet: the tree and the events to log
```

- `product.md`: any product description. A first `# Heading` is the product name. Optional
  lines `North star: ...` and `Business model: ...`. Bullets under a Features, Roadmap, Scope
  or Bets heading are treated as features.
- The schema can be a JSON list or object, a Segment-style tracking plan, or a CSV export with
  an event name column and optionally a volume column (`0` volume means the event never fires).
- Wrong business model? `metric-tree --list-models`, then `--model <id>`. Own tree? `--tree file.json`.
- Want to see it first? `metric-tree --demo` (also `--demo marketplace`, `ecommerce`,
  `consumer-subscription`, `devtool`).

## 2. Read the JSON

`finding`, `summary.measurability` (share of leaves logged), `summary.missing`,
`summary.silent`, `summary.unmeasurable_drivers`, `tree.metrics[].drivers[].events[]` with
`status` (logged, silent, missing, unchecked) and `match`, `orphans` with `suggested_driver`,
`features` with their `driver`, `advice`, `model.scores` (why this template).

## 3. Write the commentary (your value-add)

Lead with the finding sentence. Then:

1. **Instrument first**: the two or three missing events that unblock a whole driver, and
   where in the product the tracking call belongs.
2. **Silent events**: events with zero volume; ask whether tracking broke or the feature is unused.
3. **Features with no metric**: for each, propose which input metric it should move, or say
   it is a bet on something the tree does not measure.
4. **Orphans**: which to attach to a driver (in a custom template) and which to stop collecting.
5. **Fit**: if the tree does not fit the product, say which nodes to rename or swap and offer a
   custom tree JSON (same shape as the bundled templates).

Rules: never change the CLI's numbers or statuses. A fuzzy match (`match_kind: similar`) is a
guess; tell the user to confirm it.

## Fallback if the CLI cannot be installed

Say clearly that it is a manual sketch. Pick the closest model (B2B SaaS: weekly active teams;
marketplace: weekly completed transactions; consumer subscription: weekly engaged subscribers;
ecommerce: weekly orders delivered; devtool: weekly active integrations). List 3 to 4 input
metrics, 2 to 3 drivers each and one or two events per driver, then mark each event as found
or not found in the schema by name.
