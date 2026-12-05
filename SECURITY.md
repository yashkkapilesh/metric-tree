# Security Policy

## Supported versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | Yes       |
| < 0.1   | No        |

## Reporting a vulnerability

Please **do not open a public issue**. Use GitHub private vulnerability reporting:
**Security → Report a vulnerability** on https://github.com/yashkkapilesh/metric-tree.

- Acknowledgement within **3 business days**.
- Triage and severity assessment within **7 days**.
- Fix or mitigation for high/critical issues targeted within **30 days**, followed by a
  coordinated disclosure and a CHANGELOG entry crediting the reporter (if desired).

## Scope

In scope: the `metric-tree` CLI and library (`src/metric_tree`), the generated
HTML/SVG/Markdown/Mermaid reports, the offline viewer (`web/index.html` and `src/metric_tree/viewer/`),
the composite GitHub Action (`action.yml`) and the Agent Skill instructions.

Out of scope: vulnerabilities in third-party LLM providers, GitHub-hosted runners, or in files
that you choose to process.

## Threat model (local-first)

- **Inputs are untrusted.** Descriptions, schemas and templates are parsed with the standard
  `json` and `csv` modules and plain string handling: no `eval`/`exec`, no `pickle`, no YAML,
  no shell. Descriptions are capped at 1 MiB, schemas at 5 MiB and 5,000 events, templates at
  512 KiB; names are length-limited.
- **Reports are XSS-safe.** Every input-derived string is HTML-escaped in the HTML report and
  SVG card, has `<` and `|` escaped in Markdown, and has quotes, brackets and other syntax
  characters removed from Mermaid labels. The HTML report contains no JavaScript and ships a
  strict Content-Security-Policy (`default-src 'none'; style-src 'unsafe-inline'; img-src
  data:; font-src data:`).
- **The viewer** runs inline scripts only (`script-src 'unsafe-inline'`, no remote code, no
  network). It builds the page with `textContent` and `createElementNS`, never parses HTML
  strings, and sanitises class names and path data from opened JSON. Files are read with
  `FileReader` and never leave the browser.
- **No network by default.** The only network code is the optional `--llm` commentary. It
  sends the tree (node names and statuses), orphan event names and the feature bullets, never
  the rest of the description or schema descriptions; requires HTTPS (plain HTTP only for
  `localhost`, e.g. Ollama) and has a 60-second timeout. API keys are read from environment
  variables and are never written to disk, logs or reports.
- **GitHub Action.** Inputs reach the shell through environment variables (never interpolated
  into scripts), globbing is disabled, and the action installs metric-tree from its own
  checkout. Third-party actions are pinned by commit SHA.
