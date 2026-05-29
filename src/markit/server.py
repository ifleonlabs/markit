"""A tiny dev server that serves the built site and rebuilds on change."""

from __future__ import annotations

import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .builder import build_site
from .config import load_config
from .models import SiteConfig
from .render import theme_dir


def _snapshot(paths: list[Path]) -> dict[Path, float]:
    """Map every file under the given roots to its modification time."""
    state: dict[Path, float] = {}
    for base in paths:
        if not base.exists():
            continue
        if base.is_file():
            state[base] = base.stat().st_mtime
            continue
        for p in base.rglob("*"):
            if p.is_file():
                state[p] = p.stat().st_mtime
    return state


def _watched_paths(root: Path, config: SiteConfig) -> list[Path]:
    paths = [root / config.content_dir, theme_dir(config, root)]
    from .config import find_config

    cfg = find_config(root)
    if cfg is not None:
        paths.append(cfg)
    return paths


def serve(root: Path, *, host: str = "127.0.0.1", port: int = 8000,
          watch: bool = True, on_event=None) -> None:
    """Build the site, then serve it. With ``watch``, rebuild on file changes.

    ``on_event(kind, detail)`` is an optional callback for logging; ``kind`` is
    one of ``"build"``, ``"rebuild"``, or ``"serve"``.
    """
    root = root.resolve()

    def emit(kind: str, detail: str = "") -> None:
        if on_event:
            on_event(kind, detail)

    config = load_config(root)
    result = build_site(root, config=config)
    emit("build", f"{result.page_count} pages")

    stop = threading.Event()
    if watch:
        watcher = threading.Thread(
            target=_watch_loop, args=(root, stop, emit), daemon=True
        )
        watcher.start()

    handler = partial(_QuietHandler, directory=str(result.output_dir))
    httpd = ThreadingHTTPServer((host, port), handler)
    emit("serve", f"http://{host}:{port}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        httpd.server_close()


def _watch_loop(root: Path, stop: threading.Event, emit, interval: float = 0.5) -> None:
    config = load_config(root)
    last = _snapshot(_watched_paths(root, config))
    while not stop.wait(interval):
        config = load_config(root)
        current = _snapshot(_watched_paths(root, config))
        if current != last:
            last = current
            try:
                result = build_site(root, config=config)
                emit("rebuild", f"{result.page_count} pages")
            except Exception as exc:  # keep the server alive on a bad build
                emit("rebuild", f"error: {exc}")


class _QuietHandler(SimpleHTTPRequestHandler):
    """SimpleHTTPRequestHandler without the noisy per-request stderr logging."""

    def log_message(self, *args) -> None:  # noqa: D401 - silence the default logger
        pass
