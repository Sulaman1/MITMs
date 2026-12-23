from mitms.network.anomalies import detect_neighbor_changes


def test_detect_neighbor_link_address_change():
    baseline = [{"destination": "192.0.2.1", "link_address": "02:00:00:00:00:01"}]
    current = [{"destination": "192.0.2.1", "link_address": "02:00:00:00:00:02"}]
    findings = detect_neighbor_changes(current, baseline)
    assert len(findings) == 1
    assert findings[0]["type"] == "neighbor_link_address_changed"
    assert findings[0]["severity"] == "review"


def test_same_mac_case_insensitive_is_not_flagged():
    baseline = [{"destination": "192.0.2.1", "link_address": "AA:BB:CC:DD:EE:FF"}]
    current = [{"destination": "192.0.2.1", "link_address": "aa:bb:cc:dd:ee:ff"}]
    assert detect_neighbor_changes(current, baseline) == []


def test_missing_mac_and_new_hosts_are_not_flagged():
    baseline = [{"destination": "192.0.2.1", "link_address": "02:00:00:00:00:01"}]
    current = [
        {"destination": "192.0.2.1", "link_address": None},
        {"destination": "192.0.2.2", "link_address": "02:00:00:00:00:02"},
    ]
    assert detect_neighbor_changes(current, baseline) == []
