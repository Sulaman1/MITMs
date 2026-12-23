from mitms.cli import main


def test_version_command(capsys):
    assert main(["version"]) == 0
    assert "MITMs 0.1.0" in capsys.readouterr().out


def test_help_is_available(capsys):
    assert main(["--help"]) == 0
