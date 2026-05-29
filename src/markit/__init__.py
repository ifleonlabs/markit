"""markit — a small static site generator (Markdown + YAML frontmatter -> HTML)."""

from .builder import build_site
from .config import load_config
from .content import load_page, load_pages, render_markdown, slugify, split_frontmatter
from .models import BuildResult, Page, SiteConfig
from .render import Renderer
from .scaffold import init_site, new_post

__version__ = "0.1.0"

__all__ = [
    "build_site",
    "load_config",
    "load_page",
    "load_pages",
    "render_markdown",
    "slugify",
    "split_frontmatter",
    "BuildResult",
    "Page",
    "SiteConfig",
    "Renderer",
    "init_site",
    "new_post",
]
