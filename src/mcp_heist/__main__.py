"""Module entrypoint for `python -m mcp_heist`."""

from __future__ import annotations

import sys

from mcp_heist.cli import main

if __name__ == "__main__":
    sys.exit(main())
