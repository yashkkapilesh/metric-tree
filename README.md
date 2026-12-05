# metric-tree

metric-tree turns a product description into a north-star metric tree (north star, input
metrics, drivers, events) and checks every leaf against the events you actually log. It is for
PMs and founders who can't yet connect a feature to an outcome, or a tracking plan to a goal.

[![CI](https://github.com/yashkkapilesh/metric-tree/actions/workflows/ci.yml/badge.svg)](https://github.com/yashkkapilesh/metric-tree/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![metric tree: 58% measurable](https://img.shields.io/badge/metric%20tree-58%25%20measurable-orange)](examples/saas/output/metric-tree.md)

![Share card: 58% of the Weekly active teams tree is logged, with the tree drawn as a pressed herbarium specimen](examples/saas/output/metric-tree.svg)

![The HTML report: the finding, four key figures and the herbarium plate of the whole tree](docs/report.png)

## What's New

- **v0.1.0 (2026-12-05)**: first release. CLI, five business-model templates, HTML report with
  the herbarium plate, SVG share card, Mermaid, badge, offline web viewer, GitHub Action gate,
  Agent Skill, optional BYOK commentary. See the [CHANGELOG](CHANGELOG.md).

## Why

Every team has a north star on a slide. Few can say which events feed it, and fewer have
checked that those events exist. So features ship without a metric they are meant to move, and
dashboards are built on events that never fire.

metric-tree picks the closest business-model template (B2B SaaS, marketplace, consumer
subscription, ecommerce, developer tool) by keyword score, builds the tree, and matches each
leaf to your schema:

> **Weekly active teams is 58% measurable.** 11 of 19 events in the B2B SaaS tree are logged.
> 7 events are missing, so Integrations connected and Seat and plan expansion can't be
> measured at all. 1 event is in the schema but never fired. 8 logged events feed no metric.

The tree is drawn as a herbarium plate: each input metric is a branch, each driver a twig, each
event a leaf. Solid leaves are logged, outline leaves never fired, and bare stalks with a red
cut are events nobody logs yet.

## Quickstart

```bash
pipx install metric-tree           # or: pip install metric-tree   (Python 3.10+, zero dependencies)
metric-tree --demo                 # keyless demo on the bundled B2B SaaS example
metric-tree product.md --events events.csv --out-dir metric-tree
open metric-tree/metric-tree.html
```

From source:

```bash
git clone https://github.com/yashkkapilesh/metric-tree && cd metric-tree
pip install -e .
metric-tree examples/saas/product.md --events examples/saas/events.csv
# or without installing:
PYTHONPATH=src python -m metric_tree --demo
```

Other bundled examples: `metric-tree --demo marketplace` (also `consumer-subscription`,
`ecommerce`, `devtool`). No schema yet? `metric-tree product.md` gives the tree and the events
to log.

No terminal? Open [`web/index.html`](web/index.html) in a browser (or write a copy with
`metric-tree --viewer viewer.html`). It opens with the five examples and draws any JSON written
by `metric-tree -f json`. Nothing is uploaded.

## Sample output

Real output of `metric-tree --demo` (excerpt; full run in
[examples/saas/output/metric-tree.txt](examples/saas/output/metric-tree.txt)):

```text
metric-tree  product.md + events.csv  (B2B SaaS)

Weekly active teams is 58% measurable
11 of 19 events in the B2B SaaS tree are logged. 7 events are missing, so
Integrations connected and Seat and plan expansion can't be measured at all. 1
event is in the schema but never fired. 8 logged events feed no metric.

        58%  of leaves logged
          8  events missing or silent
    2 of 10  drivers with no signal
          8  logged events that feed no metric

Weekly active teams  (north star)
├─ New activated teams                                                       5/6
│  ├─ Trial sign-ups
│  │  · signup_completed                                                  logged
│  │  · trial_started                                                     logged
│  ├─ Onboarding completion
│  │  · onboarding_completed                                              logged
│  │  · first_project_created                                             logged
│  └─ Teammate invites
│     · teammate_invited                                                  logged
│     · invite_accepted                                               not logged
├─ Retained teams                                                            3/5
│  ├─ Core workflow habit
│  │  · session_started                                                   logged
│  │  · task_completed                                                    logged
│  ├─ Collaboration depth
│  │  · comment_added                                                     logged
│  │  · item_shared                                                   not logged
│  └─ Integrations connected
│     · integration_connected                                         not logged
├─ Expanded accounts                                                         1/4
│  ├─ Paid conversion
│  │  · subscription_started                                              logged
│  │  · checkout_completed                                            not logged
│  └─ Seat and plan expansion
│     · seat_added                                                    not logged
│     · plan_upgraded                                                never fired
└─ Churned teams                                                             2/4
   ├─ Cancellations
   │  · subscription_cancelled                                            logged
   │  · plan_downgraded                                               not logged
   └─ Support friction
      · support_ticket_created                                            logged
      · error_shown                                                   not logged

Logged events that feed no metric (8)
  Card Moved, Card Created, Filter Applied, Search Performed, Digest Opened,
  Sprint Started, Theme Toggled, Export Clicked

Features
```

Then orphan events, features and their drivers, and what to log next in plain words
("Instrument seat and plan expansion: log seat_added and plan_upgraded"). The examples are
fictional products.

Every run can also write the [HTML report](examples/saas/output/metric-tree.html) (no
JavaScript, light and dark), the [share card](examples/saas/output/metric-tree.svg) at the top
of this page (1200×630, fonts embedded), [Mermaid](examples/saas/output/metric-tree.mmd),
[Markdown](examples/saas/output/metric-tree.md), [JSON](examples/saas/output/metric-tree.json)
and a badge.

| Example | Model | Finding |
|---|---|---|
| [Tallyboard](examples/saas/) | B2B SaaS | Weekly active teams is 58% measurable |
| [Moorings](examples/marketplace/) | Marketplace | Weekly completed rentals is 68% measurable |
| [Wordwell](examples/consumer-subscription/) | Consumer subscription | Weekly engaged subscribers is 93% measurable |
| [Kilnworks](examples/ecommerce/) | Ecommerce | Weekly orders delivered is 80% measurable |
| [Hookline](examples/devtool/) | Developer tool | Weekly active integrations is 55% measurable |

## Input

**The description** is any Markdown file. The first `# Heading` is the product name. Optional
lines `North star: Weekly active workspaces` and `Business model: marketplace` override the
template. Bullets under a heading containing Features, Roadmap, Scope, Bets or Launch are read
as features and linked to the driver they move.

**The event schema** (optional, `--events`) can be:

| Shape | Example |
|---|---|
| JSON list of names | `["Order Completed", "Product Added"]` |
| JSON list of objects | `[{"event": "signup", "count": 120}]` (`name`, `event`, `event_name`, `key`) |
| JSON object keyed by name | `{"events": {"order.completed": {"volume_30d": 3}}}` |
| Segment-style tracking plan | `{"rules": {"events": [{"name": "..."}]}}` |
| CSV export | `Event Name,Volume (30 days)` from Amplitude, Mixpanel and others; comma, semicolon or tab |

A volume of `0` marks an event as silent: defined, but it never fires.

## How it works

Rules and word matching, no model. Same files, same tree, every run.

| Step | Rule |
|---|---|
| Business model | Each template has weighted keywords. Hits in the description (stemmed, at most 3 per keyword) plus 0.5 per schema event that exactly matches the template (at most 6) give a score; highest wins, ties go to library order. `Business model:` or `--model` overrides. |
| Tree | North star, then 3 to 4 input metrics, 1 to 3 drivers each, 1 to 3 events per driver. |
| Normalising | `Order Completed`, `orderCompleted`, `order.completed` all become `order_completed`; `sign_up` becomes `signup`. |
| Matching | Exact name or alias (score 1.0), the same stemmed words in any order (0.9), or a word overlap of at least two thirds with identical version numbers (0.8 × overlap, shown as a fuzzy match to confirm). |
| Status | Logged; silent (matched, volume 0); missing (no match); unchecked (no schema). |
| Measurable | Logged leaves ÷ all leaves. A driver with no logged leaf has no signal. |
| Orphans | Schema events no leaf uses, sorted by volume, each with the driver it overlaps most. |
| Features | Linked to the driver whose keywords (2 points) and other words (1 point) they share most; a link needs 2 points. |
| Badge colour | brightgreen ≥ 95%, green ≥ 80%, yellow ≥ 65%, orange ≥ 50%, else red. |

## CLI

```text
metric-tree DESCRIPTION.md [--events FILE] [-f text|md|json|html|svg|mermaid|badge] [-o FILE]
            [--out-dir DIR] [--model ID] [--tree FILE] [--templates DIR] [--north-star NAME]
            [--list-models] [--fail-under PCT] [--summary FILE] [--viewer FILE] [--llm]
            [--provider auto|anthropic|openai|ollama] [--llm-model NAME] [--demo [EXAMPLE]]
            [--no-color] [-q]
```

- `--out-dir` writes `metric-tree.html`, `.md`, `.json`, `.mmd`, `.svg`, `.txt` and `metric-tree.badge.md`.
- Exit codes: `0` ok, `1` gate failed (`--fail-under`), `2` usage or input error.

## GitHub Action: keep the tracking plan honest

```yaml
# .github/workflows/metric-tree.yml
name: Metric tree coverage
on:
  pull_request:
    paths: ["analytics/**", "docs/product.md"]
permissions:
  contents: read
jobs:
  metric-tree:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683 # v4.2.2
      - uses: yashkkapilesh/metric-tree@v0.1.0   # pin to a commit SHA in production
        with:
          description: docs/product.md
          events: analytics/tracking-plan.json
          fail-under: "80"
```

Inputs: `description`, `events`, `model`, `tree`, `fail-under`, `out-dir`, `python-version`.
Outputs: `measurability`, `missing`. The Markdown report (with the Mermaid tree) goes to the job
summary and all formats to `metric-tree-report/`.

## Use it from your AI agent

The [Agent Skill](skill/metric-tree/SKILL.md) tells the agent to run the deterministic CLI and
then write the commentary: what to instrument first, silent events, features with no metric and
orphans to attach or retire.

| Harness | Install |
|---|---|
| Claude Code | `cp -r skill/metric-tree ~/.claude/skills/` |
| Codex CLI | add `skill/metric-tree/SKILL.md` to your `AGENTS.md` (or reference it from there) |
| Cursor | add `skill/metric-tree/SKILL.md` as a project rule (`.cursor/rules/metric-tree.md`) |
| Gemini CLI | reference `skill/metric-tree/SKILL.md` from your `GEMINI.md` |

Then ask: *"Build a metric tree for docs/product.md and check it against analytics/plan.json."*

## Why not Amplitude, Mixpanel, a whiteboard or a chatbot?

Amplitude and Mixpanel have metric-tree and north-star canvases, but they start blank, live
inside a paid workspace and never tell you that half the leaves have no event behind them. A
whiteboard session produces a nice tree that nobody checks against the tracking plan. A chatbot
draws a different tree each time. metric-tree is free, local and deterministic: a starting tree
from a template that fits your business model, every leaf checked against your real schema, and
a picture people understand at a glance. Edit the template JSON and it becomes your team's tree.

## Privacy

- Runs entirely on your machine. No login, no telemetry, no network calls by default.
- The HTML report is self-contained, has no JavaScript and loads nothing remote. The viewer
  runs offline in your browser and never uploads the files you open.
- `--llm` is opt-in. It sends **only the tree** (node names and statuses), orphan event names
  and the feature bullets from your description; never the rest of the description, schema
  descriptions or volumes beyond those in the tree. It says what it sends before sending and
  cannot change the tree. Keys come from environment variables and are never stored.

## Configuration

| Setting | How |
|---|---|
| Business model | `--model saas` (see `--list-models`), or `Business model: ...` in the description |
| North star name | `--north-star "Weekly active workspaces"`, or `North star: ...` in the description |
| Your own tree | `--tree my-tree.json` (same shape as `src/metric_tree/templates/*.json`) |
| Private templates | `--templates DIR` adds or overrides templates by `id` |
| CI gate | `--fail-under 80` |
| LLM provider | `ANTHROPIC_API_KEY` (default model set in `llm.py`), or `OPENAI_API_KEY` + `OPENAI_BASE_URL` + `--llm-model`, or `OLLAMA_HOST` + `--llm-model`; override the model with `METRIC_TREE_MODEL` |

## Roadmap

- More templates: ad-supported media, fintech, B2B marketplace, hardware plus subscription
- Read metric definitions from `product.md` / `metrics.yaml` ([product-md](https://github.com/yashkkapilesh/product-md))
- Pull event volumes from PostHog, Amplitude and Mixpanel exports automatically
- Read track-audit JSON so leaves are checked against code call sites, not just the plan
- Trend view: measurability over time from committed snapshots

## Contributing

Templates and event aliases are small, well-tested PRs. See [CONTRIBUTING.md](CONTRIBUTING.md),
the [Code of Conduct](CODE_OF_CONDUCT.md) and [SECURITY.md](SECURITY.md). To record a terminal
demo, run `vhs docs/demo.tape` ([vhs](https://github.com/charmbracelet/vhs)).

## Part of the PM tools family

Free, local-first, deterministic tools for product people:

- [momtest-lint](https://github.com/yashkkapilesh/momtest-lint): grades the interviewer, not the interview: a deterministic Interviewer Score for customer-interview transcripts
- [contradiction-miner](https://github.com/yashkkapilesh/contradiction-miner): research synthesis that surfaces disagreement (tensions backed by verified quotes) instead of averaging it away
- [pulse](https://github.com/yashkkapilesh/pulse): what the internet said about your product in the last 30 days, as a weekly digest
- [churn-autopsy](https://github.com/yashkkapilesh/churn-autopsy): a cause-of-death certificate and coroner's report for every customer you lost
- [interview-copilot](https://github.com/yashkkapilesh/interview-copilot): a quiet Chrome side-panel co-pilot for live interviews, with a coverage heatmap
- [prdroast](https://github.com/yashkkapilesh/prdroast): roast my PRD: a deterministic 12-dimension critic with a shareable score card
- [reqlint](https://github.com/yashkkapilesh/reqlint): ESLint for requirements: 25 EARS/INCOSE rules, SARIF, GitHub Action and VS Code extension
- [spec-bridge](https://github.com/yashkkapilesh/spec-bridge): compiles a PRD into GitHub Spec Kit / OpenSpec specs with EARS criteria and a gap report
- [receipts](https://github.com/yashkkapilesh/receipts): an evidence-graded PRD: every claim tagged Evidence / Assumption / Opinion and linked to its source
- [edge-oracle](https://github.com/yashkkapilesh/edge-oracle): the unhappy-path generator: turns a user story into a ranked edge-case matrix and Gherkin
- [spec-drift](https://github.com/yashkkapilesh/spec-drift): did we build what we specified? Maps a PR's diff to the spec's requirements
- [trace-graph](https://github.com/yashkkapilesh/trace-graph): "why does this feature exist?" Traceability from quote to requirement to ticket to release
- [rice-calibrate](https://github.com/yashkkapilesh/rice-calibrate): a forecasting score for PMs: past RICE estimates against outcomes
- [hippo-detector](https://github.com/yashkkapilesh/hippo-detector): roadmap provenance: tags each item by where it came from
- [premortem](https://github.com/yashkkapilesh/premortem): a red-team panel of five personas that attacks a proposal before you bet on it
- [roadmap-timemachine](https://github.com/yashkkapilesh/roadmap-timemachine): churn analytics for roadmaps: what changed, what slipped, what never moved
- [statusd](https://github.com/yashkkapilesh/statusd): cross-tool status diffs, written once for execs, engineering and sales
- [decision-ledger](https://github.com/yashkkapilesh/decision-ledger): product decision records detected in Slack and docs, indexed and searchable
- [meeting-receipt](https://github.com/yashkkapilesh/meeting-receipt): the cost and outcome of every meeting, from your calendar
- [alignment-radar](https://github.com/yashkkapilesh/alignment-radar): a misalignment heatmap: do we actually agree on the goal?
- [exec-lens](https://github.com/yashkkapilesh/exec-lens): any doc rewritten as an exec brief, a sales FAQ and a risk view
- [ab-sanity](https://github.com/yashkkapilesh/ab-sanity): would your A/B test survive a stats reviewer?
- [track-audit](https://github.com/yashkkapilesh/track-audit): tracking plan against the code: missing, unplanned and renamed events
- [metric-tree](https://github.com/yashkkapilesh/metric-tree): **this repo**
- [launch-gate](https://github.com/yashkkapilesh/launch-gate): launch readiness checks in CI, go or no-go
- [post-launch-review](https://github.com/yashkkapilesh/post-launch-review): an open post-launch evaluation: keep, iterate or kill
- [screen2process](https://github.com/yashkkapilesh/screen2process): as-is processes, SOPs and BPMN from screen recordings and click logs
- [uat-runner](https://github.com/yashkkapilesh/uat-runner): from acceptance criteria to a recorded UAT run with an evidence pack
- [rules-archaeologist](https://github.com/yashkkapilesh/rules-archaeologist): business rules dug out of legacy code, with file:line traceability
- [change-impact](https://github.com/yashkkapilesh/change-impact): BRD diff and impact analysis across stories, tests and APIs
- [pm-wrapped](https://github.com/yashkkapilesh/pm-wrapped): your year in product, as eight story cards
- [pm-bench](https://github.com/yashkkapilesh/pm-bench): an open benchmark of LLMs on PM work
- [product-sense-daily](https://github.com/yashkkapilesh/product-sense-daily): a daily product-sense puzzle
- [pm-interview-gym](https://github.com/yashkkapilesh/pm-interview-gym): mock PM interviews with rubric scoring
- [product-md](https://github.com/yashkkapilesh/product-md): product.md and a Product Context MCP server, the anchor standard for this family

If metric-tree helped your team connect a feature to the north star, a star helps other PMs find it.

## License

[MIT](LICENSE) © 2026 yashkkapilesh

The HTML report, share card and viewer embed two fonts under the SIL Open Font License 1.1:
Schibsted Grotesk and JetBrains Mono. Their licences ship next to the font files in
[src/metric_tree/assets/fonts/](src/metric_tree/assets/fonts/).
