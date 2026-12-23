"""Defensive comparison of neighbor-cache snapshots.

This is a local metadata comparison only. It does not poison, probe, or
modify the neighbor table.
"""
from __future__ import annotations

from typing import Any


def detect_neighbor_changes(
    current: list[dict[str, Any]],
    baseline: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """Report IP-to-link-address changes between two supplied snapshots."""
    old = {
        row["destination"]: row["link_address"]
        for row in baseline
        if isinstance(row, dict)
        and isinstance(row.get("destination"), str)
        and isinstance(row.get("link_address"), str)
    }
    findings: list[dict[str, str]] = []
    for row in current:
        if not isinstance(row, dict):
            continue
        address = row.get("destination")
        mac = row.get("link_address")
        if not isinstance(address, str) or not isinstance(mac, str):
            continue
        previous = old.get(address)
        if previous is not None and previous.lower() != mac.lower():
            findings.append({
                "type": "neighbor_link_address_changed",
                "destination": address,
                "previous_link_address": previous,
                "current_link_address": mac,
                "severity": "review",
            })
    return findings
