"""ACmom: mode management of the AC entity (ARCHITECTURE ARCH-17).

Starts the algorithm of the mode at each entry of ON(m), gives it the
events, and stops it at each exit (ENT-TYPE-7). AC.run and AC.rest
(ENT-TYPE-6), used by both algorithms.
"""

from typing import TYPE_CHECKING

from ...model.events import (
    ACSTM_ENTERED,
    ACSTM_LEFT,
    S_OFF,
    S_STATE_EVENTS,
    S_UNDISCOVERED,
    S_USABLE,
    U_SET_MODE,
    U_SET_SETTINGS,
    Event,
)
from ...model.values import OFF
from .bi import BiSource
from .mono import MonoSource

if TYPE_CHECKING:
    from ..entity import ACEntity


class ModeManagement:
    """ACmom: the algorithm of the current mode, a sub-machine of ON(m) (ENT-TYPE-7)."""

    def __init__(self, entity: ACEntity) -> None:
        """Initialize the mode management, with no algorithm running."""
        self._entity = entity
        self.algorithm: MonoSource | BiSource | None = None
        #: The current phase of a bi-source heat_cool, kept in WAITING(heat_cool) entered
        #: from ON(heat_cool); None until a phase is chosen after a restart (attribute `phase`).
        self.phase: str | None = None
        self._undiscovered: set[str] = set()
        #: The event handled is the discovery of a source (S=>AC_off from UNDISCOVERED).
        self.discovery = False

    def handle(self, event: Event) -> None:
        """Start, stop, or give the event to the algorithm of the mode."""
        kind = event.kind
        self.discovery = kind == S_OFF and event.sender in self._undiscovered
        if kind == S_UNDISCOVERED:
            self._undiscovered.add(event.sender)
        elif kind in S_STATE_EVENTS or kind == S_USABLE:
            self._undiscovered.discard(event.sender)

        if kind == ACSTM_LEFT:
            self.algorithm = None
        elif kind == ACSTM_ENTERED:
            entity = self._entity
            mode = entity.stm.mode
            if entity.entry.is_bi(mode):
                self.algorithm = BiSource(entity)
            else:
                self.algorithm = MonoSource(entity, mode)
            self.algorithm.start(bool(event.value))
        elif self.algorithm is not None:
            self.algorithm.handle(event)

    def outside_changed(self) -> None:
        """The outside temperature or the outside control changed: a check (ENT-MONO-1, ENT-PHASE-2)."""
        if self.algorithm is not None:
            self.algorithm.check()

    # --- Reading ---------------------------------------------------------------------

    def resting(self) -> bool:
        """The active source rests (ENT-MONO-2, ENT-PHASE-8)."""
        return self.algorithm is not None and self.algorithm.resting()

    def waiting_phase(self) -> bool:
        """In WAITING_PHASE(p) (ENT-PHASE-5)."""
        return isinstance(self.algorithm, BiSource) and self.algorithm.waiting()

    # --- Shared by the algorithms ------------------------------------------------------

    @staticmethod
    def requested_mode(event: Event) -> str | None:
        """The mode a user request asks for; None for turn_on and for none (ENT-STATE-8)."""
        if event.kind == U_SET_MODE:
            return event.value
        if event.kind == U_SET_SETTINGS:
            return event.value.get("hvac_mode")
        return None

    def run(self, fresh: bool = False) -> None:
        """AC.run: the active source in its source mode, with the settings of that mode (ENT-TYPE-6).

        A source already expected in its source mode keeps its expected settings:
        ACsem keeps them up to date, or adopts them on a takeover (ENT-SEND-2).
        `fresh`: computed again all the same (entry of a bi-source phase).
        """
        entity = self._entity
        context = entity.context()
        if context is None:
            # Safety net (not reached): an algorithm runs in ON(m), with an active source
            return
        source_id, source_mode, label, phase = context
        if not fresh and entity.sending.expected[source_id].state == source_mode:
            return
        settings = entity.sem.settings_for(source_id, source_mode, label, phase)
        entity.sending.expect(source_id, source_mode, settings)

    def rest(self) -> None:
        """AC.rest: the active source expected off; its settings wait for the next AC.run."""
        entity = self._entity
        source_id = entity.active_source()
        if source_id is None:
            # Safety net (not reached): an algorithm runs in ON(m), with an active source
            return
        entity.sending.expect(source_id, OFF, {})
