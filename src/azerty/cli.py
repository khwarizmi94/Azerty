from __future__ import annotations

import argparse
from pathlib import Path

from .core import gallery, inventory, load_inventory, restore, write_inventory


def main() -> int:
    parser = argparse.ArgumentParser(prog="azerty")
    subparsers = parser.add_subparsers(dest="command", required=True)
    inv = subparsers.add_parser("inventory")
    inv.add_argument("source", type=Path)
    inv.add_argument("output", type=Path)
    rst = subparsers.add_parser("restore")
    rst.add_argument("source", type=Path)
    rst.add_argument("manifest", type=Path)
    rst.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.command == "inventory":
        write_inventory(inventory(args.source), args.output)
    else:
        restore(args.source, load_inventory(args.manifest), args.destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
