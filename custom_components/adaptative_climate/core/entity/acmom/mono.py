"""Mono-source algorithm: RUN, REST, FORCED (ENT-MONO-1 to ENT-MONO-4).

The active source runs, and rests in `heat` and `cool` when the outside
temperature and the room temperature are both in their zone (ENT-MONO-1).
"""

from typing import TYPE_CHECKING

from ...model.events import ACSEM_TARGETS_CHANGED, S_TEMPERATURE, T_TEMPERATURE, Event
from ...model.values import COOL, HEAT, HIGH, LOW, SINGLE, TEMPERATURE

if TYPE_CHECKING:
    from ..entity import ACEntity

RUN = "RUN"
REST = "REST"
FORCED = "FORCED"

EPSILON = 1e-6


class MonoSource:
    """The sub-machine of ON(m) for a mono-source mode (ENT-TYPE-7)."""

    def __init__(self, entity: ACEntity, mode: str) -> None:
        """Initialize the algorithm of the mono-source mode `mode`."""
        self._entity = entity
        self._mode = mode
        self.state = RUN

    # --- Interface of the algorithms (ARCH-17) ------------------------------------------

    def start(self, takeover: bool) -> None:
        """Choice `entering`: FORCED, REST or RUN."""
        forced = self._entity.stored.forced
        rest = self._rest()
        if (forced and not self._return()) or (takeover and rest):
            self._to(FORCED, forced=True)  # ENT-MONO-3, ENT-MONO-4
        elif rest:
            self._to(REST)  # `forced` is already false
        else:
            self._to(RUN, forced=False)

    def handle(self, event: Event) -> None:
        """The events **check** and **force** of the diagram."""
        kind = event.kind
        if kind in (T_TEMPERATURE, S_TEMPERATURE, ACSEM_TARGETS_CHANGED):
            self.check()  # the reference temperature or the target changed (ENT-REF-7)
        elif (
            self._entity.mom.requested_mode(event) == self._mode and self.state == REST
        ):
            self._to(FORCED, forced=True)  # force (ENT-MONO-3)

    def check(self) -> None:
        """**check**: rest, or run again."""
        if self.state == RUN and self._rest():
            self._to(REST)
        elif self.state == REST and self._return():
            self._to(RUN)
        elif self.state == FORCED and self._return():
            self.state = RUN
            self._set_forced(False)

    def resting(self) -> bool:
        """In REST (ENT-MONO-2)."""
        return self.state == REST

    # --- Transitions ------------------------------------------------------------------

    def _to(self, state: str, forced: bool | None = None) -> None:
        self.state = state
        if state == REST:
            self._entity.mom.rest()
        else:
            self._entity.mom.run()
        if forced is not None:
            self._set_forced(forced)

    def _set_forced(self, forced: bool) -> None:
        stored = self._entity.stored
        if stored.forced != forced:
            stored.forced = forced
            self._entity.save()

    # --- Zones (ENT-MONO-1) -------------------------------------------------------------

    def _zones(self) -> tuple[int, float, float] | None:
        """(direction, rest zone bound, room zone bound); None without zones.

        Direction 1 in `heat` (zones above the target), -1 in `cool` (below).
        """
        if self._mode not in (HEAT, COOL):
            return None
        target = self._target()
        if target is None:
            return None
        entry = self._entity.entry
        direction = 1 if self._mode == HEAT else -1
        return (
            direction,
            target + direction * entry.outside_gap,
            target + direction * entry.room_gap,
        )

    def _target(self) -> float | None:
        """The target of the mode: T, or low in `heat` and high in `cool` (ENT-MONO-1)."""
        entity = self._entity
        shown = entity.cam.mode_targets(self._mode)
        if TEMPERATURE in shown:
            return entity.stored.targets[SINGLE]
        if shown:
            return entity.stored.targets[LOW if self._mode == HEAT else HIGH]
        return None

    def _temperatures(self) -> tuple[float, float] | None:
        """(outside, reference) when the outside temperature is usable (ENT-OUT-4)."""
        return self._entity.sem.outside.values()

    def _rest(self) -> bool:
        """**rest**: the outside in the rest zone, and the reference in the room zone."""
        zones = self._zones()
        temperatures = self._temperatures()
        if zones is None or temperatures is None:
            return False
        direction, rest_bound, room_bound = zones
        return all(
            direction * (value - bound) >= -EPSILON
            for value, bound in zip(temperatures, (rest_bound, room_bound), strict=True)
        )

    def _return(self) -> bool:
        """**return**: not usable, or one of the two out of its zone by rest_hysteresis."""
        zones = self._zones()
        temperatures = self._temperatures()
        if zones is None or temperatures is None:
            return True
        direction, rest_bound, room_bound = zones
        hysteresis = self._entity.entry.rest_hysteresis
        return any(
            direction * (bound - value) >= hysteresis - EPSILON
            for value, bound in zip(temperatures, (rest_bound, room_bound), strict=True)
        )
