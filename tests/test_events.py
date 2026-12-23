import json

import pytest

from mitms.events import append_events


def test_append_events_writes_jsonl_metadata(tmp_path):
    target = tmp_path / "events.jsonl"
    finding = {
        "type": "neighbor_link_address_changed",
        "destination": "192.0.2.8",
        "previous_link_address": "02:00:00:00:00:01",
        "current_link_address": "02:00:00:00:00:02",
        "severity": "review",
        "unexpected_payload": "must not be stored",
    }

    assert append_events(target, [finding]) == 1
    record = json.loads(target.read_text(encoding="utf-8"))
    assert record["event"]["destination"] == "192.0.2.8"
    assert "unexpected_payload" not in record["event"]
    assert record["recorded_at"].endswith("+00:00")


def test_append_events_appends_without_overwriting(tmp_path):
    target = tmp_path / "events.jsonl"
    finding = {
        "type": "neighbor_link_address_changed",
        "destination": "192.0.2.8",
        "severity": "review",
    }
    assert append_events(target, [finding, finding]) == 2
    assert len(target.read_text(encoding="utf-8").splitlines()) == 2


@pytest.mark.parametrize("finding", [
    {"type": "credential_captured", "severity": "review", "destination": "192.0.2.1"},
    {"type": "neighbor_link_address_changed", "severity": "critical", "destination": "192.0.2.1"},
    {"type": "neighbor_link_address_changed", "severity": "review"},
])
def test_append_events_rejects_unsupported_or_incomplete_records(tmp_path, finding):
    with pytest.raises(ValueError):
        append_events(tmp_path / "events.jsonl", [finding])
