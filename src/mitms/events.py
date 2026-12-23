"""Append privacy-conscious diagnostic findings to a local JSONL file."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


_ALLOWED_FIELDS = {
    "type",
    "destination",
    "previous_link_address",
    "current_link_address",
    "severity",
}


def append_events(path: str | Path, findings: list[dict[str, Any]]) -> int:
    """Append validated metadata-only findings; return the number written.

    Event records contain only the allow-listed fields emitted by defensive
    detectors. No packet payloads, credentials, or arbitrary input fields are
    persisted.
    """
    target = Path(path)
    records: list[str] = []
    recorded_at = datetime.now(timezone.utc).isoformat()
    for finding in findings:
        if not isinstance(finding, dict):
            raise ValueError("each finding must be an object")
        if finding.get("type") != "neighbor_link_address_changed":
            raise ValueError("unsupported event type")
        if finding.get("severity") != "review":
            raise ValueError("unsupported event severity")
        event = {
            key: value
            for key, value in finding.items()
            if key in _ALLOWED_FIELDS and isinstance(value, (str, int, float, bool))
        }
        if not isinstance(event.get("destination"), str):
            raise ValueError("event destination must be a string")
        records.append(json.dumps(
            {"recorded_at": recorded_at, "event": event},
            sort_keys=True,
        ))

    if records:
        with target.open("a", encoding="utf-8") as stream:
            stream.write("\n".join(records) + "\n")
    return len(records)
