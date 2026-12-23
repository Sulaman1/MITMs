import json

import pytest

from mitms.network.neighbors import (
    NeighborInventoryError,
    collect_neighbors,
    parse_neighbors,
)


def test_parse_neighbor_entries():
    entries = parse_neighbors(json.dumps([
        {"dst": "192.0.2.1", "dev": "eth0", "lladdr": "02:00:00:00:00:01", "state": ["REACHABLE"]},
        {"dst": "192.0.2.2", "dev": "wlan0", "state": "STALE"},
    ]))
    assert entries[0].destination == "192.0.2.1"
    assert entries[0].link_address == "02:00:00:00:00:01"
    assert entries[0].state == ("REACHABLE",)
    assert entries[1].link_address is None
    assert entries[1].state == ("STALE",)


@pytest.mark.parametrize("payload", ["bad json", "{}", '[null]', '[{}]'])
def test_invalid_neighbor_data_is_rejected(payload):
    with pytest.raises(NeighborInventoryError):
        parse_neighbors(payload)


def test_collect_neighbors_runs_read_only_command(monkeypatch):
    calls = []

    class Result:
        stdout = '[{"dst":"192.0.2.1","dev":"eth0","state":["STALE"]}]'

    def fake_run(command, **kwargs):
        calls.append((command, kwargs))
        return Result()

    monkeypatch.setattr("mitms.network.neighbors.subprocess.run", fake_run)
    result = collect_neighbors()
    assert result[0]["destination"] == "192.0.2.1"
    assert calls[0][0] == ["ip", "-j", "neigh", "show"]
    assert calls[0][1]["shell"] is False
    assert calls[0][1]["check"] is True
