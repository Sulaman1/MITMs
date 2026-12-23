# MITMs — Modern, Defensive Network Diagnostics

MITMs is an independent Python 3 modernization inspired by the archived MITMf project. It focuses on defensive network visibility, diagnostics, and safe, explicitly authorized testing.

> **Project status:** Early development. The Python package, configuration validation, CLI foundation, read-only Linux interface/route inventory, and read-only neighbor-cache inventory are implemented. Other diagnostic modules remain planned; this project does not claim feature parity with the legacy project.

## Supported platforms

Ubuntu and Kali Linux are first-class development and test targets. The core package uses Python's standard library and supports Python 3.11 or newer. Linux inventory uses `iproute2`, available on both supported distributions.

## Safety scope

MITMs is designed for passive monitoring and controlled diagnostics. It will not implement credential capture, ARP/DHCP/DNS/LLMNR/NBT-NS/mDNS poisoning, traffic redirection or interception, TLS interception or SSL stripping, deceptive captive portals, browser/content injection, keylogging, exploit or payload delivery, session hijacking, or covert client screenshots.

## Modernization plan

| Legacy area | New direction | Status |
|---|---|---|
| Core framework and CLI | Python 3 package, configuration validation, console logging | Implemented |
| Network interfaces and routes | Read-only local metadata via `ip -j`; no probes or changes | Implemented; tests added |
| Device inventory | Existing Linux neighbor-cache entries; no discovery probes | Implemented; tests added |
| Neighbor anomaly checks | Compare current neighbor-cache IP/MAC mappings against a user-supplied baseline | Implemented; tests added |
| Packet inspection | Passive protocol metadata and diagnostics | Planned |
| ARP monitoring | Detection based on observed metadata and explicit baseline comparisons | Planned |
| DHCP and DNS monitoring | Detection of suspicious announcements and configuration anomalies | Planned |
| LLMNR / NBT-NS / mDNS monitoring | Detection of suspicious name-resolution activity | Planned |
| HTTP/DNS/SMB services | Local-only, explicit test fixtures | Planned |
| Network event monitoring | Append validated neighbor-change findings to local JSONL; metadata only | Implemented; tests added |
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
- `iproute2` (provides the `ip` command)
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

On a minimal installation:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip git iproute2
```

Using a virtual environment avoids modifying the operating system's externally managed Python installation (PEP 668).

## CLI

```bash
mitms --help
mitms version
mitms --config config.example.toml check-config
mitms inventory
mitms neighbors
mitms check-neighbors --baseline neighbors-baseline.json
mitms check-neighbors --baseline neighbors-baseline.json --events-out events.jsonl
```

- `mitms inventory` prints local interface names, operational state, MTU, MAC addresses, assigned IP addresses, and routing-table metadata.
- `mitms neighbors` prints entries already present in the local Linux neighbor cache, including destination, interface, link-layer address, and kernel state.

Both inventory commands use read-only `ip -j` queries. They do not send probes, open network connections, change network settings, or require root privileges. Neighbor-cache contents may be incomplete or stale; this command is not an active network scanner.

To compare a saved snapshot, first save the output of `mitms neighbors` to a JSON file, then run `mitms check-neighbors --baseline neighbors-baseline.json`. Exit code `1` means one or more IP-to-MAC changes need review; it is not proof of an attack. Exit code `0` means no differences were detected, and `2` indicates an error. The comparison does not create or update the baseline automatically. Add `--events-out events.jsonl` to append detected neighbor-mapping changes as newline-delimited JSON records with a UTC timestamp. The event writer allow-lists the finding fields and excludes arbitrary extra fields; it does not store packet contents or credentials. The file is appended to, not overwritten.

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
