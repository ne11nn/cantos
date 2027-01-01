---
name: crawl4ai
description: "Turns a web page or whole site into clean markdown or structured JSON, for research or lead-gen. Free, runs locally. Not for clicking, forms or logins (playwright-cli). Triggers: 'scrape this page', 'crawl this site', 'turn this page into markdown'."
allowed-tools: Bash(crwl:*), Bash(python3:*), Bash(crawl4ai-setup:*)
---

# Web → Markdown / Structured Data with crawl4ai

crawl4ai fetches a URL (or a whole site), renders it in a real browser, and returns **clean, LLM-ready markdown** or **structured JSON**. It is free, fully local, and needs no API key. Check first that it is installed (see Setup below).

## When to use this vs the other tools

| Need | Use |
| --- | --- |
| One page or article | Your harness's own web-fetch tool, if it has one. Use **crawl4ai** when you need the exact full text |
| "Crawl this whole site and collect the text" | **crawl4ai** |
| "Pull structured fields (prices, names, links) from pages" | **crawl4ai** (CSS or LLM extraction) |
| Click buttons, fill forms, log in, drive a live UI | **playwright-cli** skill (interactive automation) |
| Convert a local PDF/DOCX/PPTX/XLSX file to markdown | **markitdown** (not a web tool) |

Rule of thumb: crawl4ai is for **reading the web at scale into text**; playwright-cli is for **acting on a page**. crawl4ai already uses Playwright under the hood, so you don't need to script a browser just to read a page.

The examples write `crwl` and `python3`. When it is installed in a repo virtual environment, those are `.venv/bin/crwl` and `.venv/bin/python3`.

## Quick start — CLI

```bash
# print a page as markdown to stdout
crwl https://example.com -o markdown

# save to a file
crwl https://example.com -o markdown > /tmp/page.md

# "fit" markdown — content-filtered, drops nav/boilerplate (best for feeding a model)
crwl https://example.com -o markdown-fit

# get every link on the page
crwl https://example.com -o links

# crawl deeper (follow links) — BFS, capped
crwl https://example.com --deep-crawl bfs --max-pages 10 -o markdown
```

## Quick start — Python API

The Python API gives full control (filtering, structured extraction, deep crawl config). Run inline with `python3 - <<'PY' ... PY` or write a script.

```python
import asyncio
from crawl4ai import AsyncWebCrawler

async def main():
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url="https://example.com")
        print(result.markdown.raw_markdown)   # full markdown
        print(result.markdown.fit_markdown)    # content-filtered version
        # result.links, result.media, result.html, result.status_code also available

asyncio.run(main())
```

### Structured extraction (no LLM, fast + free) — CSS schema

When the page has a repeating structure (listings, cards, tables), define a CSS schema and get JSON. No LLM cost.

```python
import asyncio, json
from crawl4ai import AsyncWebCrawler, CrawlerRunConfig
from crawl4ai.extraction_strategy import JsonCssExtractionStrategy

schema = {
    "name": "Items",
    "baseSelector": "div.item",          # repeating element
    "fields": [
        {"name": "title", "selector": "h2", "type": "text"},
        {"name": "url",   "selector": "a",  "type": "attribute", "attribute": "href"},
    ],
}
async def main():
    cfg = CrawlerRunConfig(extraction_strategy=JsonCssExtractionStrategy(schema))
    async with AsyncWebCrawler() as crawler:
        result = await crawler.arun(url="https://example.com", config=cfg)
        print(json.dumps(json.loads(result.extracted_content), indent=2))

asyncio.run(main())
```

### Cleaner markdown — content filter

For research ingestion, filter boilerplate before you feed a model:

```python
from crawl4ai.content_filter_strategy import PruningContentFilter
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from crawl4ai import CrawlerRunConfig

md_gen = DefaultMarkdownGenerator(content_filter=PruningContentFilter(threshold=0.48))
cfg = CrawlerRunConfig(markdown_generator=md_gen)
# pass cfg to crawler.arun(...); read result.markdown.fit_markdown
```

### LLM-based extraction (optional, costs tokens)

Only when the page is unstructured and you need semantic extraction. crawl4ai bundles litellm, so it can call a hosted model with your key — skip this unless CSS extraction can't do the job, to keep it free.

## Setup

Check first: `.venv/bin/python3 -c 'import crawl4ai'`. If that fails, install it into a virtual environment at the repo root:

```bash
python3 -m venv .venv                               # skip if .venv exists
.venv/bin/python3 -m pip install -U crawl4ai
.venv/bin/python3 -m playwright install chromium     # browser binary (no sudo needed)
```

- **Do not expect `crawl4ai-setup` or `playwright install --with-deps` to finish.** The `--with-deps` step needs `sudo` and fails silently without a terminal. The browser binary installs without it. The DB-init half of `crawl4ai-setup` does complete and is harmless.
- It installs `chromium-headless-shell`, which is what crawl4ai uses by default. That's expected.

## Gotchas

- **Always run crawls from `/tmp` or a project dir, not while editing repo files** — crawl4ai writes a cache DB to `~/.crawl4ai/`. That's fine, but the inline `python3 - <<'PY'` heredoc resets the shell cwd, so use absolute paths for any output files.
- **Respect the target.** This is real traffic from the user's machine. Keep `--max-pages` low, follow the site's terms and `robots.txt`, prefer an official API where one exists, and don't hammer a site.
- **Anti-bot blocks?** crawl4ai has basic stealth. If a site hard-blocks it, stop and look for an official API or another source.
- **JS-heavy pages** render by default (real browser), but if content is missing, increase wait: Python `CrawlerRunConfig(wait_for="css:selector", page_timeout=30000)`.

## Where it fits in the system

Shared skill, usable by any assistant. The main caller is **folio**, which pulls sources and articles into research.
