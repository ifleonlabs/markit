"""Core data types for markit."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any


@dataclass
class Page:
    """A single rendered content page, parsed from one Markdown file."""

    slug: str
    title: str
    html: str  # rendered body HTML
    source: Path
    date: date | None = None
    tags: list[str] = field(default_factory=list)
    summary: str = ""
    draft: bool = False
    meta: dict[str, Any] = field(default_factory=dict)  # any extra frontmatter keys

    @property
    def output_name(self) -> str:
        return f"{self.slug}.html"

    @property
    def url(self) -> str:
        return f"/{self.output_name}"


@dataclass
class SiteConfig:
    """Site-wide settings, loaded from markit.yaml (with sensible defaults)."""

    title: str = "My markit site"
    description: str = "A site built with markit."
    author: str = ""
    base_url: str = ""
    content_dir: str = "content"
    output_dir: str = "dist"
    theme: str = ""  # path to a custom theme dir; empty -> bundled default theme

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SiteConfig":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        return cls(**{k: v for k, v in data.items() if k in known})


@dataclass
class BuildResult:
    """Summary of a build, returned to the CLI for reporting."""

    pages: list[Page]
    output_dir: Path
    assets_copied: int = 0

    @property
    def page_count(self) -> int:
        return len(self.pages)
