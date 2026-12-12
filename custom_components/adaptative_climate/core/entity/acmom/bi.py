"""Bi-source algorithm: the phase, AC.wanted, the rest of both sources.

ENT-PHASE-1 to ENT-PHASE-9, ENT-WANT-1 to ENT-WANT-7.
"""

from typing import TYPE_CHECKING

from ...model.events import (
    ACSEM_TARGETS_CHANGED,
    S_TEMPERATURE,
    S_UNUSABLE,
    S_USABLE,
    T_TEMPERATURE,
    Event,
)
from ...model.values import COOL, HEAT, HEAT_COOL, HIGH, LOW, PHASES, other_phase
from ..acsem import reference

if TYPE_CHECKING:
    from ..entity import ACEntity

PHASE = "PHASE"
WAITING_PHASE = "WAITING_PHASE"
REST = "REST"

#: The answer `rest` of AC.wanted: not a phase (ENT-PHASE-8).
WANT_REST = "rest"

EPSILON = 1e-6


class BiSource:
    """The sub-machine of ON(heat_cool) for the bi-source mode (ENT-TYPE-7)."""

    def __init__(self, entity: ACEntity) -> None:
        """Initialize the algorithm of the bi-source heat_cool."""
        self._entity = entity
        self.state = PHASE

    # --- Interface of the algorithms (ARCH-17) ------------------------------------------

    def start(self, takeover: bool) -> None:
        """`[*] --> apply`: w ← AC.wanted(entering) (ENT-PHASE-1).

        A takeover never enters the bi-source mode (ENT-TYPE-5): `takeover` is not used.
        """
        fallback = self._fallback()
        wanted = self._wanted(fallback)
        if wanted == WANT_REST:
            self._apply(fallback, resting=True, entering=True)
        else:
            self._apply(wanted, resting=False, entering=True)

    def handle(self, event: Event) -> None:
        """The events **check** (ENT-PHASE-2) and **force** (ENT-PHASE-9), and the phase source."""
        entity = self._entity
        kind = event.kind
        sender = event.sender
        source = self._source(self.phase)
        if kind == T_TEMPERATURE or (
            kind == S_TEMPERATURE and sender in self._phase_sources()
        ):
            self.check()
        elif entity.mom.discovery and sender in self._phase_sources():
            self.check()  # the switch it blocked can happen (ENT-WANT-7)
        elif kind == ACSEM_TARGETS_CHANGED:
            self.check()
        elif entity.mom.requested_mode(event) == HEAT_COOL and self.state == REST:
            self._set_forced(True)
            self.check()
        elif kind == S_UNUSABLE and sender == source and self.state == PHASE:
            self.state = WAITING_PHASE
        elif kind == S_USABLE and sender == source and self.state == WAITING_PHASE:
            self.state = PHASE

    def check(self) -> None:
        """**check**: `[w ≠ p]` from PHASE and WAITING_PHASE, `[w ≠ rest]` from REST."""
        wanted = self._wanted(None)
        if wanted == WANT_REST:
            if self.state != REST:
                self._apply(self.phase, resting=True)
        elif self.state == REST or wanted != self.phase:
            self._apply(wanted, resting=False)

    def resting(self) -> bool:
        """In REST(p) (ENT-PHASE-8)."""
        return self.state == REST

    def waiting(self) -> bool:
        """In WAITING_PHASE(p) (ENT-PHASE-5)."""
        return self.state == WAITING_PHASE

    # --- Helpers --------------------------------------------------------------------

    @property
    def phase(self) -> str:
        """The current phase p (ENT-PHASE-1)."""
        return self._entity.mom.phase or HEAT

    def _source(self, phase: str) -> str:
        return self._entity.entry.phase_source(phase)

    def _phase_sources(self) -> set[str]:
        return {self._source(p) for p in PHASES}

    def _undiscovered(self, phase: str) -> bool:
        return self._entity.source_state(self._source(phase)).undiscovered

    def _set_forced(self, forced: bool) -> None:
        stored = self._entity.stored
        if stored.forced != forced:
            stored.forced = forced
            self._entity.save()

    # --- AC.apply(p) (ENT-PHASE-3) ---------------------------------------------------------

    def _apply(self, phase: str, resting: bool, entering: bool = False) -> None:
        """The source of p runs, or rests in REST(p); every other source off."""
        entity = self._entity
        stored = entity.stored
        if entering or entity.mom.phase != phase:
            entity.sem.fan.not_shared.clear()
        entity.mom.phase = phase
        if stored.phase != phase:
            stored.phase = phase
            entity.save()
        source_id = self._source(phase)
        if resting:
            self.state = REST
        elif entity.source_state(source_id).available:
            self.state = PHASE
        else:
            self.state = WAITING_PHASE  # UNUSABLE (ENT-PHASE-7)
        entity.sending.expect_others_off([source_id])
        if resting:
            entity.mom.rest()
        else:
            entity.mom.run(fresh=entering)

    # --- AC.wanted (ENT-WANT-1 to ENT-WANT-7) ----------------------------------------------

    def _wanted(self, fallback: str | None) -> str:
        """`heat`, `cool` or `rest` (ENT-WANT-3 to ENT-WANT-6); `fallback` is given at the entry only."""
        entity = self._entity
        entering = fallback is not None
        if entering:
            # ENT-WANT-1: at the entry, the reference temperature takes the place of both
            local_low = local_high = reference.reference(entity)
        else:
            local_low, local_high = reference.local_temperatures(entity)
        thresholds = self._thresholds()
        room = self._room(thresholds, local_low, local_high)
        outside = None if room else self._outside(thresholds, local_low, local_high)
        usable = entity.sem.outside.usable()
        if room or outside in PHASES or not usable:
            self._set_forced(False)  # the forcing ends (ENT-PHASE-9)
        answer = room or outside
        if answer is None:
            # ENT-WANT-6: kept; rest only while the outside is usable
            if entering:
                answer = fallback
            elif self.state == REST and usable:
                answer = WANT_REST
            else:
                answer = self.phase
        if answer in PHASES and self._undiscovered(answer):
            # ENT-WANT-7: never the answer
            answer = other_phase(answer) if entering else self._kept()
        if answer == WANT_REST and entity.stored.forced:
            answer = fallback or self.phase  # ENT-PHASE-9
        return answer

    def _kept(self) -> str:
        """The answer kept (ENT-WANT-6, ENT-WANT-7)."""
        return WANT_REST if self.state == REST else self.phase

    def _thresholds(self) -> tuple[float, float] | None:
        """ENT-WANT-2: (heat threshold, cool threshold); None without targets, or low above high."""
        entry = self._entity.entry
        targets = self._entity.stored.targets
        low, high = targets[LOW], targets[HIGH]
        if low is None or high is None or low > high:
            return None
        anticipation = max(
            0.0, min(entry.phase_anticipation, (high - low - entry.min_gap) / 2)
        )
        return low + anticipation, high - anticipation

    @staticmethod
    def _room(
        thresholds: tuple[float, float] | None,
        local_low: float | None,
        local_high: float | None,
    ) -> str | None:
        """ENT-WANT-4: the room past a threshold."""
        if thresholds is None:
            return None
        heat_threshold, cool_threshold = thresholds
        if local_high is not None and local_high > cool_threshold:
            return COOL
        if local_low is not None and local_low < heat_threshold:
            return HEAT
        return None

    def _outside(
        self,
        thresholds: tuple[float, float] | None,
        local_low: float | None,
        local_high: float | None,
    ) -> str | None:
        """ENT-WANT-5: the outside, while the room is inside the room zone by rest_hysteresis."""
        values = self._entity.sem.outside.values()
        zone = self._rest_zone()
        if (
            thresholds is None
            or zone is None
            or local_low is None
            or local_high is None
            or values is None
        ):
            return None
        hysteresis = self._entity.entry.rest_hysteresis
        heat_threshold, cool_threshold = thresholds
        if (
            local_low < heat_threshold + hysteresis - EPSILON
            or local_high > cool_threshold - hysteresis + EPSILON
        ):
            return None
        temperature = values[0]
        zone_low, zone_high = zone
        if zone_low - EPSILON <= temperature <= zone_high + EPSILON:
            return WANT_REST
        if temperature <= zone_low - hysteresis + EPSILON:
            return HEAT
        if temperature >= zone_high + hysteresis - EPSILON:
            return COOL
        return None

    def _rest_zone(self) -> tuple[float, float] | None:
        """ENT-WANT-3: from low + outside_gap to high - outside_gap; none when too close."""
        entity = self._entity
        targets = entity.stored.targets
        low, high = targets[LOW], targets[HIGH]
        gap = entity.entry.outside_gap
        if low is None or high is None or high - low < 2 * gap - EPSILON:
            return None
        return low + gap, high - gap

    def _fallback(self) -> str:
        """ENT-WANT-6 at the entry, then ENT-WANT-7: the phase when nothing decides."""
        entity = self._entity
        phase = None
        for each in PHASES:
            if entity.source_state(self._source(each)).runs(each):
                phase = each
                break
        if phase is None:
            phase = entity.stored.phase
        if phase is None:
            phase = HEAT
            ref = reference.reference(entity)
            low, high = entity.stored.targets[LOW], entity.stored.targets[HIGH]
            if ref is not None and low is not None and high is not None:
                phase = HEAT if abs(ref - low) <= abs(ref - high) else COOL
        if self._undiscovered(phase):
            phase = other_phase(phase)
        return phase
