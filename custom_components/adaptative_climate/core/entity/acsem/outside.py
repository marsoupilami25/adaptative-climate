"""Outside temperature (ENT-OUT-1 to ENT-OUT-4, ARCHITECTURE ARCH-19).

The outside temperature: the value of a sensor, or the forecast of a weather
entity, interpolated in the last forecast received. Whether it is usable.
The forecast requests, the forecast timer, and the outside control.
"""

from datetime import UTC, datetime, timedelta
from itertools import pairwise
from typing import TYPE_CHECKING, Any

from ...model.events import (
    HA_START,
    O_FORECAST,
    O_TEMPERATURE,
    U_SET_OUTSIDE_CONTROL,
    Event,
)
from ...model.values import as_number
from . import reference

if TYPE_CHECKING:
    from ..entity import ACEntity

FORECAST_TIMER = "forecast"  # ACsem_forecast_timeout
FORECAST_PERIOD = 1800  # every 30 min (ENT-OUT-2)


class Outside:
    """The outside temperature of the entity (ENT-OUT-1 to ENT-OUT-4)."""

    def __init__(self, entity: ACEntity) -> None:
        """Initialize the outside temperature, without value."""
        self._entity = entity
        #: The last forecast received: (time, temperature), sorted by time.
        self._forecast: list[tuple[datetime, float]] = []
        #: The outside temperature (ENT-OUT-1), shown in `outside_temperature`.
        self.temperature: float | None = None

    def handle(self, event: Event) -> None:
        """Events of the outside temperature."""
        entity = self._entity
        if entity.entry.outside_temperature_sensor is None:
            return
        kind = event.kind
        if kind == HA_START:
            if self._uses_forecast():
                self._ask()
                entity.timers.start(FORECAST_TIMER, FORECAST_PERIOD)
            self._compute()
        elif kind == O_TEMPERATURE:
            if self._uses_forecast():
                self._ask()
            self._compute()
        elif kind == O_FORECAST:
            self._forecast = _parse(event.value)
            self._compute()
        elif event.is_timeout(FORECAST_TIMER):
            self._ask()
            entity.timers.start(FORECAST_TIMER, FORECAST_PERIOD)
        elif kind == U_SET_OUTSIDE_CONTROL:
            self._set_control(bool(event.value))

    # --- Reading ----------------------------------------------------------------------

    def values(self) -> tuple[float, float] | None:
        """(outside, reference temperatures) when the outside temperature is usable (ENT-OUT-4)."""
        entity = self._entity
        if not entity.entry.rest_enabled or not entity.stored.outside_control:
            return None
        ref = reference.reference(entity)
        if self.temperature is None or ref is None:
            return None
        return self.temperature, ref

    def usable(self) -> bool:
        """ENT-OUT-4."""
        return self.values() is not None

    # --- Computing (ENT-OUT-1, ENT-OUT-2) --------------------------------------------------

    def _uses_forecast(self) -> bool:
        entry = self._entity.entry
        return entry.outside_is_weather and entry.outside_forecast > 0

    def _ask(self) -> None:
        """AC=>O_get_forecast, sent at once (ARCHITECTURE ARCH-4, ARCH-19)."""
        port = self._entity.outside_port
        if port is not None:
            port.get_forecast()

    def _compute(self) -> None:
        """The outside temperature now; a change is a check of the mode algorithm."""
        entity = self._entity
        port = entity.outside_port
        value = port.temperature() if port is not None else None
        if self._uses_forecast() and entity.clock is not None:
            at = datetime.fromisoformat(entity.clock.now()) + timedelta(
                hours=entity.entry.outside_forecast
            )
            forecast = _interpolate(self._forecast, at)
            if forecast is not None:
                value = forecast
        if value != self.temperature:
            self.temperature = value
            entity.mom.outside_changed()

    # --- Outside control (ENT-OUT-3) -----------------------------------------------------

    def _set_control(self, on: bool) -> None:
        entity = self._entity
        if entity.stored.outside_control == on:
            return
        entity.stored.outside_control = on
        entity.save()
        entity.mom.outside_changed()


def _parse(forecast: Any) -> list[tuple[datetime, float]]:
    """The points of a forecast with a time and a temperature, sorted by time."""
    points = []
    for time, temperature in forecast or ():
        value = as_number(temperature)
        if value is None:
            continue
        try:
            moment = datetime.fromisoformat(time)
        except TypeError, ValueError:
            continue
        if moment.tzinfo is None:
            moment = moment.replace(tzinfo=UTC)
        points.append((moment, value))
    return sorted(points)


def _interpolate(points: list[tuple[datetime, float]], at: datetime) -> float | None:
    """The temperature at `at`, between the two points around it; None without them."""
    for (before, low), (after, high) in pairwise(points):
        if before <= at <= after:
            if after == before:
                return low
            return round(low + (high - low) * ((at - before) / (after - before)), 2)
    return None
