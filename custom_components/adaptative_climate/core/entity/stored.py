"""Stored data of the AC entity (ENT-DATA-1, ENT-DATA-2), fingerprint check at start (ARCHITECTURE ARCH-23)."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

from ..model.entry_config import EntryConfig
from ..model.values import FAN_SWING_SETTINGS, OFF, PHASES, TARGETS, as_number

PART = "entity"


@dataclass
class EntityStored:
    """The stored data of the entity (ENT-DATA-1)."""

    mode: str = OFF
    last_used: str | None = None
    phase: str | None = None
    #: The active source of the stored mode is forced (ENT-MONO-3, ENT-PHASE-9).
    forced: bool = False
    targets: dict[str, float | None] = field(
        default_factory=lambda: dict.fromkeys(TARGETS)
    )
    humidity: float | None = None
    #: The state of the outside control switch (ENT-OUT-3).
    outside_control: bool = True
    memory: dict[str, dict[str, str]] = field(default_factory=dict)
    fingerprint: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Stored form."""
        return {
            "mode": self.mode,
            "last_used": self.last_used,
            "phase": self.phase,
            "forced": self.forced,
            "targets": dict(self.targets),
            "humidity": self.humidity,
            "outside_control": self.outside_control,
            "memory": {key: dict(values) for key, values in self.memory.items()},
            "fingerprint": self.fingerprint,
        }


def restore(
    data: Any, entry: EntryConfig, memory_keys: set[str]
) -> tuple[EntityStored, bool]:
    """Restore each value alone (ENT-DATA-1, ENT-DATA-2); second: configuration changed."""
    stored = EntityStored(fingerprint=entry.fingerprint)
    if not isinstance(data, Mapping):
        return stored, False
    mode = data.get("mode")
    if isinstance(mode, str) and mode in entry.modes:
        stored.mode = mode
    last_used = data.get("last_used")
    if isinstance(last_used, str) and last_used in entry.modes:
        stored.last_used = last_used
    phase = data.get("phase")
    if phase in PHASES and stored.mode == "heat_cool" and entry.bi_source:
        stored.phase = phase
    forced = data.get("forced")
    if isinstance(forced, bool) and stored.mode != OFF:
        stored.forced = forced
    targets = data.get("targets")
    if isinstance(targets, Mapping):
        for name in TARGETS:
            stored.targets[name] = as_number(targets.get(name))
    stored.humidity = as_number(data.get("humidity"))  # ENT-DATA-1, ENT-DATA-2
    outside_control = data.get("outside_control")
    if isinstance(outside_control, bool):
        stored.outside_control = outside_control
    memory = data.get("memory")
    if isinstance(memory, Mapping):
        for key, values in memory.items():
            if key not in memory_keys or not isinstance(values, Mapping):
                continue  # memory of a mode no longer configured: dropped
            kept = {
                name: value
                for name, value in values.items()
                if name in FAN_SWING_SETTINGS and isinstance(value, str)
            }
            if kept:
                stored.memory[key] = kept
    # Configuration changed (ENT-INIT-4): stored mode off, phase and forcing forgotten
    # (ENT-TYPE-7).
    previous = data.get("fingerprint")
    changed = (
        isinstance(previous, str) and bool(previous) and previous != entry.fingerprint
    )
    if changed:
        stored.mode = OFF
        stored.phase = None
        stored.forced = False
    return stored, changed
