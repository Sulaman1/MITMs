# MITMs — Modern, Defensive Network Diagnostics

MITMs is an independent Python 3 modernization inspired by the archived MITMf project. It focuses on defensive network visibility, diagnostics, and safe, explicitly authorized testing.

> **Project status:** Early development. Modules are being rebuilt and tested individually; this repository does not claim feature parity with the legacy project.

## Safety scope

MITMs is designed for passive monitoring and controlled diagnostics. It will not implement credential capture, ARP/DHCP/DNS/LLMNR/NBT-NS/mDNS poisoning, traffic redirection or interception, TLS interception or SSL stripping, deceptive captive portals, browser/content injection, keylogging, exploit or payload delivery, session hijacking, or covert client screenshots.

## Modernization plan

| Legacy area | New direction | Status |
|---|---|---|
| Core framework and CLI | Python 3 package, typed configuration, structured logging | Scaffold planned |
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
- Linux recommended for optional network-interface diagnostics
- A virtual environment for installation

## Development setup

```bash
git clone https://github.com/Sulaman1/MITMs.git
cd MITMs

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
pytest
```

Using a virtual environment avoids modifying the operating system's externally managed Python installation (PEP 668).

## Initial CLI target

Once the CLI scaffold is implemented:

```bash
mitms --help
mitms version
```

## Project principles

- Passive by default; no traffic manipulation.
- Use only on networks and systems you own or are explicitly authorized to assess.
- Minimize collection and retention of network data.
- Safe defaults, clear logs, and explicit opt-in for active diagnostics.
- Tests and documentation for every retained module.

## Relationship to the original project

This is an independent modernization effort. The archived MITMf project remains unchanged. Before adapting any original source code, its license and applicable attribution requirements will be reviewed.
