"""Command-line interface for markit."""

from __future__ import annotations

import sys
from pathlib import Path

import typer
from rich.console import Console

from . import scaffold
from .builder import build_site
from .config import load_config
from .server import serve as serve_site

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except (AttributeError, ValueError):
        pass

app = typer.Typer(
    help="markit — a small static site generator. Turn Markdown into a website.",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


@app.command()
def init(
    directory: Path = typer.Argument(Path("."), help="Where to create the site."),
) -> None:
    """Scaffold a starter site (config + sample content)."""
    created = scaffold.init_site(directory)
    if not created:
        console.print("[yellow]Nothing created — files already exist here.[/yellow]")
        return
    console.print("[green]Created a starter site:[/green]")
    for path in created:
        console.print(f"  • {path}")
    console.print("\nNext: [cyan]markit serve[/cyan] to preview, or [cyan]markit build[/cyan] to generate.")


@app.command()
def build(
    directory: Path = typer.Argument(Path("."), help="Site root."),
    drafts: bool = typer.Option(False, "--drafts", help="Include pages marked draft."),
    clean: bool = typer.Option(False, "--clean", help="Wipe the output dir first."),
) -> None:
    """Build the site into the output directory."""
    result = build_site(directory, include_drafts=drafts, clean=clean)
    console.print(
        f"[green]Built {result.page_count} page(s)[/green] "
        f"and copied {result.assets_copied} asset(s) → [cyan]{result.output_dir}[/cyan]"
    )


@app.command()
def serve(
    directory: Path = typer.Argument(Path("."), help="Site root."),
    host: str = typer.Option("127.0.0.1", "--host", help="Bind address."),
    port: int = typer.Option(8000, "--port", "-p", help="Port to serve on."),
    watch: bool = typer.Option(True, "--watch/--no-watch", help="Rebuild on changes."),
) -> None:
    """Build, then serve the site locally with live rebuild."""
    def log(kind: str, detail: str) -> None:
        if kind == "build":
            console.print(f"[green]Built[/green] {detail}")
        elif kind == "rebuild":
            colour = "red" if detail.startswith("error") else "green"
            console.print(f"[{colour}]Rebuilt[/{colour}] {detail}")
        elif kind == "serve":
            console.print(f"[bold cyan]Serving at {detail}[/bold cyan]  (Ctrl+C to stop)")

    try:
        serve_site(directory, host=host, port=port, watch=watch, on_event=log)
    except OSError as exc:
        console.print(f"[red]Could not start server:[/red] {exc}")
        raise typer.Exit(1)


@app.command()
def new(
    title: str = typer.Argument(..., help="Title of the new post."),
    directory: Path = typer.Argument(Path("."), help="Site root."),
) -> None:
    """Create a new (draft) post from a title."""
    config = load_config(directory)
    try:
        path = scaffold.new_post(directory, title, content_dir=config.content_dir)
    except FileExistsError as exc:
        console.print(f"[red]Already exists:[/red] {exc}")
        raise typer.Exit(1)
    console.print(f"[green]Created[/green] {path}")


if __name__ == "__main__":
    app()
