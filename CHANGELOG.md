# Changelog

## Unreleased

- Improve report navigation, keyboard focus, mobile controls, and print behavior while retaining the tool-specific visual system.
- Fix an input, browser-state, or disclosure issue covered by a regression check.

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-05

### Added

- `metric-tree` CLI: reads a product description (Markdown) and an optional event schema
  (JSON list, object, Segment-style tracking plan, or CSV export from Amplitude, Mixpanel and
  friends) and builds a north-star metric tree: north star, input metrics, drivers, events.
- Template library for five business models (B2B SaaS, marketplace, consumer subscription,
  ecommerce, developer tool), chosen by deterministic keyword and event scoring, overridable
  with `Business model:` in the description, `--model`, `--templates DIR` or `--tree FILE`.
- Event matching by name and alias after normalisation, by stemmed words in any order, or by
  close word overlap; statuses logged, silent (zero volume) and missing; orphan events with a
  suggested driver; feature bullets linked to the driver they move.
- Outputs: terminal, Markdown, JSON, Mermaid, self-contained HTML report with the tree drawn as
  a herbarium plate (light and dark, no JavaScript), 1200×630 SVG share card, shields.io badge.
- Offline web viewer (`web/index.html`, or `metric-tree --viewer FILE`) with the five examples
  and any metric-tree JSON you open.
- CI gate `--fail-under`, `--summary` for job summaries, a composite GitHub Action.
- Optional BYOK LLM commentary (`--llm`).
- Agent Skill in `skill/metric-tree/SKILL.md`.
