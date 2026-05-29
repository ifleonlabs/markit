"""Reading Markdown content files: frontmatter parsing + Markdown rendering."""

from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path
from typing import Any

import yaml
from markdown_it import MarkdownIt

from .models import Page

_FRONTMATTER_RE = re.compile(r"^﻿?---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)
_SLUG_STRIP_RE = re.compile(r"[^a-z0-9]+")


def _markdown() -> MarkdownIt:
    """Build a Markdown renderer with GitHub-ish extras (tables, strikethrough)."""
    md = MarkdownIt("commonmark", {"html": True, "linkify": False})
    for rule in ("table", "strikethrough"):
        try:
            md.enable(rule)
        except (KeyError, ValueError):
            pass
    return md


_MD = _markdown()


def slugify(text: str) -> str:
    """Turn a title or filename into a URL-safe slug."""
    slug = _SLUG_STRIP_RE.sub("-", text.strip().lower()).strip("-")
    return slug or "untitled"


def split_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Split a ``---`` YAML frontmatter block from the Markdown body.

    Returns ``(meta, body)``. When there is no frontmatter, ``meta`` is empty.
    """
    match = _FRONTMATTER_RE.match(text)
    if not match:
        return {}, text.lstrip("﻿")
    raw_meta, body = match.group(1), match.group(2)
    meta = yaml.safe_load(raw_meta) or {}
    if not isinstance(meta, dict):
        raise ValueError("Frontmatter must be a YAML mapping.")
    return meta, body


def render_markdown(body: str) -> str:
    """Render Markdown source to an HTML fragment."""
    return _MD.render(body)


def _coerce_date(value: Any) -> date | None:
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def _coerce_tags(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [t.strip() for t in value.split(",") if t.strip()]
    if isinstance(value, (list, tuple)):
        return [str(t).strip() for t in value if str(t).strip()]
    return [str(value)]


def load_page(path: Path, content_root: Path) -> Page:
    """Parse a single Markdown file into a :class:`Page`."""
    text = path.read_text(encoding="utf-8")
    meta, body = split_frontmatter(text)

    rel = path.relative_to(content_root).with_suffix("")
    # Use the explicit slug, else the file's relative path (so subfolders nest).
    default_slug = "-".join(slugify(part) for part in rel.parts)
    slug = slugify(str(meta["slug"])) if meta.get("slug") else default_slug

    title = str(meta.get("title") or rel.name.replace("-", " ").replace("_", " ").title())

    return Page(
        slug=slug,
        title=title,
        html=render_markdown(body),
        source=path,
        date=_coerce_date(meta.get("date")),
        tags=_coerce_tags(meta.get("tags")),
        summary=str(meta.get("summary", "")),
        draft=bool(meta.get("draft", False)),
        meta={k: v for k, v in meta.items()
              if k not in {"title", "slug", "date", "tags", "summary", "draft"}},
    )


def load_pages(content_root: Path, *, include_drafts: bool = False) -> list[Page]:
    """Load every ``.md``/``.markdown`` file under ``content_root``.

    Pages are sorted newest-first by date; dateless pages sort last, then
    alphabetically by title for a stable order.
    """
    pages: list[Page] = []
    for path in sorted(content_root.rglob("*")):
        if path.suffix.lower() not in {".md", ".markdown"}:
            continue
        page = load_page(path, content_root)
        if page.draft and not include_drafts:
            continue
        pages.append(page)

    pages.sort(key=lambda p: (p.date is None, -_ordinal(p.date), p.title.lower()))
    return pages


def _ordinal(d: date | None) -> int:
    return d.toordinal() if d is not None else 0
