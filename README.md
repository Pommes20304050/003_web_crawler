<div align="center">

# 🕸️ Web Crawler

**A polite, fast, terminal-friendly web crawler — recursively map sites, extract metadata, and export results.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![CI](https://img.shields.io/github/actions/workflow/status/Pommes2030450/web-crawler/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Pommes2030450/web-crawler/actions)
[![License: MIT](https://img.shields.io/badge/License-MIT-7c3aed?style=flat-square)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000?style=flat-square)](https://github.com/psf/black)

*BFS crawl · `robots.txt` aware · Rich terminal output · JSON / CSV export · No cloud, runs locally.*

</div>

---

## ✨ Features

- 🔍 **Breadth-first crawling** that stays on the same domain
- 🛑 **Respects `robots.txt`** by default (opt out with `--no-robots`)
- 📊 **Three commands** — `crawl`, `map`, `check` — for full crawls, tree views, and single-page inspection
- 📤 **Three output formats** — Rich table, JSON, or CSV
- 🏷️ **Metadata extraction** — title, meta description, keywords, content type
- ⏱️ **Configurable politeness delay**, depth limit, and page cap
- 🐍 **Usable as a Python library** in addition to the CLI

---

## 🚀 Quick Start

```bash
git clone https://github.com/Pommes2030450/web-crawler.git
cd web-crawler

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
python -m src.main --help
```

Or install as an editable package and use the `webcrawler` command directly:

```bash
pip install -e .
webcrawler --help
```

---

## 📖 Usage

### `crawl` — recursively walk a website

```bash
# Default: BFS up to 50 pages, depth 3, table output
webcrawler crawl https://example.com

# Larger crawl
webcrawler crawl https://example.com --max-pages 200 --max-depth 5

# Save as JSON or CSV (format inferred from extension)
webcrawler crawl https://example.com -o sitemap.json
webcrawler crawl https://example.com -o report.csv

# Ignore robots.txt (use responsibly)
webcrawler crawl https://example.com --no-robots
```

### `map` — visual tree of the site structure

```bash
webcrawler map https://example.com
webcrawler map https://example.com --max-depth 3 --max-pages 60
```

### `check` — inspect a single page

```bash
webcrawler check https://example.com/about
webcrawler check https://example.com/about --timeout 15
```

---

## 🖥️ Example Output

```
╭───────── Crawl Complete ─────────╮
│ Start URL  : https://example.com │
│ Pages found: 12                  │
│ Total links: 87                  │
│ Duration   : 6.42s               │
╰──────────────────────────────────╯

╭─ Crawl Results: https://example.com ──────────────────────────────╮
│ Depth │ Status │ Links │ Title          │ URL                     │
├───────┼────────┼───────┼────────────────┼─────────────────────────┤
│   0   │  200   │   8   │ Example Domain │ https://example.com     │
│   1   │  200   │  15   │ About          │ https://example.com/abo │
│   1   │  200   │  12   │ Contact        │ https://example.com/con │
│   ...                                                             │
╰───────────────────────────────────────────────────────────────────╯
```

---

## ⚙️ CLI Options

### `crawl`

| Option | Default | Description |
|---|---|---|
| `--max-pages, -p` | `50` | Maximum number of pages to crawl |
| `--max-depth, -d` | `3` | Maximum link depth from the start URL |
| `--delay` | `0.5` | Pause between requests (seconds) |
| `--output, -o` | — | Output file (format detected from extension) |
| `--format, -f` | `table` | `table`, `json`, or `csv` |
| `--no-robots` | flag | Ignore `robots.txt` |

### `map`

| Option | Default | Description |
|---|---|---|
| `--max-pages, -p` | `30` | Maximum number of pages |
| `--max-depth, -d` | `2` | Maximum tree depth |
| `--delay` | `0.5` | Pause between requests (seconds) |

### `check`

| Option | Default | Description |
|---|---|---|
| `--timeout, -t` | `10` | Request timeout in seconds |

---

## 🐍 Use as a Library

```python
from src import Crawler

crawler = Crawler(delay=0.5, respect_robots=True)
result = crawler.crawl("https://example.com", max_depth=2, max_pages=25)

print(f"Found {len(result.pages)} pages, {result.total_links} total links")
for page in result.pages:
    print(f"[{page.status_code}] {page.url} — {page.title}")
```

---

## 🗂️ Project Structure

```
web-crawler/
├── src/
│   ├── __init__.py        # Package exports (Crawler, PageInfo, CrawlResult)
│   ├── main.py            # CLI entry point — crawl, map, check
│   ├── crawler.py         # BFS crawler, robots.txt, metadata extraction
│   ├── models.py          # PageInfo, CrawlResult dataclasses
│   └── utils.py           # URL helpers, text cleanup, duration formatting
├── tests/
│   └── test_main.py       # Pytest suite for utils & models
├── data/                  # Crawl outputs (git-ignored)
├── docs/                  # Extra docs / screenshots
├── .github/workflows/     # GitHub Actions CI
├── pyproject.toml         # Build & metadata
├── requirements.txt       # Runtime dependencies
├── requirements-dev.txt   # Dev dependencies (pytest, coverage)
├── start.bat              # Windows quick-start launcher
└── README.md
```

---

## 📦 Dependencies

| Package | Purpose |
|---|---|
| [`requests`](https://requests.readthedocs.io) | HTTP requests |
| [`beautifulsoup4`](https://www.crummy.com/software/BeautifulSoup/) | HTML parsing (links, titles, meta) |
| [`lxml`](https://lxml.de) | Fast BS4 parser backend |
| [`rich`](https://rich.readthedocs.io) | Colored tables, trees, panels |
| [`click`](https://click.palletsprojects.com) | CLI framework |
| [`python-dotenv`](https://github.com/theskumar/python-dotenv) | `.env` support |

---

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
pytest

# With coverage
pytest --cov=src --cov-report=term-missing
```

CI runs the suite on Linux, macOS, and Windows against Python 3.10, 3.11, and 3.12.

---

## 🗺️ Roadmap

- [ ] Sitemap.xml generation
- [ ] Resume interrupted crawls from a state file
- [ ] Async/`httpx` backend for parallel fetching
- [ ] URL `--include` / `--exclude` regex filters
- [ ] Optional headless-browser mode for JS-rendered pages
- [ ] HTML report export

---

## 🤝 Contributing

Issues and pull requests are welcome.

1. Fork the repo and create a feature branch
2. Install dev dependencies: `pip install -r requirements-dev.txt`
3. Add tests for any new behavior
4. Run `pytest` before opening the PR

---

## ⚖️ Disclaimer

Use this crawler responsibly. Respect `robots.txt`, rate limits, and the terms of service of the sites you crawl. The author is not liable for misuse.

---

<div align="center">

**MIT License** · Built with Python by [Pommes2030450](https://github.com/Pommes2030450)

</div>
