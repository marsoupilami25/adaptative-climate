"""Outside temperature (ENT-OUT), and the outside control switch.

A radiator in `heat`, target 20, `room_gap` 1.5, `outside_gap` 3,
`rest_hysteresis` 0.5 (the example of the mono-source mode in the spec): it rests with the room at 21.5 and above,
and the outside at 23 and above.
"""

from datetime import datetime, timedelta
from typing import Any

from homeassistant.util import dt as dt_util
import pytest

from tests.integration.spec.harness import Bench, Device, yaml_entry

spec = pytest.mark.spec

HEATER = "climate.heater"
ROOM = "sensor.room"
OUTSIDE = "sensor.outside"
WEATHER = "weather.home"

ZONES = {"room_gap": 1.5, "outside_gap": 3, "rest_hysteresis": 0.5}
PERIOD = 1800  # the forecast is asked every 30 min


def ac(bench: Bench) -> Any:
    return bench.ac("Living room")


def outside(bench: Bench) -> Any:
    return ac(bench).attr("outside_temperature")


def resting(bench: Bench) -> bool:
    return ac(bench).attr("outside_rest") is True


def at(hours: float) -> datetime:
    """A time of the forecast: `hours` from now."""
    return dt_util.utcnow() + timedelta(hours=hours)


async def start(
    bench: Bench, sensor: str = OUTSIDE, *, room: Any = 22.0, **options: Any
) -> Device:
    """The radiator, target 20, the room sensor, and `sensor` as the outside sensor."""
    heater = bench.device(HEATER, ["heat"], temperature=20.0)
    bench.sensor(ROOM, room)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                temperature_sensor=ROOM,
                outside_temperature_sensor=sensor,
                **{**ZONES, **options},
            )
        ]
    )
    return heater


# --- ENT-OUT-1: the outside temperature ---------------------------------------------------------


@spec("ENT-OUT-1")
async def test_ent_out_1_the_value_of_a_sensor(bench: Bench) -> None:
    sensor = bench.sensor(OUTSIDE, 12.5)
    await start(bench)
    assert outside(bench) == 12.5
    await sensor.set(13.0)
    assert outside(bench) == 13.0
    await sensor.set("unavailable")
    assert outside(bench) is None


@spec("ENT-OUT-1", "CFG-SENS-6")
async def test_ent_out_1_a_sensor_in_fahrenheit(bench: Bench) -> None:
    bench.sensor(OUTSIDE, 50.0, unit="°F")
    await start(bench)
    assert outside(bench) == 10.0


@spec("ENT-OUT-1", "CFG-SENS-6")
async def test_ent_out_1_a_sensor_with_another_unit_has_no_value(
    bench: Bench,
) -> None:
    sensor = bench.sensor(OUTSIDE, 12.0)
    await start(bench)
    await sensor.set(50, unit="%")
    assert outside(bench) is None


@spec("ENT-OUT-1")
async def test_ent_out_1_a_weather_entity_without_forecast(bench: Bench) -> None:
    """`outside_forecast` 0: its current temperature; no forecast asked."""
    weather = bench.weather(WEATHER, 10.0, forecast=[(at(1), 12.0), (at(3), 16.0)])
    await start(bench, WEATHER)
    assert outside(bench) == 10.0
    await weather.set(11.0)
    assert outside(bench) == 11.0
    assert weather.asked == 0


@spec("ENT-OUT-1")
@pytest.mark.parametrize(
    "values",
    [
        pytest.param({"available": False}, id="unavailable"),
        pytest.param({"temperature": None}, id="without temperature"),
    ],
)
async def test_ent_out_1_a_weather_entity_without_value(
    bench: Bench, values: dict[str, Any]
) -> None:
    bench.weather(WEATHER, **values)
    await start(bench, WEATHER)
    assert outside(bench) is None


@spec("ENT-OUT-1")
async def test_ent_out_1_a_weather_entity_in_fahrenheit(bench: Bench) -> None:
    bench.weather(WEATHER, 50.0, unit="°F")
    await start(bench, WEATHER)
    assert outside(bench) == 10.0


@spec("ENT-OUT-1")
async def test_ent_out_1_without_outside_sensor(bench: Bench) -> None:
    """No outside temperature, no rest: the attributes are not shown."""
    bench.device(HEATER, ["heat"])
    await bench.start([yaml_entry("Living room", heat_entity=HEATER)])
    assert "outside_temperature" not in ac(bench).attributes
    assert "outside_rest" not in ac(bench).attributes


# --- ENT-OUT-2: the forecast ---------------------------------------------------------------------


@spec("ENT-OUT-2")
async def test_ent_out_2_interpolated_in_the_forecast(bench: Bench) -> None:
    """2 h ahead, points 1.5 h at 12 °C and 2.5 h at 16 °C: 14 °C."""
    bench.weather(WEATHER, 10.0, forecast=[(at(1.5), 12.0), (at(2.5), 16.0)])
    await start(bench, WEATHER, outside_forecast=2)
    assert outside(bench) == 14.0


@spec("ENT-OUT-2")
async def test_ent_out_2_a_point_without_temperature_is_left_out(
    bench: Bench,
) -> None:
    forecast = [(at(1.5), 12.0), (at(2), None), (at(2.5), 16.0)]
    bench.weather(WEATHER, 10.0, forecast=forecast)
    await start(bench, WEATHER, outside_forecast=2)
    assert outside(bench) == 14.0


@spec("ENT-OUT-2")
async def test_ent_out_2_asked_at_start_on_each_temperature_and_every_30_min(
    bench: Bench,
) -> None:
    weather = bench.weather(WEATHER, 10.0, forecast=[(at(1), 12.0), (at(3), 16.0)])
    await start(bench, WEATHER, outside_forecast=2)
    assert weather.asked == 1
    assert outside(bench) == 14.0
    weather.forecast = [(at(1), 18.0), (at(3), 22.0)]
    await weather.set(11.0)
    assert weather.asked == 2
    assert outside(bench) == 20.0
    weather.forecast = [(at(1), 4.0), (at(3), 8.0)]
    await bench.advance(PERIOD - 60, step=60)
    assert weather.asked == 2
    await bench.advance(60, step=60)
    assert weather.asked == 3
    assert outside(bench) == 7.0  # 30 min later, 2 h ahead is 2.5 h after the first now
    await bench.advance(PERIOD, step=60)
    assert weather.asked == 4


@spec("ENT-OUT-2")
@pytest.mark.parametrize(
    ("hours", "fail"),
    [
        pytest.param([], False, id="empty"),
        pytest.param([0.5, 1], False, id="too short"),
        pytest.param([3, 4], False, id="too late"),
        pytest.param([1, 3], True, id="the call fails"),
    ],
)
async def test_ent_out_2_without_a_point_on_each_side(
    bench: Bench, hours: list[float], fail: bool
) -> None:
    """The current temperature of the weather entity."""
    forecast = [(at(hour), 16.0) for hour in hours]
    weather = bench.weather(WEATHER, 10.0, forecast=forecast, fail=fail)
    await start(bench, WEATHER, outside_forecast=2)
    assert weather.asked == 1
    assert outside(bench) == 10.0


@spec("ENT-OUT-2", "ENT-MONO-1")
async def test_ent_out_2_the_source_rests_on_the_forecast(bench: Bench) -> None:
    """Now 10 °C, 24 °C in 2 h: the radiator rests already."""
    bench.weather(WEATHER, 10.0, forecast=[(at(1), 24.0), (at(3), 24.0)])
    heater = await start(bench, WEATHER, outside_forecast=2)
    await ac(bench).set_hvac_mode("heat")
    assert resting(bench)
    assert heater.hvac_mode == "off"


# --- ENT-OUT-3: the outside control switch -------------------------------------------------------


@spec("ENT-OUT-3", "ENT-OUT-4")
async def test_ent_out_3_the_switch_stops_and_restarts_the_rest(
    bench: Bench,
) -> None:
    bench.sensor(OUTSIDE, 23.5)
    heater = await start(bench)
    switch = ac(bench).outside_control
    assert switch.state == "on"
    await ac(bench).set_hvac_mode("heat")
    assert resting(bench)
    heater.clear_calls()
    await switch.turn_off()
    assert switch.state == "off"
    assert not resting(bench)
    assert heater.modes_asked() == ["heat"]
    heater.clear_calls()
    await switch.turn_on()
    assert switch.state == "on"
    assert resting(bench)
    assert heater.modes_asked() == ["off"]


@spec("ENT-OUT-3")
async def test_ent_out_3_its_state_is_kept_across_restarts(bench: Bench) -> None:
    bench.sensor(OUTSIDE, 23.5)
    await start(bench)
    await ac(bench).outside_control.turn_off()
    await bench.restart()
    assert ac(bench).outside_control.state == "off"
    await ac(bench).set_hvac_mode("heat")
    assert not resting(bench)


@spec("ENT-OUT-3")
@pytest.mark.parametrize(
    "options",
    [
        pytest.param({}, id="without outside sensor"),
        pytest.param(
            {"outside_temperature_sensor": OUTSIDE, "rest_management": False},
            id="rest_management off",
        ),
    ],
)
async def test_ent_out_3_no_switch(bench: Bench, options: dict[str, Any]) -> None:
    bench.device(HEATER, ["heat"])
    bench.sensor(OUTSIDE, 23.5)
    await bench.start([yaml_entry("Living room", heat_entity=HEATER, **options)])
    assert ac(bench).exists
    assert not ac(bench).outside_control.exists


@spec("ENT-OUT-3")
async def test_ent_out_3_the_switch_goes_with_rest_management(bench: Bench) -> None:
    bench.device(HEATER, ["heat"])
    bench.sensor(OUTSIDE, 23.5)
    await bench.start()
    await bench.create_entry(
        name="Living room", heat_entity=HEATER, outside_temperature_sensor=OUTSIDE
    )
    assert ac(bench).outside_control.exists
    await bench.change_options("Living room", rest_management=False)
    assert not ac(bench).outside_control.exists
    await bench.restart()
    assert not ac(bench).outside_control.exists


# --- ENT-OUT-4: usable ---------------------------------------------------------------------------


@spec("ENT-OUT-4", "MON-TEMP-6")
async def test_ent_out_4_the_outside_sensor_without_value(bench: Bench) -> None:
    sensor = bench.sensor(OUTSIDE, 23.5)
    heater = await start(bench)
    await ac(bench).set_hvac_mode("heat")
    assert resting(bench)
    heater.clear_calls()
    await sensor.set("unavailable")
    assert not resting(bench)
    assert heater.modes_asked() == ["heat"]


@spec("ENT-OUT-4", "ENT-REF-3")
async def test_ent_out_4_without_reference_temperature(bench: Bench) -> None:
    """The room sensor away, the radiator without reading: no reference, no rest."""
    bench.sensor(OUTSIDE, 23.5)
    heater = await start(bench)
    await heater.set(current_temperature=None)
    await ac(bench).set_hvac_mode("heat")
    assert resting(bench)
    await bench.sensors[ROOM].set("unavailable")
    assert ac(bench).attr("current_temperature") is None
    assert not resting(bench)
    assert heater.hvac_mode == "heat"


@spec("ENT-OUT-4", "CFG-CHECK-2")
async def test_ent_out_4_rest_management_off(bench: Bench) -> None:
    """The outside temperature is shown, the source never rests."""
    bench.sensor(OUTSIDE, 23.5)
    heater = await start(bench, rest_management=False)
    await ac(bench).set_hvac_mode("heat")
    assert outside(bench) == 23.5
    assert "outside_rest" not in ac(bench).attributes
    assert heater.hvac_mode == "heat"
