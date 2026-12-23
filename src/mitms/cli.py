"""Command-line interface for MITMs."""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path

from mitms import __version__
from mitms.config import ConfigError, load_config
from mitms.events import append_events
from mitms.logging_config import configure_logging
from mitms.network.anomalies import detect_neighbor_changes
from mitms.network.inventory import NetworkInventoryError, collect_inventory
from mitms.network.neighbors import NeighborInventoryError, collect_neighbors
from mitms.network.protocols import analyze_protocol_metadata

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
    check_neighbors = commands.add_parser(
        "check-neighbors",
        help="Compare the current neighbor cache with a saved JSON baseline",
    )
    check_neighbors.add_argument(
        "--events-out",
        help="Append detected metadata-only findings to this local JSONL file",
    )
    metadata = commands.add_parser(
        "analyze-metadata",
        help="Analyze an offline JSON file of normalized ARP/DHCP/DNS metadata",
    )
    metadata.add_argument("--input", required=True, help="JSON file containing metadata records")
    metadata.add_argument(
        "--trusted-dhcp-server",
        action="append",
        default=[],
        help="Expected DHCP server IP; repeat for multiple servers",
    )
    metadata.add_argument(
        "--trusted-dns-resolver",
        action="append",
        default=[],
        help="Expected DNS resolver IP; repeat for multiple resolvers",
    )
    check_neighbors.add_argument(
        "--baseline",
        required=True,
        help="JSON file containing a previous 'neighbors' command result",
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

    if args.command == "check-neighbors":
        try:
            baseline_data = json.loads(Path(args.baseline).read_text(encoding="utf-8"))
            baseline = baseline_data.get("neighbors") if isinstance(baseline_data, dict) else baseline_data
            if not isinstance(baseline, list):
                raise ValueError("baseline must be a JSON list or an object containing a 'neighbors' list")
            findings = detect_neighbor_changes(collect_neighbors(), baseline)
            if args.events_out:
                written = append_events(args.events_out, findings)
                logger.info("Appended %d event(s) to %s", written, args.events_out)
        except (OSError, json.JSONDecodeError, ValueError, NeighborInventoryError) as exc:
            logger.error("Unable to check neighbor baseline: %s", exc)
            return 2
        print(json.dumps({"findings": findings}, indent=2))
        return 1 if findings else 0

    logger.info("MITMs %s foundation is ready; no network actions are performed.", __version__)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
