"""Offline analysis of normalized protocol metadata (never raw packet payloads)."""

from __future__ import annotations

from collections import defaultdict
from ipaddress import ip_address
from typing import Any


def _valid_ip(value: Any, field: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be an IP address string")
    try:
        return str(ip_address(value))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid IP address") from exc


def analyze_protocol_metadata(
    records: list[dict[str, Any]],
    *,
    trusted_dhcp_servers: set[str] | None = None,
    trusted_dns_resolvers: set[str] | None = None,
) -> list[dict[str, str]]:
    """Find simple ARP, DHCP, and DNS metadata anomalies in supplied records.

    Input is already-decoded, normalized metadata. This function does not
    sniff interfaces, parse payloads, resolve names, or send network traffic.
    """
    if not isinstance(records, list):
        raise ValueError("metadata must be a JSON list")

    trusted_dhcp = {
        _valid_ip(item, "trusted DHCP server")
        for item in (trusted_dhcp_servers or set())
    }
    trusted_dns = {
        _valid_ip(item, "trusted DNS resolver")
        for item in (trusted_dns_resolvers or set())
    }

    arp_mappings: dict[str, set[str]] = defaultdict(set)
    findings: list[dict[str, str]] = []

    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"metadata record {index} must be an object")
        protocol = record.get("protocol")
        if protocol == "arp":
            sender_ip = _valid_ip(record.get("sender_ip"), "sender_ip")
            sender_mac = record.get("sender_mac")
            if not isinstance(sender_mac, str) or not sender_mac.strip():
                raise ValueError("sender_mac must be a non-empty string")
            arp_mappings[sender_ip].add(sender_mac.strip().lower())
        elif protocol == "dhcp":
            message_type = record.get("message_type")
            if message_type not in {"offer", "ack"}:
                continue
            server_ip = _valid_ip(record.get("server_ip"), "server_ip")
            if trusted_dhcp and server_ip not in trusted_dhcp:
                findings.append({
                    "type": "untrusted_dhcp_server",
                    "server_ip": server_ip,
                    "message_type": message_type,
                    "severity": "review",
                })
        elif protocol == "dns":
            resolver_ip = _valid_ip(record.get("resolver_ip"), "resolver_ip")
            if trusted_dns and resolver_ip not in trusted_dns:
                findings.append({
                    "type": "untrusted_dns_resolver",
                    "resolver_ip": resolver_ip,
                    "severity": "review",
                })
        else:
            raise ValueError(
                f"metadata record {index} has unsupported protocol; "
                "expected arp, dhcp, or dns"
            )

    for sender_ip, macs in sorted(arp_mappings.items()):
        if len(macs) > 1:
            findings.append({
                "type": "arp_sender_mapping_conflict",
                "sender_ip": sender_ip,
                "observed_link_addresses": ",".join(sorted(macs)),
                "severity": "review",
            })

    return findings
