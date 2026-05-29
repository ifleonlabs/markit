"""Scaffolding: create a starter site (`init`) and new posts (`new`)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from .content import slugify

_CONFIG = """\
title: My markit site
description: A small site built with markit.
author: Your Name
base_url: ""
content_dir: content
output_dir: dist
"""

_INDEX_MD = """\
---
title: Welcome
---

# Welcome to your markit site

This is the home page. Edit `content/index.md` to change it.

- Write pages as Markdown files in the `content/` folder.
- Run `markit build` to generate the site into `dist/`.
- Run `markit serve` to preview it locally with live rebuild.
"""

_FIRST_POST = """\
---
title: Hello, World
date: {today}
tags: [intro, markit]
summary: The very first post on this site.
---

# Hello, World

This is your first post. It supports **bold**, *italic*, `code`, lists, tables,
and everything else CommonMark gives you.

```python
print("Built with markit")
```
"""


def init_site(root: Path) -> list[Path]:
    """Create a starter site under ``root``. Never overwrites existing files."""
    created: list[Path] = []

    def write(rel: str, text: str) -> None:
        path = root / rel
        if path.exists():
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        created.append(path)

    write("markit.yaml", _CONFIG)
    write("content/index.md", _INDEX_MD)
    write("content/hello-world.md", _FIRST_POST.format(today=date.today().isoformat()))
    return created


def new_post(root: Path, title: str, *, content_dir: str = "content",
             on: date | None = None) -> Path:
    """Create a new post file from ``title``; returns its path.

    Raises ``FileExistsError`` if a file with that slug already exists.
    """
    slug = slugify(title)
    target = root / content_dir / f"{slug}.md"
    if target.exists():
        raise FileExistsError(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    body = (
        f"---\n"
        f"title: {title}\n"
        f"date: {(on or date.today()).isoformat()}\n"
        f"tags: []\n"
        f"draft: true\n"
        f"---\n\n"
        f"# {title}\n\nWrite your content here.\n"
    )
    target.write_text(body, encoding="utf-8")
    return target
