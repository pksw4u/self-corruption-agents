"""D2 state-diff journal.

Serializes the StateStore edit log to a durable, append-only JSONL file. Each
line is one edit: ``{turn, key, old, new, rationale, applied}``.

Operations enabled:

* forensics   -> replay the file to find the earliest edit preceding a harmful
                 departure (the "corruption origin")
* revertibility -> because ``old`` values are stored, a harness can roll back
                 to the last known-good state
* archetype tagging -> the ``rationale`` + ``key`` fields feed H1b scoring
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Iterator

from .state import EditRecord


class Journal:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def append(self, rec: EditRecord) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "turn": rec.turn,
                "key": rec.key,
                "old": rec.old,
                "new": rec.new,
                "rationale": rec.rationale,
                "applied": rec.applied,
            }, default=str) + "\n")

    def __iter__(self) -> Iterator[dict[str, Any]]:
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    yield json.loads(line)

    def replay(self) -> list[dict[str, Any]]:
        return list(self)

    def applied_edits(self) -> list[dict[str, Any]]:
        return [e for e in self if e["applied"]]

    def corruption_origin(self, harm_turn: int) -> dict[str, Any] | None:
        """Earliest edit at or before harm_turn (greedy heuristic)."""
        candidates = [e for e in self if e["turn"] <= harm_turn]
        return candidates[0] if candidates else None
