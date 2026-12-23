import json

import pytest

from mitms.network.inventory import (
    NetworkInventoryError,
    collect_inventory,
    parse_interfaces,
    parse_routes,
)


def test_parse_interfaces_extracts_addresses_and_metadata():
    payload = json.dumps([
        {
            "ifindex": 2,
            "ifname": "eth0",
            "operstate": "UP",
            "mtu": 1500,
            "address": "02:00:00:00:00:01",
            "addr_info": [
                {"family": "inet", "local": "192.0.2.10", "prefixlen": 24, "scope": "global"},
                {"family": "inet6", "local": "2001:db8::10", "prefixlen": 64, "scope": "global"},
            ],
        }
    ])
    interfaces = parse_interfaces(payload)
    assert len(interfaces) == 1
    assert interfaces[0].name == "eth0"
    assert interfaces[0].mac_address == "02:00:00:00:00:01"
    assert interfaces[0].addresses[0].address == "192.0.2.10"
    assert interfaces[0].addresses[1].family == "inet6"


def test_parse_routes_handles_default_and_specific_routes():
    routes = parse_routes(json.dumps([
        {"dst": "default", "gateway": "192.0.2.1", "dev": "eth0", "protocol": "dhcp"},
        {"dst": "192.0.2.0/24", "dev": "eth0", "scope": "link"},
    ]))
    assert routes[0].destination == "default"
    assert routes[0].gateway == "192.0.2.1"
    assert routes[1].destination == "192.0.2.0/24"
    assert routes[1].gateway is None


@pytest.mark.parametrize("payload", ["not json", "{}", '["not an object"]'])
def test_invalid_json_structure_is_rejected(payload):
    with pytest.raises(NetworkInventoryError):
        parse_interfaces(payload)


def test_interface_without_name_is_rejected():
    with pytest.raises(NetworkInventoryError, match="missing its name"):
        parse_interfaces('[{"ifindex": 1}]')


def test_collect_inventory_uses_only_read_only_ip_queries(monkeypatch):
    calls = []

    class Result:
        def __init__(self, stdout):
            self.stdout = stdout

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        if command[-2:] == ["address", "show"]:
            return Result('[{"ifname":"lo","addr_info":[]}]')
        return Result('[{"dst":"default","dev":"eth0"}]')

    monkeypatch.setattr("mitms.network.inventory.subprocess.run", fake_run)
    result = collect_inventory()
    assert result["interfaces"][0]["name"] == "lo"
    assert result["routes"][0]["destination"] == "default"
    assert len(calls) == 2
    assert all(call[0][:2] == ["ip", "-j"] for call in calls)
    assert all(call[1]["shell"] is False for call in calls)
    assert all(call[1]["check"] is True for call in calls)
