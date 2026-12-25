# LinkProbe

![banner](assets/banner.svg)

**Find broken links in Markdown, HTML and text files — offline by default, CI-ready.**

[![Version](https://img.shields.io/badge/version-1.0.0-blue)](#) [![Python](https://img.shields.io/badge/python-3.9%2B-blue)](#) [![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE) [![Dependencies](https://img.shields.io/badge/runtime%20deps-0-brightgreen)](#)

Docs rot silently: a renamed page, a deleted image, a moved anchor — and every reader hits a dead end. LinkProbe scans a file or a whole documentation tree, extracts every link, and verifies the ones that can be verified **without leaving your machine**: internal files, images and `#anchors`. External URLs are checked only when you explicitly ask (`--external`).

## Install

```bash
pip install .
linkprobe --version   # linkprobe 1.0.0
```

No runtime dependencies — Python 3.9+ standard library only. You can also run it without installing: `python -m linkprobe check docs/`.

## Quick start

```bash
linkprobe check examples/site
```

Real output (the example site contains one intentionally broken link):

```
SKIPPED examples/site/index.md:3  https://example.com/  (external not checked (use --external))
BROKEN  examples/site/index.md:5  missing-page.md  (file not found: missing-page.md)
SKIPPED examples/site/index.md:7  mailto:hello@example.com  (mailto not fetched)

Checked 9 link(s): 6 ok, 1 broken, 2 skipped
```

Exit codes are made for CI: **0** = no broken links, **1** = broken links found, **2** = usage/config error.

## Commands

| Command | What it does |
|---|---|
| `linkprobe check <path>` | Extract and verify links in a file or directory (recursive) |
| `linkprobe extract <path>` | List links with kind and line number, without checking |

Options for `check`: `--external` (also fetch http/https, HEAD with GET fallback on 403/405), `--format text|json|html`, `--output FILE`, `--config linkprobe.json`, `--ignore REGEX` (repeatable), `--timeout SECONDS`, `--workers N`, `--no-recursive`.

## What is checked

- **Internal links** — target file must exist (URL-decoding supported, e.g. `my%20file.md`); a `#fragment` must match a heading slug (GitHub-style, accents preserved) or an `id="..."` in the target. A leading `/` is resolved against the scanned root, never the OS root. If both `--external` and `--no-external` are given, the last one wins.
- **Same-page anchors** — `#section` must exist in the same file.
- **External links** — skipped by default; with `--external`, fetched concurrently and reported with their HTTP status.
- **mailto: / tel: / data:** — reported as `skipped`, never fetched.
- Links inside fenced code blocks (``` or ~~~) and inline code are ignored — they are examples, not links.

## Configuration

Copy `linkprobe.example.json` to `linkprobe.json` and pass `--config linkprobe.json`. Unknown keys, invalid regexes and out-of-range values are rejected with exit code 2 — a typo in config never silently changes behaviour.

```json
{ "timeout": 10, "workers": 8, "external": false, "ignore": ["^https://example\\.org/"] }
```

## Use in CI

```yaml
- run: pip install . && linkprobe check docs/
```

The step fails (exit 1) exactly when a broken link is committed.

## Architecture

```
linkprobe/
  extractor.py  Markdown / HTML / text link extraction, kind classification
  checker.py    internal, anchor and (opt-in) external verification, thread pool
  config.py     strict JSON config validation
  report.py     text / JSON / HTML reports (HTML output is escaped)
  cli.py        check / extract commands, exit codes 0/1/2
tests/          40 unittest cases (see TESTES.md)
examples/site/  runnable demo site with one intentional broken link
```

## Security

Page content is never executed. External fetching is opt-in. See [SECURITY.md](SECURITY.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Every fix ships with a regression test.

## License

MIT — © 2026 Marcelo Sampaio Rego. See [LICENSE](LICENSE).

---

**Versão em português:** [README.pt-BR.md](README.pt-BR.md)
