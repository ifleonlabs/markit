"""Loading site configuration from markit.yaml / markit.yml."""

from __future__ import annotations

from pathlib import Path

import yaml

from .models import SiteConfig

CONFIG_NAMES = ("markit.yaml", "markit.yml")


def find_config(root: Path) -> Path | None:
    """Return the path to the config file in ``root``, if one exists."""
    for name in CONFIG_NAMES:
        candidate = root / name
        if candidate.is_file():
            return candidate
    return None


def load_config(root: Path) -> SiteConfig:
    """Load the site config, falling back to defaults when absent or empty."""
    path = find_config(root)
    if path is None:
        return SiteConfig()
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path.name} must contain a mapping at the top level.")
    return SiteConfig.from_dict(data)
