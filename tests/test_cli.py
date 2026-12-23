import json

import pytest

from mitms.cli import main


def test_version_command(capsys):
    assert main(["version"]) == 0
    assert "MITMs 0.1.0" in capsys.readouterr().out


def test_help_is_available(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    assert "Defensive, passive-first network diagnostics" in capsys.readouterr().out


def test_check_neighbors_reports_changed_mapping(monkeypatch, tmp_path, capsys):
    from mitms.network.neighbors import collect_neighbors

    baseline = tmp_path / "baseline.json"
    baseline.write_text(json.dumps({
        "neighbors": [{
            "destination": "192.0.2.1",
            "link_address": "02:00:00:00:00:01",
        }]
    }), encoding="utf-8")
    monkeypatch.setattr(
        "mitms.cli.collect_neighbors",
        lambda: [{
            "destination": "192.0.2.1",
            "link_address": "02:00:00:00:00:02",
        }],
    )
    assert main(["check-neighbors", "--baseline", str(baseline)]) == 1
    assert "neighbor_link_address_changed" in capsys.readouterr().out


def test_check_neighbors_no_change_returns_zero(monkeypatch, tmp_path, capsys):
    baseline = tmp_path / "baseline.json"
    row = {"destination": "192.0.2.1", "link_address": "02:00:00:00:00:01"}
    baseline.write_text(json.dumps({"neighbors": [row]}), encoding="utf-8")
    monkeypatch.setattr("mitms.cli.collect_neighbors", lambda: [row])
    assert main(["check-neighbors", "--baseline", str(baseline)]) == 0
    assert '"findings": []' in capsys.readouterr().out



def test_check_neighbors_can_append_events(monkeypatch, tmp_path, capsys):
    baseline = tmp_path / "baseline.json"
    events = tmp_path / "events.jsonl"
    baseline.write_text(json.dumps({"neighbors": [{
        "destination": "192.0.2.1",
        "link_address": "02:00:00:00:00:01",
    }]}), encoding="utf-8")
    monkeypatch.setattr("mitms.cli.collect_neighbors", lambda: [{
        "destination": "192.0.2.1",
        "link_address": "02:00:00:00:00:02",
    }])

    assert main([
        "check-neighbors",
        "--baseline", str(baseline),
        "--events-out", str(events),
    ]) == 1
    assert len(events.read_text(encoding="utf-8").splitlines()) == 1
    assert "neighbor_link_address_changed" in capsys.readouterr().out
