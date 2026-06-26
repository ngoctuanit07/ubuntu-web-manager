#!/usr/bin/env python3
"""
Ubuntu Web Manager (UWM)

Main Entry Point

Author  : Tuan Nguyen
Project : Ubuntu Web Manager
License : MIT
"""

from __future__ import annotations

import sys
from pathlib import Path

# ------------------------------------------------------------------
# Add project root into python path
# ------------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ------------------------------------------------------------------
# Import CLI
# ------------------------------------------------------------------

try:
    from app.cli import cli
except Exception as exc:
    print("Unable to start Ubuntu Web Manager")
    print(exc)
    sys.exit(1)


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------

def main() -> int:
    """
    Program Entry Point
    """
    try:
        cli()

    except KeyboardInterrupt:
        print("\nCancelled by user.")
        return 130

    except Exception as exc:
        print(f"Fatal Error : {exc}")
        return 1

    return 0


# ------------------------------------------------------------------

if __name__ == "__main__":
    raise SystemExit(main())