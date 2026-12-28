"""Plan participant folders without moving, copying or overwriting recordings."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


def participant_number(name: str) -> str:
    match = re.fullmatch(r"participants?[ _-]*(\d+)", name.strip(), re.I | re.ASCII)
    if not match:
        raise ValueError("Expected Participant followed by a numeric ID")
    return match[1]


@dataclass(frozen=True)
class Pair:
    recording_id: str
    participant_number: str
    raw: Path
    mapper: Path
    destination: Path


def plan(
    raw: Iterable[tuple[str, str, Path]], mapper: Iterable[tuple[str, Path]], root: Path
) -> list[Pair]:
    """Pair (recording ID, participant label, path) with (recording ID, path)."""
    mapped = {}
    for rec, path in mapper:
        if not rec.strip() or rec in mapped:
            raise ValueError("Empty or duplicate mapper recording ID")
        mapped[rec] = Path(path)
    result = []
    seen = set()
    for rec, label, path in raw:
        number = participant_number(label)
        dest = Path(root) / ("Participant_" + number)
        if number in seen or dest.exists():
            raise ValueError(f"Repeated participant or existing folder: {number}")
        if rec not in mapped:
            raise ValueError("Missing mapper or repeated raw recording ID")
        result.append(Pair(rec, number, Path(path), mapped.pop(rec), dest))
        seen.add(number)
    if mapped:
        raise ValueError("Unpaired mapper recording")
    return sorted(
        result, key=lambda r: (int(r.participant_number), r.participant_number)
    )
