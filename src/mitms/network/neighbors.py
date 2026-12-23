"""Read-only view of the Linux neighbor cache.

This reports entries already known to the local kernel. It does not probe
hosts, transmit packets, or alter neighbor-table state.
"""
from __future__ import annotations

import json
import subprocess
from dataclasses import asdict, dataclass
from typing import Any


class NeighborInventoryError(RuntimeError):
    """Raised when the local neighbor cache cannot be read."""


@dataclass(frozen=True)
class NeighborEntry:
    destination: str
    interface: str | None
    link_address: str | None
    state: tuple[str, ...]


def parse_neighbors(payload: str) -> tuple[NeighborEntry, ...]:
    try:
        records: Any = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise NeighborInventoryError("The ip command returned invalid neighbor JSON.") from exc
    if not isinstance(records, list) or any(not isinstance(row, dict) for row in records):
        raise NeighborInventoryError("The ip command returned an unexpected neighbor structure.")

    entries: list[NeighborEntry] = []
    for row in records:
        destination = row.get("dst")
        if not isinstance(destination, str) or not destination:
            raise NeighborInventoryError("A neighbor entry is missing its destination.")
        raw_state = row.get("state", [])
        if isinstance(raw_state, str):
            states = (raw_state,)
        elif isinstance(raw_state, list) and all(isinstance(item, str) for item in raw_state):
            states = tuple(raw_state)
        else:
            states = ()
        entries.append(
            NeighborEntry(
                destination=destination,
                interface=row.get("dev") if isinstance(row.get("dev"), str) else None,
                link_address=row.get("lladdr") if isinstance(row.get("lladdr"), str) else None,
                state=states,
            )
        )
    return tuple(entries)


def collect_neighbors(ip_binary: str = "ip", timeout: float = 5.0) -> list[dict[str, Any]]:
    """Return existing neighbor-cache entries without generating network traffic."""
    try:
        result = subprocess.run(
            [ip_binary, "-j", "neigh", "show"],
            check=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise NeighborInventoryError("The 'ip' utility was not found. Install iproute2.") from exc
    except subprocess.TimeoutExpired as exc:
        raise NeighborInventoryError("Reading the local neighbor cache timed out.") from exc
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or "").strip()
        raise NeighborInventoryError(f"The ip neighbor query failed{': ' + detail if detail else '.'}") from exc
    return [asdict(entry) for entry in parse_neighbors(result.stdout)]
