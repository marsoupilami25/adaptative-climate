"""Spec §1.3.5.5 Humidity.

Rules ENT-HUM, SRC-DATA-14, §3.1.8 (CFG-HUM), and the humidity in SRC-SET-4 and
MON-SRC-4.

The usual setup: a heater for heat (no target humidity, reads 40 %), an aircon for cool
(target humidity 30-60 %, step 2, reads 50 %, target 50 %) and a dehumidifier for dry
(target humidity 40-80 %, step 5, reads 60 %, target 55 %). The entity: range 30-80 %,
step 1 %.
"""

from typing import Any

from homeassistant.exceptions import HomeAssistantError
import pytest

from tests.integration.spec.harness import Bench, created, refused, yaml_entry

spec = pytest.mark.spec

HEATER = "climate.heater"
AIRCON = "climate.aircon"
DRYER = "climate.dryer"
PUMP = "climate.heat_pump"
ROOM = "sensor.room"
HUMIDITY_SENSOR = "sensor.room_humidity"
TARGET_HUMIDITY = 4
SETTLE = 12


def ac(bench: Bench) -> Any:
    return bench.ac("Living room")


def current(bench: Bench) -> Any:
    return ac(bench).attr("current_humidity")


def humidity(bench: Bench) -> Any:
    return ac(bench).attr("humidity")


def humidity_range(bench: Bench) -> tuple[Any, Any, Any]:
    return (
        ac(bench).attr("min_humidity"),
        ac(bench).attr("max_humidity"),
        ac(bench).attr("target_humidity_step"),
    )


def declared(bench: Bench) -> bool:
    return bool(ac(bench).features & TARGET_HUMIDITY)


def asked(device: Any) -> list[Any]:
    return device.values_asked("humidity")


def devices(
    bench: Bench,
    heater: dict[str, Any] | None = None,
    aircon: dict[str, Any] | None = None,
    dryer: dict[str, Any] | None = None,
) -> tuple[Any, Any, Any]:
    h = bench.device(HEATER, ["heat"], **{"current_humidity": 40.0, **(heater or {})})
    a = bench.device(
        AIRCON,
        ["cool"],
        **{
            "current_humidity": 50.0,
            "humidity_target": True,
            "humidity": 50.0,
            "min_humidity": 30.0,
            "max_humidity": 60.0,
            "target_humidity_step": 2,
            **(aircon or {}),
        },
    )
    d = bench.device(
        DRYER,
        ["dry"],
        **{
            "current_humidity": 60.0,
            "humidity_target": True,
            "humidity": 55.0,
            "min_humidity": 40.0,
            "max_humidity": 80.0,
            "target_humidity_step": 5,
            **(dryer or {}),
        },
    )
    return h, a, d


async def start(bench: Bench, **options: Any) -> tuple[Any, Any, Any]:
    """The usual setup, started; the entity is OFF, nothing discovered yet."""
    h, a, d = devices(bench)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                cool_entity=AIRCON,
                dry_entity=DRYER,
                **options,
            )
        ]
    )
    return h, a, d


async def run(bench: Bench, mode: str) -> None:
    """The user asks for a mode; the settings are sent after the settle time."""
    await ac(bench).set_hvac_mode(mode)
    await bench.advance(SETTLE + 3)


# --- SRC-DATA-14, ENT-HUM-5 to ENT-HUM-7: feature, range, step ---------------------------------


@spec("SRC-DATA-14", "ENT-HUM-5", "ENT-HUM-6", "ENT-HUM-7", "ENT-HUM-14")
async def test_ent_hum_5_feature_range_and_step_from_every_source(bench: Bench) -> None:
    """Read while every source is off, before any mode ran; the same in every mode."""
    await start(bench)
    assert declared(bench)
    assert humidity_range(bench) == (30.0, 80.0, 1)
    await run(bench, "heat")  # its source has no target humidity
    assert declared(bench)
    assert humidity_range(bench) == (30.0, 80.0, 1)


@spec("ENT-HUM-7")
async def test_ent_hum_7_step_divides_every_step(bench: Bench) -> None:
    devices(bench, dryer={"target_humidity_step": 4})
    await bench.start([yaml_entry("Living room", cool_entity=AIRCON, dry_entity=DRYER)])
    assert humidity_range(bench)[2] == 2


@spec("ENT-HUM-5")
async def test_ent_hum_5_not_declared_without_a_source_that_has_it(
    bench: Bench,
) -> None:
    bench.device(HEATER, ["heat"], current_humidity=40.0)
    await bench.start([yaml_entry("Living room", heat_entity=HEATER)])
    assert not declared(bench)
    assert humidity(bench) is None
    assert current(bench) == 40.0  # a current humidity without target humidity
    with pytest.raises(HomeAssistantError):
        await ac(bench).set_humidity(50)


@spec("ENT-HUM-6", "CFG-HUM-3")
async def test_ent_hum_6_limits_only_narrow(bench: Bench) -> None:
    """min_humidity 40 narrows; max_humidity 90, outside the range 30-80, changes nothing."""
    await start(bench, min_humidity=40, max_humidity=90)
    assert humidity_range(bench)[:2] == (40.0, 80.0)


@spec("SRC-DATA-14", "ENT-HUM-5")
async def test_src_data_14_removal_confirmed(bench: Bench) -> None:
    """The feature no longer shown stays for removal_confirmation_timer."""
    _, aircon, dryer = await start(bench)
    await dryer.set(humidity_target=False)
    await aircon.set(humidity_target=False)
    await bench.advance(30)
    assert declared(bench)
    await bench.advance(35)
    assert not declared(bench)


@spec("SRC-DATA-14", "ENT-HUM-7")
async def test_src_data_14_a_step_no_longer_shown(bench: Bench) -> None:
    """Steps 2 and 4: 2. The dehumidifier stops showing its step: 1 %, once confirmed."""
    _, _, dryer = devices(bench, dryer={"target_humidity_step": 4})
    await bench.start([yaml_entry("Living room", cool_entity=AIRCON, dry_entity=DRYER)])
    assert humidity_range(bench)[2] == 2
    await dryer.set(target_humidity_step=None)
    assert humidity_range(bench)[2] == 2
    await bench.advance(65)
    assert humidity_range(bench)[2] == 1


@spec("SRC-DATA-14", "ENT-HUM-6")
async def test_src_data_14_kept_while_away_and_across_restarts(bench: Bench) -> None:
    _, aircon, dryer = await start(bench)
    await aircon.set(available=False)
    await dryer.set(available=False)
    await bench.restart()
    assert declared(bench)
    assert humidity_range(bench) == (30.0, 80.0, 1)


# --- ENT-HUM-1 to ENT-HUM-4: reference humidity ------------------------------------------------


@spec("ENT-HUM-2", "ENT-HUM-4", "SRC-STATE-11")
async def test_ent_hum_2_mean_of_the_sources_whatever_their_state(bench: Bench) -> None:
    """40, 50 and 60 %, all off: 50 %. A change of a source is followed."""
    heater, _, _ = await start(bench)
    assert current(bench) == 50.0
    await run(bench, "heat")
    assert current(bench) == 50.0
    await heater.set(current_humidity=46.0)
    assert current(bench) == 52.0


@spec("ENT-HUM-2")
async def test_ent_hum_2_each_source_entity_counts_once(bench: Bench) -> None:
    """The heat pump serves heat and cool (40 %), the dehumidifier dry (60 %): 50 %."""
    bench.device(PUMP, ["heat", "cool"], current_humidity=40.0)
    bench.device(DRYER, ["dry"], current_humidity=60.0)
    await bench.start(
        [
            yaml_entry(
                "Living room", heat_entity=PUMP, cool_entity=PUMP, dry_entity=DRYER
            )
        ]
    )
    assert current(bench) == 50.0


@spec("ENT-HUM-2", "ENT-HUM-3")
async def test_ent_hum_2_a_source_without_reading_does_not_count(bench: Bench) -> None:
    """The heater shows no current humidity, the dehumidifier is unavailable: 50 %."""
    devices(bench, heater={"current_humidity": None}, dryer={"available": False})
    await bench.start(
        [
            yaml_entry(
                "Living room", heat_entity=HEATER, cool_entity=AIRCON, dry_entity=DRYER
            )
        ]
    )
    assert current(bench) == 50.0


@spec("ENT-HUM-2", "CFG-HUM-2")
async def test_ent_hum_2_the_source_of_the_mode_chosen(bench: Bench) -> None:
    await start(bench, humidity_reference="dry")
    assert current(bench) == 60.0
    await run(bench, "cool")
    assert current(bench) == 60.0


@spec("ENT-HUM-3")
async def test_ent_hum_3_chosen_source_without_reading_no_fallback(
    bench: Bench,
) -> None:
    _, _, dryer = await start(bench, humidity_reference="dry")
    await dryer.set(current_humidity=None)
    assert current(bench) is None


@spec("ENT-HUM-1", "ENT-HUM-4", "CFG-HUM-1")
@pytest.mark.parametrize(
    ("sensor", "expected"),
    [
        pytest.param({"value": 47.0}, 47.0, id="%"),
        pytest.param(
            {"value": 47.0, "unit": None, "device_class": None}, 47.0, id="no unit"
        ),
        pytest.param({"value": "unavailable"}, 50.0, id="unavailable: the sources"),
        pytest.param({"value": "damp"}, 50.0, id="text: the sources"),
    ],
)
async def test_ent_hum_1_the_humidity_sensor(
    bench: Bench, sensor: dict[str, Any], expected: float
) -> None:
    devices(bench)
    value = sensor.pop("value")
    bench.sensor(
        HUMIDITY_SENSOR, value, **{"unit": "%", "device_class": "humidity", **sensor}
    )
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                cool_entity=AIRCON,
                dry_entity=DRYER,
                humidity_sensor=HUMIDITY_SENSOR,
            )
        ]
    )
    assert current(bench) == expected


@spec("ENT-HUM-1", "ENT-HUM-4")
async def test_ent_hum_1_a_change_of_the_sensor_is_followed(bench: Bench) -> None:
    devices(bench)
    room = bench.sensor(HUMIDITY_SENSOR, 47.0, unit="%", device_class="humidity")
    await bench.start(
        [yaml_entry("Living room", cool_entity=AIRCON, humidity_sensor=HUMIDITY_SENSOR)]
    )
    await room.set(52.0)
    assert current(bench) == 52.0
    await room.set("unavailable")
    assert current(bench) == 50.0


@spec("ENT-HUM-1", "CFG-HUM-1")
async def test_ent_hum_1_a_unit_that_is_not_a_humidity_while_running(
    bench: Bench,
) -> None:
    devices(bench)
    room = bench.sensor(HUMIDITY_SENSOR, 47.0, unit="%", device_class="humidity")
    await bench.start(
        [yaml_entry("Living room", cool_entity=AIRCON, humidity_sensor=HUMIDITY_SENSOR)]
    )
    await room.set(unit="°C")
    assert current(bench) == 50.0


# --- ENT-HUM-8, ENT-HUM-13: kept, first value ----------------------------------------------------


@spec("ENT-HUM-13")
async def test_ent_hum_13_first_value_from_the_first_source_that_shows_one(
    bench: Bench,
) -> None:
    """The heater shows none; the aircon (cool) comes before the dehumidifier (dry)."""
    await start(bench)
    assert humidity(bench) == 50.0


@spec("ENT-HUM-13")
async def test_ent_hum_13_a_source_not_available_is_skipped(bench: Bench) -> None:
    """The aircon is unavailable: the target of the dehumidifier, 55 %, is taken."""
    devices(bench, aircon={"available": False})
    await bench.start([yaml_entry("Living room", cool_entity=AIRCON, dry_entity=DRYER)])
    assert humidity(bench) == 55.0


@spec("ENT-HUM-13")
async def test_ent_hum_13_nothing_shown_middle_of_the_range(bench: Bench) -> None:
    """Range 30-80, step 2: 55 is between 54 and 56, the lower one is taken."""
    devices(
        bench,
        aircon={"humidity": None},
        dryer={"humidity": None, "target_humidity_step": 2},
    )
    await bench.start([yaml_entry("Living room", cool_entity=AIRCON, dry_entity=DRYER)])
    assert humidity(bench) == 54.0


@spec("ENT-HUM-13", "ENT-HUM-5")
async def test_ent_hum_13_taken_when_the_feature_appears(bench: Bench) -> None:
    heater = bench.device(HEATER, ["heat"])
    await bench.start([yaml_entry("Living room", heat_entity=HEATER)])
    assert not declared(bench)
    await heater.set(humidity_target=True, humidity=45.0)
    assert declared(bench)
    assert humidity(bench) == 45.0


@spec("ENT-HUM-8", "ENT-DATA-1")
async def test_ent_hum_8_kept_across_modes_and_restarts(bench: Bench) -> None:
    _, _, dryer = await start(bench)
    await ac(bench).set_humidity(65)
    await run(bench, "heat")
    assert humidity(bench) == 65.0
    await ac(bench).set_hvac_mode("off")
    await bench.restart()
    assert humidity(bench) == 65.0
    dryer.clear_calls()
    await run(bench, "dry")
    assert asked(dryer) == [65.0]


# --- ENT-HUM-9, ENT-HUM-14: set by the user, shown ----------------------------------------------


@spec("ENT-HUM-9", "ENT-HUM-14")
async def test_ent_hum_9_set_in_off_kept_not_sent(bench: Bench) -> None:
    _, aircon, dryer = await start(bench)
    await ac(bench).set_humidity(62)
    assert ac(bench).state == "off"
    assert humidity(bench) == 62.0
    assert asked(aircon) == [] and asked(dryer) == []


@spec("ENT-HUM-9")
async def test_ent_hum_9_rounded_to_the_step(bench: Bench) -> None:
    devices(bench, dryer={"target_humidity_step": 4})
    await bench.start([yaml_entry("Living room", cool_entity=AIRCON, dry_entity=DRYER)])
    await ac(bench).set_humidity(63)
    assert humidity(bench) == 64.0


@spec("ENT-HUM-9")
async def test_ent_hum_9_out_of_the_range_refused(bench: Bench) -> None:
    await start(bench)
    with pytest.raises(HomeAssistantError):
        await ac(bench).set_humidity(85)
    assert humidity(bench) == 50.0


# --- ENT-HUM-10: sent to the active source --------------------------------------------------------


@spec("ENT-HUM-10", "SRC-SET-2")
async def test_ent_hum_10_sent_in_the_range_and_on_the_step_of_the_source(
    bench: Bench,
) -> None:
    """72 %: the aircon (30-60) gets 60, the dehumidifier (step 5) 70; 72 is kept."""
    _, aircon, dryer = await start(bench)
    await ac(bench).set_humidity(72)
    await run(bench, "cool")
    assert aircon.humidity == 60.0
    await run(bench, "dry")
    assert dryer.humidity == 70.0
    assert humidity(bench) == 72.0


@spec("ENT-HUM-10")
async def test_ent_hum_10_rounded_toward_the_inside_of_the_source(bench: Bench) -> None:
    """The dehumidifier at 41-80 %, step 5: 35 % gives 41, which is not on its step: 45."""
    _, _, dryer = devices(bench, dryer={"min_humidity": 41.0})
    await bench.start([yaml_entry("Living room", cool_entity=AIRCON, dry_entity=DRYER)])
    await ac(bench).set_humidity(35)
    await run(bench, "dry")
    assert dryer.humidity == 45.0


@spec("ENT-HUM-10")
async def test_ent_hum_10_rounded_toward_the_inside_at_the_top(bench: Bench) -> None:
    """The dehumidifier at 40-78 %, step 5: 80 % gives 78, which is not on its step: 75."""
    _, _, dryer = devices(bench, dryer={"max_humidity": 78.0})
    await bench.start([yaml_entry("Living room", cool_entity=AIRCON, dry_entity=DRYER)])
    await ac(bench).set_humidity(78)
    await run(bench, "dry")
    assert dryer.humidity == 75.0


@spec("ENT-HUM-10")
async def test_ent_hum_10_set_in_a_mode_reaches_the_active_source(bench: Bench) -> None:
    _, _, dryer = await start(bench)
    await run(bench, "dry")
    dryer.clear_calls()
    await ac(bench).set_humidity(66)
    assert asked(dryer) == [65.0]


@spec("ENT-HUM-10", "ENT-HUM-8")
async def test_ent_hum_10_a_source_without_target_humidity_gets_none(
    bench: Bench,
) -> None:
    heater, _, _ = await start(bench)
    await run(bench, "heat")
    await ac(bench).set_humidity(58)
    assert asked(heater) == []
    assert humidity(bench) == 58.0


@spec("ENT-HUM-10")
async def test_ent_hum_10_bi_source_the_source_of_the_phase(bench: Bench) -> None:
    """Room at 15 °C: the phase heat; the heater gets the target humidity, not the aircon."""
    heater = bench.device(
        HEATER, ["heat"], temperature=19.0, humidity_target=True, humidity=45.0
    )
    aircon = bench.device(
        AIRCON, ["cool"], temperature=25.0, humidity_target=True, humidity=45.0
    )
    bench.sensor(ROOM, 15.0)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                cool_entity=AIRCON,
                temperature_sensor=ROOM,
            )
        ]
    )
    await ac(bench).set_humidity(52)
    await run(bench, "heat_cool")
    assert ac(bench).attr("phase") == "heat"
    assert heater.humidity == 52.0
    assert asked(aircon) == []


# --- ENT-HUM-11, ENT-HUM-12: takeover, capabilities changed ---------------------------------------


@spec("ENT-HUM-11", "SRC-SET-11")
async def test_ent_hum_11_taken_from_the_active_source_even_beyond_the_limits(
    bench: Bench,
) -> None:
    """max_humidity 70: 75 % set on the dehumidifier is kept, and not sent back."""
    _, _, dryer = await start(bench, max_humidity=70)
    await run(bench, "dry")
    dryer.clear_calls()
    await dryer.set(humidity=75.0)
    assert humidity(bench) == 75.0
    assert asked(dryer) == []


@spec("ENT-HUM-11", "ENT-SET-2")
@pytest.mark.parametrize("mode", ["cool", "off"])
async def test_ent_hum_11_from_another_source_ignored(bench: Bench, mode: str) -> None:
    _, _, dryer = await start(bench)
    await run(bench, mode)
    await dryer.set(humidity=75.0)
    assert humidity(bench) == 50.0


@spec("ENT-HUM-12", "ENT-CAP-7")
async def test_ent_hum_12_takeover_does_not_survive_a_change_of_capabilities(
    bench: Bench,
) -> None:
    """75 % taken beyond max_humidity 70; the dehumidifier changes its range: 70, sent."""
    _, _, dryer = await start(bench, max_humidity=70)
    await run(bench, "dry")
    await dryer.set(humidity=75.0)
    dryer.clear_calls()
    await dryer.set(max_humidity=78.0)
    assert humidity(bench) == 70.0
    assert asked(dryer) == [70.0]


@spec("ENT-HUM-12")
async def test_ent_hum_12_a_takeover_below_the_range(bench: Bench) -> None:
    """min_humidity 40: 32 % taken from the aircon; its range changes: 40, sent."""
    _, aircon, _ = await start(bench, min_humidity=40)
    await run(bench, "cool")
    await aircon.set(humidity=32.0)
    assert humidity(bench) == 32.0
    aircon.clear_calls()
    await aircon.set(max_humidity=58.0)
    assert humidity(bench) == 40.0
    assert asked(aircon) == [40.0]


# --- SRC-SET-4, MON-SRC-4: compared within a step, not applied -----------------------------------


@spec("SRC-SET-4", "MON-SRC-4")
async def test_src_set_4_humidity_within_a_step_is_the_same(bench: Bench) -> None:
    """The dehumidifier (step 5) keeps 68 % for 70 % sent: no problem."""
    _, _, dryer = await start(bench, monitoring_delay_timer=0)
    await ac(bench).set_humidity(70)
    dryer.ignore = {"set_humidity"}
    await dryer.set(humidity=68.0)
    await run(bench, "dry")
    await bench.advance(35)
    assert ac(bench).monitoring_sources.state == "off"


@spec("SRC-SET-9", "MON-SRC-4")
async def test_mon_src_4_target_humidity_not_applied(bench: Bench) -> None:
    _, _, dryer = await start(bench, monitoring_delay_timer=0)
    await run(bench, "dry")
    dryer.ignore = {"set_humidity"}
    await ac(bench).set_humidity(70)
    await bench.advance(31)
    sensor = ac(bench).monitoring_sources
    assert sensor.state == "on"
    assert "humidity" in str(sensor.attr("problems"))
    assert humidity(bench) == 70.0


# --- CFG-HUM-1 to CFG-HUM-3: configuration --------------------------------------------------------


def world(bench: Bench) -> None:
    devices(bench)
    bench.sensor(ROOM, 20.0)
    bench.sensor(HUMIDITY_SENSOR, 50.0, unit="%", device_class="humidity")


@spec("CFG-HUM-1", "CFG-HUM-2", "CFG-HUM-3", "CFG-CHECK-1")
@pytest.mark.parametrize(
    "options",
    [
        pytest.param(
            {"cool_entity": AIRCON, "humidity_sensor": ROOM}, id="sensor not in %"
        ),
        pytest.param(
            {"cool_entity": AIRCON, "humidity_reference": "dry"},
            id="reference without source",
        ),
        pytest.param(
            {
                "heat_entity": HEATER,
                "cool_entity": AIRCON,
                "humidity_reference": "heat_cool",
            },
            id="reference on the bi-source heat_cool",
        ),
        pytest.param(
            {"cool_entity": AIRCON, "min_humidity": 60, "max_humidity": 60},
            id="max not above min",
        ),
        pytest.param(
            {"cool_entity": AIRCON, "max_humidity": 120}, id="max out of range"
        ),
    ],
)
async def test_cfg_hum_refused(bench: Bench, options: dict[str, Any]) -> None:
    world(bench)
    await bench.start()
    result = await bench.create_entry(name="Living room", **options)
    assert refused(result), result


@spec("CFG-HUM-1", "CFG-HUM-2", "ENT-HUM-3")
async def test_cfg_hum_accepted(bench: Bench) -> None:
    """A humidity sensor, the reference on the heater, which has no humidity: accepted."""
    world(bench)
    bench.devices[HEATER].current_humidity = None
    await bench.start()
    result = await bench.create_entry(
        name="Living room",
        heat_entity=HEATER,
        cool_entity=AIRCON,
        humidity_reference="heat",
        min_humidity=35,
        max_humidity=65,
    )
    assert created(result), result
    assert current(bench) is None
    assert humidity_range(bench)[:2] == (35.0, 60.0)
