"""Turning parsed pages into HTML via Jinja2 templates."""

from __future__ import annotations

from pathlib import Path

from jinja2 import ChoiceLoader, Environment, FileSystemLoader, select_autoescape

from .models import Page, SiteConfig

# The bundled default theme ships inside the package.
BUNDLED_THEME = Path(__file__).parent / "theme"


def theme_dir(config: SiteConfig, root: Path) -> Path:
    """Resolve the active theme directory (custom override or bundled default)."""
    if config.theme:
        custom = (root / config.theme).resolve()
        if custom.is_dir():
            return custom
    return BUNDLED_THEME


class Renderer:
    """Renders pages and the index using a theme's templates.

    A custom theme's templates take precedence, with the bundled theme as a
    fallback — so a site can override just ``page.html`` and inherit the rest.
    """

    def __init__(self, config: SiteConfig, active_theme: Path) -> None:
        self.config = config
        self.active_theme = active_theme
        search = [active_theme / "templates", BUNDLED_THEME / "templates"]
        self.env = Environment(
            loader=ChoiceLoader([FileSystemLoader(p) for p in search]),
            autoescape=select_autoescape(["html", "xml"]),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def _context(self, **extra) -> dict:
        ctx = {"site": self.config}
        ctx.update(extra)
        return ctx

    def render_page(self, page: Page, pages: list[Page]) -> str:
        template = self.env.get_template("page.html")
        return template.render(self._context(page=page, pages=pages))

    def render_index(self, pages: list[Page]) -> str:
        template = self.env.get_template("index.html")
        return template.render(self._context(pages=pages))
