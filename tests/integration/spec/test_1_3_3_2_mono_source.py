"""Spec §1.3.3.1 and §1.3.3.2: run and rest of a mono-source mode (ENT-TYPE-6, ENT-TYPE-7, ENT-MONO).

The example of §1.3.3.2.1: `heat` on a radiator, target 20, `room_gap` 1.5,
`outside_gap` 3, `rest_hysteresis` 0.5. The rest zone is an outside at 23 and
above, the room zone a room at 21.5 and above. The source runs again with an
outside below 22.5, or a room below 21.
"""

from typing import Any

import pytest

from tests.integration.spec.harness import Bench, Device, RoomSensor, yaml_entry

spec = pytest.mark.spec

HEATER = "climate.heater"
AIRCON = "climate.aircon"
DEVICE = "climate.device"
ROOM = "sensor.room"
OUTSIDE = "sensor.outside"

ZONES = {"room_gap": 1.5, "outside_gap": 3, "rest_hysteresis": 0.5}


def ac(bench: Bench) -> Any:
    return bench.ac("Living room")


def resting(bench: Bench) -> bool:
    return ac(bench).attr("outside_rest") is True


async def radiator(
    bench: Bench, room: float = 22.0, outside: float = 22.0, **options: Any
) -> tuple[Device, RoomSensor, RoomSensor]:
    """The radiator in `heat`, target 20; the room and outside sensors."""
    heater = bench.device(HEATER, ["heat"], temperature=20.0)
    room_sensor = bench.sensor(ROOM, room)
    outside_sensor = bench.sensor(OUTSIDE, outside)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                temperature_sensor=ROOM,
                outside_temperature_sensor=OUTSIDE,
                **{**ZONES, **options},
            )
        ]
    )
    await ac(bench).set_hvac_mode("heat")
    await bench.advance(15)
    return heater, room_sensor, outside_sensor


async def at_rest(bench: Bench) -> tuple[Device, RoomSensor, RoomSensor]:
    """The radiator at rest: room 22, outside 23.5; its calls cleared."""
    heater, room, outside = await radiator(bench)
    await outside.set(23.5)
    assert resting(bench)
    heater.clear_calls()
    return heater, room, outside


# --- ENT-TYPE-6: run and rest ------------------------------------------------------------------


@spec("ENT-TYPE-6", "ENT-MONO-2", "ENT-ON-2")
async def test_ent_type_6_rest_turns_the_source_off_and_shows_idle(
    bench: Bench,
) -> None:
    heater, _, outside = await radiator(bench)
    assert heater.hvac_mode == "heat"
    assert ac(bench).attr("outside_rest") is False
    heater.clear_calls()
    await outside.set(23.5)
    assert heater.modes_asked() == ["off"]
    assert ac(bench).state == "heat"
    assert ac(bench).attr("hvac_action") == "idle"
    assert ac(bench).attr("active_entity_id") == HEATER
    assert resting(bench)


@spec("ENT-TYPE-6")
async def test_ent_type_6_settings_changed_at_rest_are_sent_with_the_next_run(
    bench: Bench,
) -> None:
    """Target 19.5 at rest: shown, not sent; sent when the radiator runs again."""
    heater, _, outside = await at_rest(bench)
    await ac(bench).set_temperature(temperature=19.5)
    await bench.advance(15)
    assert ac(bench).attr("temperature") == 19.5
    assert resting(bench)
    assert heater.calls == []
    await outside.set(21.0)
    await bench.advance(15)
    assert heater.modes_asked() == ["heat"]
    assert heater.temperature == 19.5


# --- ENT-TYPE-7: a sub-machine of ON(m) ----------------------------------------------------------


@spec("ENT-TYPE-7")
async def test_ent_type_7_nothing_runs_outside_on(bench: Bench) -> None:
    heater = bench.device(HEATER, ["heat"], temperature=20.0)
    bench.sensor(ROOM, 22.0)
    outside = bench.sensor(OUTSIDE, 22.0)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                temperature_sensor=ROOM,
                outside_temperature_sensor=OUTSIDE,
                **ZONES,
            )
        ]
    )
    for value in (23.5, 20.0, 24.0):
        await outside.set(value)
    assert ac(bench).state == "off"
    assert ac(bench).attr("outside_rest") is False
    assert heater.calls == []


@spec("ENT-TYPE-7", "ENT-MONO-3")
async def test_ent_type_7_forcing_kept_while_the_stored_mode_stays(
    bench: Bench,
) -> None:
    """Forced, then the radiator away (NO_SOURCE) and back: still forced."""
    heater, _, _ = await at_rest(bench)
    await ac(bench).set_hvac_mode("heat")
    await heater.set(available=False)
    assert ac(bench).state == "unavailable"
    await heater.set(available=True)
    assert ac(bench).state == "heat"
    assert not resting(bench)
    assert heater.hvac_mode == "heat"


@spec("ENT-TYPE-7", "ENT-MONO-3")
async def test_ent_type_7_forcing_cleared_when_the_stored_mode_changes(
    bench: Bench,
) -> None:
    heater, _, _ = await at_rest(bench)
    await ac(bench).set_hvac_mode("heat")
    assert heater.hvac_mode == "heat"
    await ac(bench).set_hvac_mode("off")
    heater.clear_calls()
    await ac(bench).set_hvac_mode("heat")
    assert resting(bench)
    assert heater.calls == []
    assert heater.hvac_mode == "off"


# --- ENT-MONO-1: zones -------------------------------------------------------------------------


@spec("ENT-MONO-1")
@pytest.mark.parametrize(
    ("room", "outside", "rests"),
    [
        pytest.param(21.5, 23.0, True, id="both at their bound"),
        pytest.param(25.0, 30.0, True, id="both far in"),
        pytest.param(21.4, 23.0, False, id="room below its zone"),
        pytest.param(21.5, 22.9, False, id="outside below its zone"),
    ],
)
async def test_ent_mono_1_heat_zones_above_the_target(
    bench: Bench, room: float, outside: float, rests: bool
) -> None:
    heater, _, _ = await radiator(bench, room, outside)
    assert resting(bench) is rests
    assert heater.hvac_mode == ("off" if rests else "heat")


@spec("ENT-MONO-1")
@pytest.mark.parametrize(
    ("room", "outside", "rests"),
    [
        pytest.param(22.5, 21.0, True, id="both at their bound"),
        pytest.param(22.6, 21.0, False, id="room above its zone"),
        pytest.param(22.5, 21.1, False, id="outside above its zone"),
    ],
)
async def test_ent_mono_1_cool_zones_below_the_target(
    bench: Bench, room: float, outside: float, rests: bool
) -> None:
    """Target 24: rest zone 21 and below, room zone 22.5 and below."""
    aircon = bench.device(AIRCON, ["cool"], temperature=24.0)
    bench.sensor(ROOM, room)
    bench.sensor(OUTSIDE, outside)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                cool_entity=AIRCON,
                temperature_sensor=ROOM,
                outside_temperature_sensor=OUTSIDE,
                **ZONES,
            )
        ]
    )
    await ac(bench).set_hvac_mode("cool")
    assert resting(bench) is rests
    assert aircon.hvac_mode == ("off" if rests else "cool")


@spec("ENT-MONO-1", "ENT-TGT-11")
@pytest.mark.parametrize(
    ("mode", "room", "outside"),
    [
        pytest.param("heat", 22.0, 23.5, id="heat: from the low target"),
        pytest.param("cool", 23.0, 21.5, id="cool: from the high target"),
    ],
)
async def test_ent_mono_1_a_device_with_low_and_high_targets(
    bench: Bench, mode: str, room: float, outside: float
) -> None:
    """Targets 20 / 25 shown in heat and cool: the zones start from the one of the mode."""
    device = bench.device(
        DEVICE,
        [mode],
        single_target=False,
        range_target=True,
        target_temp_low=20.0,
        target_temp_high=25.0,
    )
    bench.sensor(ROOM, room)
    sensor = bench.sensor(OUTSIDE, outside)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                **{f"{mode}_entity": DEVICE},
                temperature_sensor=ROOM,
                outside_temperature_sensor=OUTSIDE,
                **ZONES,
            )
        ]
    )
    await ac(bench).set_hvac_mode(mode)
    assert ac(bench).attr("target_temp_low") == 20.0
    assert resting(bench)
    assert device.hvac_mode == "off"
    await sensor.set(20.0 if mode == "heat" else 25.0)
    assert not resting(bench)


@spec("ENT-MONO-1")
async def test_ent_mono_1_no_target_no_rest(bench: Bench) -> None:
    """A radiator without a target: no zones, it always runs."""
    heater = bench.device(HEATER, ["heat"], single_target=False)
    bench.sensor(ROOM, 22.0)
    bench.sensor(OUTSIDE, 30.0)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                temperature_sensor=ROOM,
                outside_temperature_sensor=OUTSIDE,
                **ZONES,
            )
        ]
    )
    await ac(bench).set_hvac_mode("heat")
    assert not resting(bench)
    assert heater.hvac_mode == "heat"


@spec("ENT-MONO-1")
@pytest.mark.parametrize("mode", ["heat_cool", "auto", "dry", "fan_only"])
async def test_ent_mono_1_other_modes_never_rest(bench: Bench, mode: str) -> None:
    device = bench.device(DEVICE, [mode])
    bench.sensor(ROOM, 22.0)
    outside = bench.sensor(OUTSIDE, 22.0)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                **{f"{mode}_entity": DEVICE},
                temperature_sensor=ROOM,
                outside_temperature_sensor=OUTSIDE,
                **ZONES,
            )
        ]
    )
    await ac(bench).set_hvac_mode(mode)
    for value in (-10.0, 40.0):
        await outside.set(value)
        assert not resting(bench)
        assert device.hvac_mode == mode


@spec("ENT-MONO-1")
async def test_ent_mono_1_hysteresis_keeps_the_decision(bench: Bench) -> None:
    """The outside between 22.5 and 23 changes nothing; at 22.5 the source runs."""
    heater, _, outside = await at_rest(bench)
    await outside.set(22.6)
    assert resting(bench)
    await outside.set(22.5)
    assert not resting(bench)
    assert heater.modes_asked() == ["heat"]
    await outside.set(22.9)
    assert not resting(bench)
    await outside.set(23.0)
    assert resting(bench)


@spec("ENT-MONO-1")
async def test_ent_mono_1_the_room_out_of_its_zone_makes_the_source_run(
    bench: Bench,
) -> None:
    heater, room, _ = await at_rest(bench)
    await room.set(21.1)
    assert resting(bench)
    await room.set(21.0)
    assert not resting(bench)
    assert heater.modes_asked() == ["heat"]


@spec("ENT-MONO-1", "ENT-TGT-7")
async def test_ent_mono_1_the_zones_follow_the_target(bench: Bench) -> None:
    """Target 21: room zone 22.5 and above; the room at 22 is out by 0.5: runs."""
    heater, _, _ = await at_rest(bench)
    await ac(bench).set_temperature(temperature=21.0)
    assert not resting(bench)
    assert heater.modes_asked() == ["heat"]


# --- ENT-MONO-3: forcing once ------------------------------------------------------------------


@spec("ENT-MONO-3")
@pytest.mark.parametrize(
    "request_mode",
    [
        pytest.param({"hvac_mode": "heat"}, id="set_hvac_mode"),
        pytest.param({"temperature": 20.0, "hvac_mode": "heat"}, id="set_temperature"),
    ],
)
async def test_ent_mono_3_a_request_for_the_mode_forces_once(
    bench: Bench, request_mode: dict[str, Any]
) -> None:
    """Forced: runs in the rest zone; the outside out of it ends the forcing."""
    heater, _, outside = await at_rest(bench)
    if "temperature" in request_mode:
        await ac(bench).set_temperature(**request_mode)
    else:
        await ac(bench).set_hvac_mode(request_mode["hvac_mode"])
    assert heater.modes_asked() == ["heat"]
    assert not resting(bench)
    await outside.set(25.0)
    assert not resting(bench)
    await outside.set(22.5)  # return: the forcing ends
    assert not resting(bench)
    heater.clear_calls()
    await outside.set(23.0)
    assert resting(bench)
    assert heater.modes_asked() == ["off"]


@spec("ENT-MONO-3")
async def test_ent_mono_3_a_request_while_running_does_not_force(
    bench: Bench,
) -> None:
    _, _, outside = await radiator(bench)
    await ac(bench).set_hvac_mode("heat")
    await outside.set(23.5)
    assert resting(bench)


@spec("ENT-MONO-3", "ENT-TGT-7")
async def test_ent_mono_3_a_target_change_ends_the_forcing(bench: Bench) -> None:
    """Forced; target 21 puts the room out of its zone (return), then 20 again: rest."""
    heater, _, _ = await at_rest(bench)
    await ac(bench).set_hvac_mode("heat")
    await ac(bench).set_temperature(temperature=21.0)
    assert not resting(bench)
    heater.clear_calls()
    await ac(bench).set_temperature(temperature=20.0)
    assert resting(bench)
    assert heater.modes_asked() == ["off"]


@spec("ENT-MONO-3", "ENT-TYPE-7")
async def test_ent_mono_3_a_restart_keeps_the_forcing(bench: Bench) -> None:
    heater, _, _ = await at_rest(bench)
    await ac(bench).set_hvac_mode("heat")
    await bench.restart()
    await bench.advance(15)
    assert ac(bench).state == "heat"
    assert not resting(bench)
    assert heater.hvac_mode == "heat"


# --- ENT-MONO-4: forcing from the device -------------------------------------------------------


@spec("ENT-MONO-4", "ENT-STATE-5")
async def test_ent_mono_4_the_resting_source_turned_back_on(bench: Bench) -> None:
    """The radiator turned on from its remote: it runs, forced, until the outside leaves."""
    heater, _, outside = await at_rest(bench)
    await heater.set(hvac_mode="heat")
    assert ac(bench).state == "heat"
    assert not resting(bench)
    assert heater.calls == []
    await outside.set(22.5)  # return: the forcing ends
    await outside.set(23.0)
    assert resting(bench)
    assert heater.modes_asked() == ["off"]


@spec("ENT-MONO-4", "ENT-STATE-5")
async def test_ent_mono_4_a_source_turned_on_while_the_entity_is_off(
    bench: Bench,
) -> None:
    heater = bench.device(HEATER, ["heat"], temperature=20.0)
    bench.sensor(ROOM, 22.0)
    bench.sensor(OUTSIDE, 23.5)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                temperature_sensor=ROOM,
                outside_temperature_sensor=OUTSIDE,
                **ZONES,
            )
        ]
    )
    await heater.set(hvac_mode="heat")
    assert ac(bench).state == "heat"
    assert not resting(bench)
    assert heater.calls == []
