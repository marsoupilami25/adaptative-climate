"""Temperature, outside temperature, humidity and external sensor ports (ARCHITECTURE §6)."""

import logging
import math
from typing import TYPE_CHECKING, Any

from homeassistant.components.weather import (
    ATTR_FORECAST_TEMP,
    ATTR_FORECAST_TIME,
    ATTR_WEATHER_TEMPERATURE,
    ATTR_WEATHER_TEMPERATURE_UNIT,
    DOMAIN as WEATHER,
    SERVICE_GET_FORECASTS,
)
from homeassistant.const import (
    ATTR_ENTITY_ID,
    ATTR_UNIT_OF_MEASUREMENT,
    PERCENTAGE,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant, State
from homeassistant.util.unit_conversion import TemperatureConverter

from ...core.model.events import O_FORECAST, XS_CALL_FAILED, Event
from ...core.model.ports import ExternalSensorAttributes
from ...core.model.values import as_number

if TYPE_CHECKING:
    from ..entry.host import EntryHost

_LOGGER = logging.getLogger(__package__)

TEMPERATURE_UNITS = (
    UnitOfTemperature.CELSIUS,
    UnitOfTemperature.FAHRENHEIT,
    UnitOfTemperature.KELVIN,
)


def usable(state: State | None) -> bool:
    """Exists, and is not unavailable / unknown."""
    return state is not None and state.state not in (STATE_UNAVAILABLE, STATE_UNKNOWN)


def read_temperature(hass: HomeAssistant, state: State | None) -> float | None:
    """temperature@T: converted to the unit of Home Assistant, None when not valid (CFG-SENS-6)."""
    if not usable(state):
        return None
    try:
        value = float(state.state)
    except TypeError, ValueError:
        return None
    if not math.isfinite(value):
        return None
    unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
    target = hass.config.units.temperature_unit
    if unit is None:
        return value  # a sensor without unit is read in the unit of Home Assistant
    if unit not in TEMPERATURE_UNITS:
        return None
    return round(TemperatureConverter.convert(value, unit, target), 2)


class TemperatureSensorAdapter:
    """The temperature sensor."""

    def __init__(self, hass: HomeAssistant, entity_id: str) -> None:
        """Initialize the adapter of the temperature sensor `entity_id`."""
        self._hass = hass
        self.entity_id = entity_id

    def temperature(self) -> float | None:
        """temperature@T."""
        return read_temperature(self._hass, self._hass.states.get(self.entity_id))


def _convert(hass: HomeAssistant, value: Any, unit: Any) -> float | None:
    """A temperature in `unit` (the unit of Home Assistant when None), converted to it."""
    number = as_number(value)
    if number is None or not math.isfinite(number):
        return None
    target = hass.config.units.temperature_unit
    if unit is None:
        return number
    if unit not in TEMPERATURE_UNITS:
        return None
    return round(TemperatureConverter.convert(number, unit, target), 2)


def read_outside(hass: HomeAssistant, state: State | None) -> float | None:
    """temperature@O: as temperature@T, or the `temperature` of a weather entity (§1.1.2)."""
    if state is None or state.domain != WEATHER:
        return read_temperature(hass, state)
    if not usable(state):
        return None
    return _convert(
        hass,
        state.attributes.get(ATTR_WEATHER_TEMPERATURE),
        state.attributes.get(ATTR_WEATHER_TEMPERATURE_UNIT),
    )


class OutsideSensorAdapter:
    """The outside temperature sensor: a sensor or a weather entity."""

    def __init__(self, host: EntryHost, entity_id: str) -> None:
        """Initialize the adapter of the outside temperature sensor `entity_id`."""
        self._host = host
        self.entity_id = entity_id

    def temperature(self) -> float | None:
        """temperature@O."""
        return read_outside(self._host.hass, self._host.hass.states.get(self.entity_id))

    def get_forecast(self) -> None:
        """AC=>O_get_forecast: launched after the stimulus; the answer is O=>AC_forecast."""
        self._host.launch(self._get_forecast())

    async def _get_forecast(self) -> None:
        hass = self._host.hass
        points: list[tuple[str, float]] = []
        try:
            response = await hass.services.async_call(
                WEATHER,
                SERVICE_GET_FORECASTS,
                {ATTR_ENTITY_ID: self.entity_id, "type": "hourly"},
                blocking=True,
                return_response=True,
            )
            state = hass.states.get(self.entity_id)
            unit = (
                state.attributes.get(ATTR_WEATHER_TEMPERATURE_UNIT) if state else None
            )
            for item in response[self.entity_id]["forecast"]:
                value = _convert(hass, item.get(ATTR_FORECAST_TEMP), unit)
                if value is not None:
                    points.append((str(item.get(ATTR_FORECAST_TIME)), value))
        except Exception as err:  # noqa: BLE001 - any error gives an empty forecast
            _LOGGER.debug("%s get_forecasts failed: %s", self.entity_id, err)
            points = []
        self._host.submit("AC", Event(O_FORECAST, "O", points))


def read_humidity(state: State | None) -> float | None:
    """humidity@H: in %, None when not valid (CFG-HUM-1)."""
    if not usable(state):
        return None
    try:
        value = float(state.state)
    except TypeError, ValueError:
        return None
    if not math.isfinite(value):
        return None
    unit = state.attributes.get(ATTR_UNIT_OF_MEASUREMENT)
    if unit is not None and unit != PERCENTAGE:
        return None
    return value


class HumiditySensorAdapter:
    """The humidity sensor."""

    def __init__(self, hass: HomeAssistant, entity_id: str) -> None:
        """Initialize the adapter of the humidity sensor `entity_id`."""
        self._hass = hass
        self.entity_id = entity_id

    def humidity(self) -> float | None:
        """humidity@H."""
        return read_humidity(self._hass.states.get(self.entity_id))


class ExternalSensorAdapter:
    """An external sensor entity (number / input_number)."""

    def __init__(self, host: EntryHost, entity_id: str) -> None:
        """Initialize the adapter of the external sensor `entity_id`."""
        self._host = host
        self.entity_id = entity_id

    def attributes(self) -> ExternalSensorAttributes | None:
        """attributes@XS; None when not usable."""
        state = self._host.hass.states.get(self.entity_id)
        if not usable(state):
            return None
        attributes = state.attributes
        return ExternalSensorAttributes(
            unit=attributes.get(ATTR_UNIT_OF_MEASUREMENT),
            step=as_number(attributes.get("step")),
            minimum=as_number(attributes.get("min")),
            maximum=as_number(attributes.get("max")),
        )

    def set_value(self, value: float) -> None:
        """AC=>XS_set_value(v): launched after the stimulus, not awaited."""
        self._host.launch(self._set(value))

    async def _set(self, value: float) -> None:
        domain = self.entity_id.split(".", 1)[0]
        try:
            await self._host.hass.services.async_call(
                domain,
                "set_value",
                {ATTR_ENTITY_ID: self.entity_id, "value": value},
                blocking=True,
            )
        except Exception as err:  # noqa: BLE001 - any error comes back as an event
            _LOGGER.debug("%s set_value(%s) failed: %s", self.entity_id, value, err)
            self._host.submit("AC", Event(XS_CALL_FAILED, self.entity_id))
