import pytest

from mitms.network.protocols import analyze_protocol_metadata


def test_detects_arp_sender_mapping_conflict():
    findings = analyze_protocol_metadata([
        {"protocol": "arp", "sender_ip": "192.0.2.10", "sender_mac": "02:00:00:00:00:01"},
        {"protocol": "arp", "sender_ip": "192.0.2.10", "sender_mac": "02:00:00:00:00:02"},
    ])
    assert findings == [{
        "type": "arp_sender_mapping_conflict",
        "sender_ip": "192.0.2.10",
        "observed_link_addresses": "02:00:00:00:00:01,02:00:00:00:00:02",
        "severity": "review",
    }]


def test_detects_untrusted_dhcp_and_dns_when_allowlists_supplied():
    findings = analyze_protocol_metadata([
        {"protocol": "dhcp", "message_type": "offer", "server_ip": "192.0.2.20"},
        {"protocol": "dns", "resolver_ip": "192.0.2.53"},
    ], trusted_dhcp_servers={"192.0.2.1"}, trusted_dns_resolvers={"192.0.2.1"})
    assert {item["type"] for item in findings} == {
        "untrusted_dhcp_server",
        "untrusted_dns_resolver",
    }


def test_ignores_expected_servers_and_non_offer_dhcp_messages():
    findings = analyze_protocol_metadata([
        {"protocol": "dhcp", "message_type": "discover", "server_ip": "192.0.2.20"},
        {"protocol": "dhcp", "message_type": "ack", "server_ip": "192.0.2.1"},
        {"protocol": "dns", "resolver_ip": "192.0.2.53"},
    ], trusted_dhcp_servers={"192.0.2.1"}, trusted_dns_resolvers={"192.0.2.53"})
    assert findings == []


@pytest.mark.parametrize("records", [
    [{"protocol": "arp", "sender_ip": "not-an-ip", "sender_mac": "02:00:00:00:00:01"}],
    [{"protocol": "dns", "resolver_ip": "bad"}],
    [{"protocol": "unknown"}],
    ["not an object"],
])
def test_rejects_invalid_metadata(records):
    with pytest.raises(ValueError):
        analyze_protocol_metadata(records)


def test_does_not_emit_conflict_for_same_mapping_with_case_difference():
    findings = analyze_protocol_metadata([
        {"protocol": "arp", "sender_ip": "192.0.2.10", "sender_mac": "AA:BB:CC:DD:EE:FF"},
        {"protocol": "arp", "sender_ip": "192.0.2.10", "sender_mac": "aa:bb:cc:dd:ee:ff"},
    ])
    assert findings == []
