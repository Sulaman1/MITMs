"""Command-line interface for MITMs."""

from __future__ import annotations

import argparse
import json
import logging
import sys

from mitms import __version__
from mitms.config import ConfigError, load_config
from mitms.logging_config import configure_logging
from mitms.network.inventory import NetworkInventoryError, collect_inventory
from mitms.network.neighbors import NeighborInventoryError, collect_neighbors

logger = logging.getLogger("mitms")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="mitms",
        description="Defensive, passive-first network diagnostics.",
    )
    parser.add_argument("--config", help="Path to a TOML configuration file.")
    parser.add_argument(
        "--log-level",
        choices=("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"),
        default=None,
        help="Override the configured console log level.",
    )
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("version", help="Show the installed MITMs version")
    commands.add_parser("check-config", help="Validate the selected TOML configuration")
    commands.add_parser(
        "inventory",
        help="Show local network interfaces, addresses, and routes (read-only)",
    )
    commands.add_parser(
        "neighbors",
        help="Show entries already present in the local neighbor cache (read-only)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "version":
        print(f"MITMs {__version__}")
        return 0

    if args.command == "check-config":
        if not args.config:
            parser.error("check-config requires --config PATH")
        try:
            config = load_config(args.config)
        except ConfigError as exc:
            print(f"Configuration error: {exc}", file=sys.stderr)
            return 2
        print(
            "Configuration valid "
            f"(log_level={config.log_level}, passive_only={config.passive_only})"
        )
        return 0

    configure_logging(args.log_level or "INFO")

    if args.command == "inventory":
        try:
            print(json.dumps(collect_inventory(), indent=2))
        except NetworkInventoryError as exc:
            logger.error("%s", exc)
            return 2
        return 0

    if args.command == "neighbors":
        try:
            print(json.dumps({"neighbors": collect_neighbors()}, indent=2))
        except NeighborInventoryError as exc:
            logger.error("%s", exc)
            return 2
        return 0

    logger.info("MITMs %s foundation is ready; no network actions are performed.", __version__)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
