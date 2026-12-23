# MITMs — Modern, Defensive Network Diagnostics

MITMs is an independent Python 3 modernization inspired by the archived MITMf project. It focuses on defensive network visibility, diagnostics, and safe, explicitly authorized testing.

> **Project status:** Early development. The Python package, configuration validation, CLI foundation, and initial tests are in place. Network diagnostic modules are not implemented yet; this project does not claim feature parity with the legacy project.

## Supported platforms

Ubuntu and Kali Linux are first-class development and test targets. The core package uses Python's standard library and supports Python 3.11 or newer. Optional network-interface features will be isolated behind platform-aware adapters and tested on both distributions.

## Safety scope

MITMs is designed for passive monitoring and controlled diagnostics. It will not implement credential capture, ARP/DHCP/DNS/LLMNR/NBT-NS/mDNS poisoning, traffic redirection or interception, TLS interception or SSL stripping, deceptive captive portals, browser/content injection, keylogging, exploit or payload delivery, session hijacking, or covert client screenshots.

## Modernization plan

| Legacy area | New direction | Status |
|---|---|---|
| Core framework and CLI | Python 3 package, configuration validation, console logging | Foundation implemented |
| Packet inspection | Passive protocol metadata and diagnostics | Planned |
| ARP/DHCP/DNS/Responder tools | Detection of suspicious announcements and configuration anomalies | Planned |
| HTTP/DNS/SMB services | Local-only, explicit test fixtures | Planned |
| NetCreds, SMBAuth, SMBTrap | Credential collection removed | Removed |
| SSLstrip, injection, FilePwn, HTA drive-by, BrowserSniper, JSkeylogger | Interception, injection, and payload delivery removed | Removed |
| BrowserProfiler and ScreenShotter | Privacy-preserving, explicit opt-in diagnostics only | Replaced / planned |
| Upsidedownternet | Standalone transformation of user-supplied local images | Planned |
| Replace | Safe transformations of explicitly supplied local test files | Planned |
| API and configuration | Local diagnostics API with secure defaults | Planned |

Statuses will be updated as modules are implemented and tested. A module will not be marked complete until it has working tests and documented behavior.

## Requirements

- Python 3.11 or newer
- Ubuntu or Kali Linux for the supported Linux targets
- A virtual environment for installation

## Development setup

The same commands work on Ubuntu and Kali:

```bash
git clone https://github.com/Sulaman1/MITMs.git
cd MITMs

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest
```

On a minimal installation, install Python and venv support first:

Ubuntu:
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

Kali Linux:
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git
```

Using a virtual environment avoids modifying the operating system's externally managed Python installation (PEP 668).

## CLI

After installation:

```bash
mitms --help
mitms version
mitms --config config.example.toml check-config
```

The current CLI validates configuration and reports the package version. It does not perform network operations yet.

## Continuous integration

GitHub Actions tests Python 3.11, 3.12, and 3.13 on Ubuntu, and runs the test suite in a Kali rolling container. A passing workflow is required before features are marked complete.

## Project principles

- Passive by default; no traffic manipulation.
- Use only on networks and systems you own or are explicitly authorized to assess.
- Minimize collection and retention of network data.
- Safe defaults, clear logs, and explicit opt-in for active diagnostics.
- Tests and documentation for every retained module.

## Relationship to the original project

This is an independent modernization effort. The archived MITMf project remains unchanged. Before adapting any original source code, its license and applicable attribution requirements will be reviewed.
