"""Fake sensors, played by the test.

- `RoomSensor`: a `sensor` entity (the temperature sensor, `temperature_sensor`,
  or the outside temperature sensor, `outside_temperature_sensor`).
- `ExternalSensor`: a `number` / `input_number` entity of a device (the
  external sensor entities), whose `set_value` calls are recorded.
- `Weather`: a `weather` entity (`outside_temperature_sensor`), its
  temperature and its hourly forecast (`weather.get_forecasts`).

Like the devices, they outlive the Home Assistant instances: each instance
shows them again at its start.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING, Any

from homeassistant.components.weather import WeatherEntityFeature
from homeassistant.const import STATE_UNAVAILABLE, UnitOfTemperature
from homeassistant.exceptions import HomeAssistantError

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant, ServiceCall, ServiceResponse


@dataclass
class RoomSensor:
    """A sensor entity: its state is a value, `unavailable`, `unknown` or any text."""

    entity_id: str
    value: float | str | None = 20.0
    unit: str | None = UnitOfTemperature.CELSIUS
    device_class: str | None = "temperature"
    present: bool = True
    hass: HomeAssistant | None = field(default=None, repr=False)

    def write(self) -> None:
        """Show the sensor as it is now."""
        if self.hass is None:
            return
        if not self.present:
            self.hass.states.async_remove(self.entity_id)
            return
        attributes: dict[str, Any] = {}
        if self.unit is not None:
            attributes["unit_of_measurement"] = self.unit
        if self.device_class is not None:
            attributes["device_class"] = self.device_class
        state = "unknown" if self.value is None else str(self.value)
        self.hass.states.async_set(self.entity_id, state, attributes)

    async def set(self, *value: float | str | None, **changes: Any) -> None:
        """Change the value, or `unit`, `present`..., then let Home Assistant settle.

        The value: `set(21.5)`, `set(None)` for unknown, `set("unavailable")`.
        """
        if value:
            (self.value,) = value
        for key, item in changes.items():
            setattr(self, key, item)
        self.write()
        if self.hass is not None:
            await self.hass.async_block_till_done()


@dataclass
class ExternalSensor:
    """A `number` / `input_number` entity of a device, written by Home Assistant."""

    entity_id: str
    value: float = 20.0
    minimum: float = 0.0
    maximum: float = 40.0
    step: float = 0.5
    unit: str | None = UnitOfTemperature.CELSIUS
    available: bool = True
    present: bool = True
    fail: bool = False
    values_written: list[float] = field(default_factory=list)
    hass: HomeAssistant | None = field(default=None, repr=False)

    @property
    def domain(self) -> str:
        return self.entity_id.split(".", 1)[0]

    def write(self) -> None:
        """Show the entity as it is now."""
        if self.hass is None:
            return
        if not self.present:
            self.hass.states.async_remove(self.entity_id)
            return
        if not self.available:
            self.hass.states.async_set(self.entity_id, STATE_UNAVAILABLE, {})
            return
        attributes: dict[str, Any] = {
            "min": self.minimum,
            "max": self.maximum,
            "step": self.step,
        }
        if self.unit is not None:
            attributes["unit_of_measurement"] = self.unit
        self.hass.states.async_set(self.entity_id, str(self.value), attributes)

    def receive(self, call: ServiceCall) -> None:
        """A `set_value` call reaches the entity."""
        value = float(call.data["value"])
        self.values_written.append(value)
        if self.fail:
            raise HomeAssistantError(f"{self.entity_id}: set_value failed (test)")
        self.value = value
        self.write()

    async def set(self, **changes: Any) -> None:
        """Change the entity (`available`, `present`, `minimum`...), then let Home Assistant settle."""
        for key, item in changes.items():
            setattr(self, key, item)
        self.write()
        if self.hass is not None:
            await self.hass.async_block_till_done()


@dataclass
class Weather:
    """A `weather` entity: its temperature, and its forecast.

    `forecast`: the points `weather.get_forecasts` answers, (time, temperature).
    `hourly`: the entity shows an hourly forecast (`supported_features`).
    `fail`: `get_forecasts` fails. `asked`: the `get_forecasts` calls.
    """

    entity_id: str
    temperature: float | None = 20.0
    unit: str = UnitOfTemperature.CELSIUS
    forecast: list[tuple[datetime, float | None]] = field(default_factory=list)
    hourly: bool = True
    available: bool = True
    fail: bool = False
    asked: int = 0
    hass: HomeAssistant | None = field(default=None, repr=False)

    def write(self) -> None:
        """Show the entity as it is now."""
        if self.hass is None:
            return
        if not self.available:
            self.hass.states.async_set(self.entity_id, STATE_UNAVAILABLE, {})
            return
        features = (
            WeatherEntityFeature.FORECAST_HOURLY
            if self.hourly
            else WeatherEntityFeature.FORECAST_DAILY
        )
        attributes: dict[str, Any] = {
            "temperature_unit": self.unit,
            "supported_features": int(features),
        }
        if self.temperature is not None:
            attributes["temperature"] = self.temperature
        self.hass.states.async_set(self.entity_id, "sunny", attributes)

    def answer(self, call: ServiceCall) -> ServiceResponse:
        """A `get_forecasts` call reaches the entity."""
        self.asked += 1
        if self.fail:
            raise HomeAssistantError(f"{self.entity_id}: get_forecasts failed (test)")
        points = [
            {"datetime": time.isoformat(), "temperature": value}
            for time, value in self.forecast
        ]
        return {self.entity_id: {"forecast": points}}

    async def set(self, *value: float | None, **changes: Any) -> None:
        """Change the temperature, or `forecast`, `available`..., then let Home Assistant settle."""
        if value:
            (self.temperature,) = value
        for key, item in changes.items():
            setattr(self, key, item)
        self.write()
        if self.hass is not None:
            await self.hass.async_block_till_done()
