"""Offline tests for markit — no network, no servers spun up."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from markit import (
    SiteConfig,
    build_site,
    init_site,
    load_config,
    load_pages,
    new_post,
    render_markdown,
    slugify,
    split_frontmatter,
)


# --- parsing -------------------------------------------------------------
def test_slugify():
    assert slugify("Hello, World!") == "hello-world"
    assert slugify("  Multiple   Spaces ") == "multiple-spaces"
    assert slugify("###") == "untitled"


def test_split_frontmatter_present():
    meta, body = split_frontmatter("---\ntitle: Hi\ntags: [a, b]\n---\n# Body\n")
    assert meta == {"title": "Hi", "tags": ["a", "b"]}
    assert body.strip() == "# Body"


def test_split_frontmatter_absent():
    meta, body = split_frontmatter("# Just markdown\n")
    assert meta == {}
    assert body.strip() == "# Just markdown"


def test_render_markdown_basics():
    html = render_markdown("# Title\n\nSome **bold** text.")
    assert "<h1>Title</h1>" in html
    assert "<strong>bold</strong>" in html


def test_render_markdown_table():
    html = render_markdown("| a | b |\n|---|---|\n| 1 | 2 |\n")
    assert "<table>" in html


# --- loading & ordering --------------------------------------------------
def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_load_pages_orders_newest_first_and_skips_drafts(tmp_path):
    content = tmp_path / "content"
    _write(content, "old.md", "---\ntitle: Old\ndate: 2020-01-01\n---\nold")
    _write(content, "new.md", "---\ntitle: New\ndate: 2024-06-01\n---\nnew")
    _write(content, "secret.md", "---\ntitle: Secret\ndraft: true\n---\nshh")

    pages = load_pages(content)
    titles = [p.title for p in pages]
    assert titles == ["New", "Old"]            # newest first, draft excluded

    with_drafts = [p.title for p in load_pages(content, include_drafts=True)]
    assert "Secret" in with_drafts


def test_load_page_derives_title_and_slug_from_filename(tmp_path):
    content = tmp_path / "content"
    _write(content, "my-first-post.md", "no frontmatter here")
    page = load_pages(content)[0]
    assert page.slug == "my-first-post"
    assert page.title == "My First Post"


def test_nested_pages_get_namespaced_slug(tmp_path):
    content = tmp_path / "content"
    _write(content, "blog/hello.md", "---\ntitle: Hello\n---\nhi")
    page = load_pages(content)[0]
    assert page.slug == "blog-hello"


# --- config --------------------------------------------------------------
def test_load_config_defaults_when_missing(tmp_path):
    config = load_config(tmp_path)
    assert config.title == SiteConfig().title
    assert config.content_dir == "content"


def test_load_config_reads_yaml(tmp_path):
    (tmp_path / "markit.yaml").write_text(
        "title: Custom\noutput_dir: public\n", encoding="utf-8"
    )
    config = load_config(tmp_path)
    assert config.title == "Custom"
    assert config.output_dir == "public"


# --- scaffolding ---------------------------------------------------------
def test_init_site_creates_files_and_is_idempotent(tmp_path):
    created = init_site(tmp_path)
    names = {p.name for p in created}
    assert {"markit.yaml", "index.md", "hello-world.md"} <= names
    assert init_site(tmp_path) == []          # second run creates nothing


def test_new_post_creates_draft_and_rejects_duplicates(tmp_path):
    init_site(tmp_path)
    path = new_post(tmp_path, "My New Idea", on=date(2024, 1, 2))
    text = path.read_text(encoding="utf-8")
    assert path.name == "my-new-idea.md"
    assert "draft: true" in text and "date: 2024-01-02" in text
    with pytest.raises(FileExistsError):
        new_post(tmp_path, "My New Idea")


# --- full build ----------------------------------------------------------
def test_build_site_end_to_end(tmp_path):
    init_site(tmp_path)
    # An image asset alongside the Markdown should be copied verbatim.
    (tmp_path / "content" / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n")

    result = build_site(tmp_path)
    out = result.output_dir

    assert (out / "index.html").is_file()
    assert (out / "hello-world.html").is_file()
    assert (out / "static" / "style.css").is_file()       # theme asset
    assert (out / "logo.png").is_file()                   # content asset
    assert result.assets_copied >= 2

    index_html = (out / "index.html").read_text(encoding="utf-8")
    assert "Hello, World" in index_html                   # listed on the index
    page_html = (out / "hello-world.html").read_text(encoding="utf-8")
    assert "<h1>Hello, World</h1>" in page_html            # rendered body


def test_build_excludes_drafts_unless_requested(tmp_path):
    init_site(tmp_path)
    new_post(tmp_path, "Hidden Draft")                    # draft: true by default

    out = build_site(tmp_path).output_dir
    assert not (out / "hidden-draft.html").exists()

    out = build_site(tmp_path, include_drafts=True).output_dir
    assert (out / "hidden-draft.html").is_file()


def test_build_clean_removes_stale_files(tmp_path):
    init_site(tmp_path)
    out_dir = tmp_path / "dist"
    out_dir.mkdir()
    stale = out_dir / "stale.html"
    stale.write_text("old", encoding="utf-8")

    build_site(tmp_path, clean=True)
    assert not stale.exists()


def test_build_missing_content_dir_errors(tmp_path):
    with pytest.raises(FileNotFoundError):
        build_site(tmp_path)
