# markit

A small **static site generator**: point it at a folder of Markdown files and it builds a clean, styled HTML website. No database, no JavaScript build step, no server required to host the result — just static files.

This is **project #9** in a progressive Python series, sitting at the *intermediate* rung — it's about content pipelines and templating: **read → parse → transform → write**.

## What it does

- Reads Markdown files (with optional YAML **frontmatter**) from a `content/` folder
- Renders them to HTML with a bundled, responsive **default theme** (light + dark)
- Builds an **index page** listing your pages, newest first
- Copies images and other assets through untouched
- Ships a **dev server** that rebuilds automatically as you edit

## Install

```bash
git clone https://github.com/ifleonlabs/markit.git
cd markit
uv sync
```

## Quick start

```bash
uv run markit init my-site     # scaffold config + sample content
uv run markit serve my-site    # preview at http://127.0.0.1:8000 (live rebuild)
uv run markit build my-site    # generate the static site into my-site/dist/
```

Then deploy the `dist/` folder anywhere that serves static files (GitHub Pages, Netlify, S3, nginx…).

## Writing content

Each page is a Markdown file under `content/`. Frontmatter is optional:

```markdown
---
title: My First Post
date: 2024-06-01
tags: [intro, notes]
summary: A short blurb shown on the index page.
draft: false
---

# My First Post

Write **Markdown** here — headings, lists, `code`, tables, images, the lot.
```

| Frontmatter key | Meaning |
|---|---|
| `title` | Page title (falls back to a prettified filename) |
| `date` | Used to sort the index, newest first |
| `tags` | Shown as chips; list or comma-separated string |
| `summary` | Blurb shown under the title on the index |
| `slug` | Override the output filename |
| `draft` | `true` hides the page unless you build with `--drafts` |

Files in subfolders get namespaced slugs (`content/blog/hi.md` → `blog-hi.html`). Any non-Markdown files in `content/` (images, PDFs, downloads) are copied to the output as-is.

## Commands

```bash
markit init [DIR]                 # scaffold a starter site
markit new "Post Title" [DIR]     # create a new draft post from a title
markit build [DIR] [--drafts] [--clean]
markit serve [DIR] [--port 8000] [--host 127.0.0.1] [--no-watch]
```

## Configuration

A `markit.yaml` at the site root (created by `init`):

```yaml
title: My markit site
description: A small site built with markit.
author: Your Name
base_url: ""
content_dir: content
output_dir: dist
theme: ""          # path to a custom theme dir; empty uses the bundled theme
```

## Custom themes

Set `theme:` to a directory containing `templates/` and/or `static/`. Your templates **override** the bundled ones by name and inherit the rest — so you can replace just `page.html` (or add a `style.css`) and keep everything else. The three templates are `base.html`, `index.html`, and `page.html`; each page render gets `site`, `page`, and the full `pages` list in context.

## Use it as a library

```python
from pathlib import Path
from markit import build_site, load_pages, render_markdown

result = build_site(Path("my-site"))
print(result.page_count, "pages →", result.output_dir)

pages = load_pages(Path("my-site/content"))   # parsed Page objects
html = render_markdown("# Hi\n\nsome **markdown**")
```

## Development

```bash
uv sync
uv run pytest        # 16 tests, fully offline (no network, no server started)
```

## Project layout

```
markit/
├── pyproject.toml
├── main.py
├── src/markit/
│   ├── models.py      # Page / SiteConfig / BuildResult
│   ├── config.py      # load markit.yaml
│   ├── content.py     # frontmatter split + Markdown rendering + slugs
│   ├── render.py      # Jinja2 renderer (custom theme overrides bundled)
│   ├── builder.py     # the build pipeline + asset copying
│   ├── server.py      # dev server with watch/rebuild
│   ├── scaffold.py    # init / new
│   ├── cli.py         # Typer CLI
│   └── theme/         # bundled default theme (templates + CSS)
└── tests/
```

## License

MIT
