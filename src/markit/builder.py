"""The build pipeline: content + theme -> a static site in the output dir."""

from __future__ import annotations

import shutil
from pathlib import Path

from .config import load_config
from .content import load_pages
from .models import BuildResult, SiteConfig
from .render import Renderer, theme_dir

# Files in the content dir that are copied verbatim (images, downloads, etc.).
_CONTENT_SKIP = {".md", ".markdown"}


def build_site(root: Path, *, config: SiteConfig | None = None, include_drafts: bool = False,
               clean: bool = False) -> BuildResult:
    """Build the site rooted at ``root`` and return a summary.

    Steps: load config -> parse Markdown -> render each page + an index ->
    copy the theme's static assets and any non-Markdown content files.
    """
    root = root.resolve()
    config = config or load_config(root)

    content_root = root / config.content_dir
    if not content_root.is_dir():
        raise FileNotFoundError(
            f"Content directory '{config.content_dir}' not found. Run 'markit init' first."
        )

    output_dir = root / config.output_dir
    if clean and output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    pages = load_pages(content_root, include_drafts=include_drafts)
    active_theme = theme_dir(config, root)
    renderer = Renderer(config, active_theme)

    for page in pages:
        (output_dir / page.output_name).write_text(
            renderer.render_page(page, pages), encoding="utf-8"
        )
    (output_dir / "index.html").write_text(renderer.render_index(pages), encoding="utf-8")

    assets = _copy_theme_static(active_theme, output_dir)
    assets += _copy_content_assets(content_root, output_dir)

    return BuildResult(pages=pages, output_dir=output_dir, assets_copied=assets)


def _copy_theme_static(active_theme: Path, output_dir: Path) -> int:
    src = active_theme / "static"
    if not src.is_dir():
        return 0
    dest = output_dir / "static"
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)
    return sum(1 for p in src.rglob("*") if p.is_file())


def _copy_content_assets(content_root: Path, output_dir: Path) -> int:
    """Copy non-Markdown files from content/ into the output, preserving layout."""
    count = 0
    for path in content_root.rglob("*"):
        if not path.is_file() or path.suffix.lower() in _CONTENT_SKIP:
            continue
        rel = path.relative_to(content_root)
        target = output_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        count += 1
    return count
