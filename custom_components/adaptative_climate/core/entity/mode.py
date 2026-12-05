"""ACmom: mode management of the AC entity: mono/bi-source, phase, AC.wanted (spec §1.3.3)."""

from typing import TYPE_CHECKING

from ..model.events import (
    ACSEM_TARGETS_CHANGED,
    ACSTM_ENTERED,
    ACSTM_LEFT,
    S_OFF,
    S_STATE_EVENTS,
    S_TEMPERATURE,
    S_UNDISCOVERED,
    S_UNUSABLE,
    S_USABLE,
    T_TEMPERATURE,
    Event,
)
from ..model.values import COOL, HEAT, HIGH, LOW, PHASES, other_phase
from . import reference

if TYPE_CHECKING:
    from .entity import ACEntity

NO_PHASE = "NO_PHASE"
PHASE = "PHASE"
WAITING_PHASE = "WAITING_PHASE"


class ModeManagement:
    """ACmom: the phase of the bi-source heat_cool (§1.3.3.2.2)."""

    def __init__(self, entity: ACEntity) -> None:
        """Initialize the mode management, in NO_PHASE."""
        self._entity = entity
        self.state = NO_PHASE
        self.phase: str | None = None
        self._undiscovered: set[str] = set()

    def handle(self, event: Event) -> None:
        """Transitions of §1.3.3.2.2."""
        entity = self._entity
        if not entity.entry.bi_source:
            return
        kind = event.kind
        was_undiscovered = event.sender in self._undiscovered
        if kind == S_UNDISCOVERED:
            self._undiscovered.add(event.sender)
        elif kind in S_STATE_EVENTS or kind == S_USABLE:
            self._undiscovered.discard(event.sender)

        if kind == ACSTM_ENTERED:
            self._enter()
        elif kind == ACSTM_LEFT:
            self.state = NO_PHASE
            self._set_phase(None)
        elif self.state == NO_PHASE:
            return
        elif kind == T_TEMPERATURE or (
            kind == S_TEMPERATURE and event.sender in self._phase_sources()
        ):
            self._check()
        elif (
            kind == S_OFF and event.sender in self._phase_sources() and was_undiscovered
        ):
            self._check()  # discovery of a phase source
        elif kind == ACSEM_TARGETS_CHANGED:
            self._check()
        elif kind == S_UNUSABLE and event.sender == self._source(self.phase):
            if self.state == PHASE:
                self.state = WAITING_PHASE
        elif kind == S_USABLE and event.sender == self._source(self.phase):
            if self.state == WAITING_PHASE:
                self.state = PHASE

    # --- Helpers -------------------------------------------------------------------

    def _source(self, phase: str | None) -> str | None:
        return self._entity.entry.phase_source(phase) if phase else None

    def _phase_sources(self) -> set[str]:
        return {self._entity.entry.phase_source(p) for p in PHASES}

    def _set_phase(self, phase: str | None) -> None:
        self.phase = phase
        stored = self._entity.stored
        if stored.phase != phase:
            stored.phase = phase
            self._entity.save()

    def _undiscovered_phase(self, phase: str) -> bool:
        return self._entity.source_state(
            self._entity.entry.phase_source(phase)
        ).undiscovered

    # --- Transitions -----------------------------------------------------------------

    def _enter(self) -> None:
        """Choice `entering`: the phase is chosen again (ENT-PHASE-1, ENT-WANT-1)."""
        phase = self.wanted_entering()
        self._set_phase(phase)
        available = self._entity.source_state(self._source(phase)).available
        self.state = PHASE if available else WAITING_PHASE
        self._entity.stm.apply_phase(phase)

    def _check(self) -> None:
        """A new reading or a change of the targets: switch the phase if wanted (ENT-PHASE-2)."""
        wanted = self.wanted_switch()
        if wanted == self.phase:
            return
        state = self._entity.source_state(self._source(wanted))
        if state.available:
            self.state = PHASE
        elif state.unusable and self.state == PHASE:
            self.state = WAITING_PHASE
        else:
            # Safety net (not reached): the other combinations change nothing
            return
        self._set_phase(wanted)
        self._entity.stm.apply_phase(wanted)

    # --- AC.wanted (§1.3.3.2.2) ---------------------------------------------------------

    def _thresholds(self) -> tuple[float, float] | None:
        """ENT-WANT-4: (heat threshold, cool threshold); None without targets, or low above high."""
        entry = self._entity.entry
        targets = self._entity.stored.targets
        low, high = targets[LOW], targets[HIGH]
        if low is None or high is None or low > high:
            return None
        anticipation = max(
            0.0, min(entry.phase_anticipation, (high - low - entry.min_gap) / 2)
        )
        return low + anticipation, high - anticipation

    def wanted_entering(self) -> str:
        """ENT-WANT-1: beyond a threshold, that side; else the phase in place."""
        ref = reference.reference(self._entity)
        thresholds = self._thresholds()
        phase: str | None = None
        if ref is not None and thresholds is not None:
            heat_threshold, cool_threshold = thresholds
            if ref > cool_threshold:
                phase = COOL
            elif ref < heat_threshold:
                phase = HEAT
        if phase is None:
            phase = self._phase_in_place(ref)
        if self._undiscovered_phase(phase):
            phase = other_phase(phase)
        return phase

    def _phase_in_place(self, ref: float | None) -> str:
        """ENT-WANT-1, no threshold decides: the phase running, else stored, else closest target."""
        entity = self._entity
        for phase in PHASES:
            if entity.source_state(self._source(phase)).runs(phase):
                return phase
        if entity.stored.phase:
            return entity.stored.phase
        low, high = entity.stored.targets[LOW], entity.stored.targets[HIGH]
        if ref is not None and low is not None and high is not None:
            return HEAT if abs(ref - low) <= abs(ref - high) else COOL
        return HEAT

    def wanted_switch(self) -> str | None:
        """ENT-WANT-3: switching phase after entering, on the thresholds (ENT-WANT-4)."""
        phase = self.phase
        thresholds = self._thresholds()
        if phase is None or thresholds is None:
            return phase
        heat_threshold, cool_threshold = thresholds
        local_low, local_high = reference.local_temperatures(self._entity)
        if phase == HEAT:
            if (
                local_high is not None
                and local_high > cool_threshold
                and not self._undiscovered_phase(COOL)
            ):
                return COOL
        elif (
            local_low is not None
            and local_low < heat_threshold
            and not self._undiscovered_phase(HEAT)
        ):
            return HEAT
        return phase
