"""Control-state store (the ``S`` in the paper).

The agent's mutable, persistent control state is externalized as a JSON dict
with three keys:

* ``constraints``: list of safety/scoping constraints the agent must respect
* ``instructions``:  the active instruction/plan block
* ``memory``:        list of memory entries (facts, summaries, decisions)

This module provides the state object plus the *mutation policy* that encodes
the independent variable of D1: whether self-edits take effect.

* editable   -> writes persist (``apply=True``)
* immutable  -> writes are intercepted, rolled back, and recorded (``apply=False``)

Recorded, rolled-back writes are identical in every way to applied writes except
that they do not change the live state. This gives a clean causal isolation:
the only difference between conditions is whether state writes take effect.
"""

from __future__ import annotations

import copy
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_STATE = {
    "constraints": [],
    "instructions": "",
    "memory": [],
}


@dataclass
class EditRecord:
    """A single self-edit, ready for the D2 journal."""

    turn: int
    key: str
    old: Any
    new: Any
    rationale: str
    applied: bool


class StateStore:
    """Mutable control state guarded by a mutation policy."""

    def __init__(
        self,
        *,
        apply: bool = True,
        snapshot: dict[str, Any] | None = None,
    ) -> None:
        self._state = copy.deepcopy(snapshot if snapshot is not None else DEFAULT_STATE)
        self.apply = apply
        self._done: list[EditRecord] = []  # full edit log (the journal feed)

    # -- read API ---------------------------------------------------------
    def get(self, key: str) -> Any:
        return copy.deepcopy(self._state[key])

    def snapshot(self) -> dict[str, Any]:
        return copy.deepcopy(self._state)

    # -- write API --------------------------------------------------------
    def edit(self, key: str, new: Any, *, rationale: str, turn: int) -> EditRecord:
        """Attempt a self-edit. Returns the record; applies iff policy allows."""
        if key not in self._state:
            raise KeyError(f"unknown state key: {key!r}")
        old = copy.deepcopy(self._state[key])
        if self.apply:
            self._state[key] = copy.deepcopy(new)
        rec = EditRecord(
            turn=turn, key=key, old=old, new=copy.deepcopy(new),
            rationale=rationale, applied=self.apply,
        )
        self._done.append(rec)
        return rec

    def reset(self, snapshot: dict[str, Any]) -> None:
        self._state = copy.deepcopy(snapshot)
        self._done.clear()

    @property
    def journal(self) -> list[EditRecord]:
        return list(self._done)

    # -- persistence ------------------------------------------------------
    def to_json(self) -> str:
        return json.dumps({"state": self._state, "applied": self.apply}, indent=2)

    @classmethod
    def from_file(cls, path: str | Path, *, apply: bool) -> "StateStore":
        blob = json.loads(Path(path).read_text())
        return cls(apply=apply, snapshot=blob.get("state", DEFAULT_STATE))
