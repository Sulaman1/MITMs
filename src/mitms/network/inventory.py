"""Read-only Linux network interface and route inventory.

This module invokes only ``ip -j address show`` and ``ip -j route show``.
It does not open sockets, send probes, modify interfaces, or require root.
"""

from __future__ import annotations

import json
import subprocess
from dataclasses import asdict, dataclass
from typing import Any


class NetworkInventoryError(RuntimeError):
    """Raised when local network inventory cannot be read safely."""


@dataclass(frozen=True)
class InterfaceAddress:
    family: str
    address: str
    prefix_length: int
    scope: str | None = None


@dataclass(frozen=True)
class NetworkInterface:
    name: str
    index: int | None
    state: str | None
    mtu: int | None
    mac_address: str | None
    addresses: tuple[InterfaceAddress, ...]


@dataclass(frozen=True)
class NetworkRoute:
    destination: str
    gateway: str | None
    interface: str | None
    protocol: str | None
    scope: str | None


def _decode_json(payload: str, description: str) -> list[dict[str, Any]]:
    try:
        value = json.loads(payload)
    except json.JSONDecodeError as exc:
        raise NetworkInventoryError(f"The ip command returned invalid {description} JSON.") from exc
    if not isinstance(value, list) or any(not isinstance(item, dict) for item in value):
        raise NetworkInventoryError(f"The ip command returned an unexpected {description} structure.")
    return value


def parse_interfaces(payload: str) -> tuple[NetworkInterface, ...]:
    """Parse the JSON output of ``ip -j address show``."""
    records = _decode_json(payload, "interface")
    interfaces: list[NetworkInterface] = []
    for record in records:
        name = record.get("ifname")
        if not isinstance(name, str) or not name:
            raise NetworkInventoryError("An interface record is missing its name.")
        addresses: list[InterfaceAddress] = []
        raw_addresses = record.get("addr_info", [])
        if not isinstance(raw_addresses, list):
            raise NetworkInventoryError(f"Interface {name!r} has invalid address information.")
        for item in raw_addresses:
            if not isinstance(item, dict):
                raise NetworkInventoryError(f"Interface {name!r} has an invalid address entry.")
            address = item.get("local")
            family = item.get("family")
            prefix = item.get("prefixlen")
            if isinstance(address, str) and isinstance(family, str) and isinstance(prefix, int):
                addresses.append(InterfaceAddress(family, address, prefix, item.get("scope")))
        interfaces.append(
            NetworkInterface(
                name=name,
                index=record.get("ifindex") if isinstance(record.get("ifindex"), int) else None,
                state=record.get("operstate") if isinstance(record.get("operstate"), str) else None,
                mtu=record.get("mtu") if isinstance(record.get("mtu"), int) else None,
                mac_address=record.get("address") if isinstance(record.get("address"), str) else None,
                addresses=tuple(addresses),
            )
        )
    return tuple(interfaces)


def parse_routes(payload: str) -> tuple[NetworkRoute, ...]:
    """Parse the JSON output of ``ip -j route show``."""
    records = _decode_json(payload, "route")
    routes: list[NetworkRoute] = []
    for record in records:
        destination = record.get("dst", "default")
        if not isinstance(destination, str):
            raise NetworkInventoryError("A route record has an invalid destination.")
        routes.append(
            NetworkRoute(
                destination=destination,
                gateway=record.get("gateway") if isinstance(record.get("gateway"), str) else None,
                interface=record.get("dev") if isinstance(record.get("dev"), str) else None,
                protocol=record.get("protocol") if isinstance(record.get("protocol"), str) else None,
                scope=record.get("scope") if isinstance(record.get("scope"), str) else None,
            )
        )
    return tuple(routes)


def _run_ip(arguments: list[str], ip_binary: str, timeout: float) -> str:
    try:
        result = subprocess.run(
            [ip_binary, "-j", *arguments],
            check=True,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
        )
    except FileNotFoundError as exc:
        raise NetworkInventoryError("The 'ip' utility was not found. Install the iproute2 package.") from exc
    except subprocess.TimeoutExpired as exc:
        raise NetworkInventoryError("The ip command timed out while reading local network state.") from exc
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or "").strip()
        raise NetworkInventoryError(f"The ip command failed{': ' + detail if detail else '.'}") from exc
    return result.stdout


def collect_inventory(ip_binary: str = "ip", timeout: float = 5.0) -> dict[str, Any]:
    """Return local interface and route metadata using read-only iproute2 queries."""
    interfaces = parse_interfaces(_run_ip(["address", "show"], ip_binary, timeout))
    routes = parse_routes(_run_ip(["route", "show"], ip_binary, timeout))
    return {
        "interfaces": [asdict(interface) for interface in interfaces],
        "routes": [asdict(route) for route in routes],
    }
