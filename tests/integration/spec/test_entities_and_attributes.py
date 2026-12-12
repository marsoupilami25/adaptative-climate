"""Entities and attributes, their language (ENT-LANG), and the Home Assistant versions (ENT-HA)."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

from homeassistant.components.climate import ClimateEntityFeature
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.translation import async_get_translations
import pytest

from tests.integration.spec.harness import Bench, yaml_entry

spec = pytest.mark.spec

HEATER = "climate.heater"
PUMP = "climate.heat_pump"
ROOM = "sensor.room"
OUTSIDE = "sensor.outside"


def heater(bench: Bench, **values: object) -> None:
    bench.device(HEATER, ["heat"], **values)


def range_pump(bench: Bench) -> None:
    """A heat pump that shows low/high in heat_cool."""
    bench.device(
        PUMP,
        ["heat", "cool", "heat_cool"],
        target_temp_low=19.0,
        target_temp_high=25.0,
        profiles={
            "heat_cool": {"single_target": False, "range_target": True},
            "heat": {"single_target": True, "range_target": False},
            "cool": {"single_target": True, "range_target": False},
        },
    )


# --- Entities created -----------------------------------------------------------------------------


async def test_entities_of_an_entry_are_named_after_it(bench: Bench) -> None:
    """One AC entity and two monitoring binary sensors per entry."""
    heater(bench)
    await bench.start([yaml_entry("Living room", heat_entity=HEATER)])
    ac = bench.ac("Living room")
    assert ac.entity_id == "climate.living_room"
    assert ac.exists
    for sensor in (ac.monitoring_sources, ac.monitoring_temperatures):
        assert sensor.exists
        assert sensor.attr("device_class") == "problem"


@spec("ENT-LANG-1")
async def test_entity_ids_do_not_follow_the_language(bench: Bench) -> None:
    """Home Assistant in French: the names shown are translated, not the entity ids."""
    heater(bench)
    bench.sensor(OUTSIDE, 10.0)
    await bench.start()
    bench.hass.config.language = "fr"
    result = await bench.create_entry(
        name="Living room", heat_entity=HEATER, outside_temperature_sensor=OUTSIDE
    )
    assert result["type"] == "create_entry"
    ac = bench.ac("Living room")
    assert ac.exists
    for entity in (
        ac.monitoring_sources,
        ac.monitoring_temperatures,
        ac.outside_control,
    ):
        assert entity.exists, entity.entity_id


async def test_each_entry_has_its_own_entities(bench: Bench) -> None:
    heater(bench)
    bench.device("climate.aircon", ["cool"])
    await bench.start(
        [
            yaml_entry("Living room", heat_entity=HEATER),
            yaml_entry("Office", cool_entity="climate.aircon"),
        ]
    )
    for name in ("Living room", "Office"):
        ac = bench.ac(name)
        assert ac.exists
        assert ac.monitoring_sources.exists
        assert ac.monitoring_temperatures.exists


@spec("MON-SENS-4", "ENT-NOSRC-2")
async def test_monitoring_sensors_available_while_the_ac_entity_is_not(
    bench: Bench,
) -> None:
    """No source ever seen: the AC entity is unavailable, its monitoring sensors are not."""
    await bench.start([yaml_entry("Living room", heat_entity="climate.not_loaded")])
    ac = bench.ac("Living room")
    assert ac.state == "unavailable"
    assert ac.monitoring_sources.available
    assert ac.monitoring_temperatures.available


# --- Attributes of the AC entity ------------------------------------------------------------------


@spec("ENT-OFF-1", "ENT-HVAC-1")
async def test_attributes_shown_in_off(bench: Bench) -> None:
    heater(bench)
    await bench.start([yaml_entry("Living room", heat_entity=HEATER)])
    ac = bench.ac("Living room")
    assert ac.state == "off"
    assert ac.attr("hvac_modes") == ["off", "heat"]
    assert ac.attr("hvac_action") == "off"
    assert ac.attr("active_entity_id") is None
    assert ac.attr("phase") is None
    assert ac.attr("mode_entity_ids") == {"heat": HEATER}
    assert ac.attr("unavailable_modes") == []
    assert ac.attr("foreign_modes") == {}
    for extra in ("saved_targets", "saved_settings", "target_gaps", "min_gap"):
        assert extra in ac.attributes, extra
    assert ac.attr("min_gap") == 1.0  # the default of the option


EXTRA_ATTRIBUTES = (
    "active_entity_id",
    "phase",
    "mode_entity_ids",
    "unavailable_modes",
    "foreign_modes",
    "saved_targets",
    "saved_settings",
    "target_gaps",
    "min_gap",
    "outside_temperature",
    "outside_rest",
)


@spec("ENT-LANG-2")
@pytest.mark.parametrize("language", ["en", "fr"])
async def test_extra_attributes_are_translated(bench: Bench, language: str) -> None:
    """The names of the extra attributes, and the values of phase and unavailable_modes."""
    heater(bench)
    bench.sensor(OUTSIDE, 10.0)
    await bench.start(
        [
            yaml_entry(
                "Living room", heat_entity=HEATER, outside_temperature_sensor=OUTSIDE
            )
        ]
    )
    ac = bench.ac("Living room")
    assert (
        ac.attr("friendly_name") == "Living room"
    )  # the translation key does not name it
    entry = er.async_get(bench.hass).async_get(ac.entity_id)
    assert entry is not None and entry.platform == "adaptative_climate"
    texts = await async_get_translations(
        bench.hass, language, "entity", ["adaptative_climate"]
    )
    prefix = f"component.adaptative_climate.entity.climate.{entry.translation_key}.state_attributes"
    for name in EXTRA_ATTRIBUTES:
        assert name in ac.attributes, name
        assert texts.get(f"{prefix}.{name}.name"), name
    for phase in ("heat", "cool"):
        assert texts.get(f"{prefix}.phase.state.{phase}"), phase
    for mode in ("heat", "cool", "heat_cool", "auto", "dry", "fan_only"):
        assert texts.get(f"{prefix}.unavailable_modes.state.{mode}"), mode
    sensors = "component.adaptative_climate.entity.binary_sensor"
    for sensor, names in (
        (ac.monitoring_sources, ("problems",)),
        (ac.monitoring_temperatures, ("problems", "max_gap")),
    ):
        key = er.async_get(bench.hass).async_get(sensor.entity_id).translation_key
        for name in names:
            assert name in sensor.attributes, name
            assert texts.get(f"{sensors}.{key}.state_attributes.{name}.name"), name
    key = (
        er.async_get(bench.hass).async_get(ac.outside_control.entity_id).translation_key
    )
    assert texts.get(f"component.adaptative_climate.entity.switch.{key}.name")


@spec("ENT-ON-1")
async def test_active_entity_id_is_the_source_of_the_mode(bench: Bench) -> None:
    heater(bench, hvac_action="heating")
    await bench.start([yaml_entry("Living room", heat_entity=HEATER)])
    ac = bench.ac("Living room")
    await ac.set_hvac_mode("heat")
    assert ac.state == "heat"
    assert ac.attr("active_entity_id") == HEATER
    assert ac.attr("hvac_action") == "heating"


# --- ENT-HA-1: temperatures shown by Home Assistant -----------------------------------------------


@spec("ENT-HA-1")
async def test_ent_ha_1_single_target_and_current_temperature(bench: Bench) -> None:
    heater(bench)
    bench.sensor(ROOM, 21.5)
    await bench.start(
        [yaml_entry("Living room", heat_entity=HEATER, temperature_sensor=ROOM)]
    )
    ac = bench.ac("Living room")
    await ac.set_hvac_mode("heat")
    await ac.set_temperature(temperature=22.0)
    assert ac.attr("current_temperature") == 21.5
    assert ac.attr("temperature") == 22.0
    assert ac.features & ClimateEntityFeature.TARGET_TEMPERATURE
    await bench.advance(15)
    assert bench.devices[HEATER].temperature == 22.0


@spec("ENT-HA-1")
async def test_ent_ha_1_low_and_high_targets(bench: Bench) -> None:
    range_pump(bench)
    await bench.start([yaml_entry("Living room", heat_cool_entity=PUMP)])
    ac = bench.ac("Living room")
    await ac.set_hvac_mode("heat_cool")
    await ac.set_temperature(target_temp_low=18.0, target_temp_high=24.0)
    assert ac.attr("target_temp_low") == 18.0
    assert ac.attr("target_temp_high") == 24.0
    assert ac.features & ClimateEntityFeature.TARGET_TEMPERATURE_RANGE
    await bench.advance(15)
    pump = bench.devices[PUMP]
    assert (pump.target_temp_low, pump.target_temp_high) == (18.0, 24.0)


@spec("ENT-HA-1", "CFG-UNIT-1")
async def test_ent_ha_1_in_fahrenheit(bench: Bench) -> None:
    """Home Assistant in °F: the entity shows its values in °F, without converting them twice."""
    heater(
        bench,
        unit="°F",
        current_temperature=68.0,
        temperature=68.0,
        min_temp=45,
        max_temp=95,
    )
    bench.sensor(ROOM, 70.0, unit="°F")
    bench.fahrenheit()
    await bench.start(
        [yaml_entry("Living room", heat_entity=HEATER, temperature_sensor=ROOM)]
    )
    ac = bench.ac("Living room")
    await ac.set_hvac_mode("heat")
    await ac.set_temperature(temperature=72.0)
    assert ac.attr("current_temperature") == 70.0
    assert ac.attr("temperature") == 72.0
    await bench.advance(15)
    assert bench.devices[HEATER].temperature == 72.0


# --- Dashboard card -------------------------------------------------------------------------------

# Where the integration serves the card (ARCHITECTURE ARCH-12): the only name
# these tests take outside the spec. The frontend package is not installed in
# the tests, so what a browser loads is checked here through `http` alone
# (ARCHITECTURE ARCH-13, testability of ENT-CARD-1).
CARD_URL = "/adaptative_climate/frontend/adaptative-climate-card.js"
CARD_FILE = (
    Path(__file__).resolve().parents[3]
    / "custom_components/adaptative_climate/frontend/adaptative-climate-card.js"
)


@pytest.fixture
def card_file() -> Iterator[bytes]:
    """The card file, as the release puts it in the integration.

    The build of a developer is used as it is. Without one (the CI), a stand-in
    is written for the test and removed after.
    """
    if CARD_FILE.is_file():
        yield CARD_FILE.read_bytes()
        return
    created_folder = not CARD_FILE.parent.exists()
    CARD_FILE.parent.mkdir(parents=True, exist_ok=True)
    content = b"// stand-in of the card file, for the spec tests\n"
    CARD_FILE.write_bytes(content)
    try:
        yield content
    finally:
        CARD_FILE.unlink()
        if created_folder:
            CARD_FILE.parent.rmdir()


@spec("ENT-CARD-1")
async def test_the_card_is_provided_with_the_integration(
    bench: Bench, aiohttp_client: Any, socket_enabled: None, card_file: bytes
) -> None:
    """Nothing else to install: the integration serves the card file.

    `socket_enabled`: the test client of `http` listens on 127.0.0.1, as for the
    `hass_client` fixture of Home Assistant.
    """
    heater(bench)
    await bench.start([yaml_entry("Living room", heat_entity=HEATER)])
    client = await aiohttp_client(bench.hass.http.app)
    response = await client.get(f"{CARD_URL}?v=1")
    assert response.status == 200
    assert await response.read() == card_file
