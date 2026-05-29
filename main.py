"""Convenience entry point so you can run the CLI without installing.

    python main.py init
    python main.py build
    python main.py serve
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from markit.cli import app  # noqa: E402

if __name__ == "__main__":
    app()
