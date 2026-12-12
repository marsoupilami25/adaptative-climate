"""The bi-source `heat_cool` and the outside (ENT-WANT-3, ENT-WANT-5, ENT-PHASE-8, ENT-PHASE-9).

The example of the wanted phase in the spec: targets 19 / 24, `phase_anticipation` 0.5,
`outside_gap` 2, `rest_hysteresis` 0.5.

- The room: heat below 19.5, cool above 23.5; the outside decides with the
  room from 20 to 23.
- The outside: rest from 21 to 22; heat at 20.5 and below, cool at 22.5 and
  above.
"""

from typing import Any

import pytest

from tests.integration.spec.harness import Bench, Device, RoomSensor, yaml_entry

spec = pytest.mark.spec

HEATER = "climate.heater"
AIRCON = "climate.aircon"
ROOM = "sensor.room"
OUTSIDE = "sensor.outside"

OPTIONS = {"phase_anticipation": 0.5, "outside_gap": 2, "rest_hysteresis": 0.5}


def ac(bench: Bench) -> Any:
    return bench.ac("Living room")


def phase(bench: Bench) -> Any:
    return ac(bench).attr("phase")


def resting(bench: Bench) -> bool:
    return ac(bench).attr("outside_rest") is True


def clear(*devices: Device) -> None:
    for device in devices:
        device.clear_calls()


async def bi_source(
    bench: Bench, room: float = 21.5, outside: float = 21.5, **options: Any
) -> tuple[Device, Device, RoomSensor, RoomSensor]:
    """The heater, the aircon, the room and outside sensors; targets 19 / 24; still off."""
    heater = bench.device(HEATER, ["heat"])
    aircon = bench.device(AIRCON, ["cool"])
    room_sensor = bench.sensor(ROOM, room)
    outside_sensor = bench.sensor(OUTSIDE, outside)
    await bench.start(
        [
            yaml_entry(
                "Living room",
                heat_entity=HEATER,
                cool_entity=AIRCON,
                temperature_sensor=ROOM,
                outside_temperature_sensor=OUTSIDE,
                **{**OPTIONS, **options},
            )
        ]
    )
    await ac(bench).set_temperature(target_temp_low=19.0, target_temp_high=24.0)
    return heater, aircon, room_sensor, outside_sensor


async def at_rest(bench: Bench) -> tuple[Device, Device, RoomSensor, RoomSensor]:
    """REST(heat): room 21.5, outside 21.5; the calls cleared."""
    heater, aircon, room, outside = await bi_source(bench)
    await ac(bench).set_hvac_mode("heat_cool")
    assert resting(bench)
    assert phase(bench) == "heat"
    clear(heater, aircon)
    return heater, aircon, room, outside


# --- ENT-WANT-5, ENT-PHASE-8: the outside, and the rest -----------------------------------------------


@spec("ENT-WANT-5", "ENT-PHASE-8", "ENT-WANT-6", "ENT-TYPE-6")
async def test_ent_phase_8_both_sources_rest(bench: Bench) -> None:
    """Entering in the rest zone: REST(p), p from the fallback (tie on 21.5: heat)."""
    heater, aircon, _, _ = await bi_source(bench)
    await ac(bench).set_hvac_mode("heat_cool")
    assert ac(bench).state == "heat_cool"
    assert resting(bench)
    assert phase(bench) == "heat"
    assert ac(bench).attr("hvac_action") == "idle"
    assert heater.hvac_mode == "off"
    assert aircon.hvac_mode == "off"


@spec("ENT-WANT-5")
@pytest.mark.parametrize(
    ("outside", "expected"),
    [
        pytest.param(20.5, "heat", id="below the rest zone by the hysteresis"),
        pytest.param(22.5, "cool", id="above the rest zone by the hysteresis"),
        pytest.param(20.8, "heat", id="in the kept band: the fallback"),
        pytest.param(22.2, "heat", id="in the other kept band: the fallback"),
    ],
)
async def test_ent_want_5_the_outside_chooses_the_phase(
    bench: Bench, outside: float, expected: str
) -> None:
    """The room at 21.5, tie between the targets: the outside decides, else heat."""
    heater, aircon, _, _ = await bi_source(bench, outside=outside)
    await ac(bench).set_hvac_mode("heat_cool")
    assert not resting(bench)
    assert phase(bench) == expected
    running = heater if expected == "heat" else aircon
    assert running.hvac_mode == expected


@spec("ENT-WANT-5")
@pytest.mark.parametrize(
    "room",
    [
        pytest.param(19.8, id="near the heat threshold"),
        pytest.param(23.2, id="near the cool threshold"),
    ],
)
async def test_ent_want_5_the_room_too_near_a_threshold(
    bench: Bench, room: float
) -> None:
    """Inside the room zone by less than 0.5: the outside does not answer."""
    await bi_source(bench, room=room)
    await ac(bench).set_hvac_mode("heat_cool")
    assert not resting(bench)
    assert phase(bench) == ("heat" if room < 21.5 else "cool")


@spec("ENT-WANT-3", "ENT-WANT-5")
async def test_ent_want_3_no_rest_zone_with_close_targets(bench: Bench) -> None:
    """Targets 19 / 22, less than twice outside_gap apart: no rest zone."""
    heater, _, _, _ = await bi_source(bench, room=20.5, outside=20.5)
    await ac(bench).set_temperature(target_temp_low=19.0, target_temp_high=22.0)
    await ac(bench).set_hvac_mode("heat_cool")
    assert not resting(bench)
    assert heater.hvac_mode == "heat"


@spec("ENT-WANT-5", "ENT-PHASE-2", "ENT-PHASE-8")
async def test_ent_want_5_a_change_of_the_outside_is_a_check(bench: Bench) -> None:
    heater, aircon, _, outside = await bi_source(bench, outside=20.0)
    await ac(bench).set_hvac_mode("heat_cool")
    assert phase(bench) == "heat"
    clear(heater, aircon)
    await outside.set(21.5)
    assert resting(bench)
    assert heater.modes_asked() == ["off"]
    await outside.set(23.0)
    assert not resting(bench)
    assert phase(bench) == "cool"
    assert aircon.modes_asked() == ["cool"]
    clear(heater, aircon)
    await outside.set(21.8)
    assert resting(bench)
    assert phase(bench) == "cool"
    assert aircon.modes_asked() == ["off"]
    assert heater.calls == []


@spec("ENT-WANT-6", "ENT-WANT-5")
async def test_ent_want_6_rest_kept_in_the_kept_bands(bench: Bench) -> None:
    heater, aircon, _, outside = await at_rest(bench)
    for value in (20.8, 22.2):
        await outside.set(value)
        assert resting(bench)
    assert heater.calls == []
    assert aircon.calls == []


@spec("ENT-WANT-6", "ENT-OUT-4")
async def test_ent_want_6_rest_kept_only_while_the_outside_is_usable(
    bench: Bench,
) -> None:
    heater, _, _, outside = await at_rest(bench)
    await outside.set("unavailable")
    assert not resting(bench)
    assert phase(bench) == "heat"
    assert heater.modes_asked() == ["heat"]
    await outside.set(21.5)
    assert resting(bench)


@spec("ENT-WANT-4", "ENT-WANT-5")
async def test_ent_want_4_the_room_past_a_threshold_wins(bench: Bench) -> None:
    _, aircon, room, _ = await at_rest(bench)
    await room.set(24.0)
    assert not resting(bench)
    assert phase(bench) == "cool"
    assert aircon.modes_asked() == ["cool"]


# --- ENT-PHASE-9: forcing at rest ---------------------------------------------------------------------


@spec("ENT-PHASE-9")
async def test_ent_phase_9_a_request_for_heat_cool_makes_p_run(bench: Bench) -> None:
    heater, aircon, _, outside = await at_rest(bench)
    await ac(bench).set_hvac_mode("heat_cool")
    assert not resting(bench)
    assert phase(bench) == "heat"
    assert heater.modes_asked() == ["heat"]
    await outside.set(21.8)  # still in the rest zone: forced
    assert not resting(bench)
    assert aircon.calls == []


@spec("ENT-PHASE-9", "ENT-WANT-4", "ENT-WANT-5", "ENT-OUT-4")
@pytest.mark.parametrize(
    ("sensor", "value", "back"),
    [
        pytest.param(ROOM, 19.0, 21.5, id="the room passes a threshold"),
        pytest.param(OUTSIDE, 23.0, 21.5, id="the outside answers cool"),
        pytest.param(OUTSIDE, "unavailable", 21.5, id="the outside not usable"),
    ],
)
async def test_ent_phase_9_the_forcing_ends(
    bench: Bench, sensor: str, value: Any, back: float
) -> None:
    """Forced; then the end; back in the rest zone, both sources rest again."""
    await at_rest(bench)
    await ac(bench).set_hvac_mode("heat_cool")
    await bench.sensors[sensor].set(value)
    assert not resting(bench)
    await bench.sensors[sensor].set(back)
    assert resting(bench)


@spec("ENT-PHASE-9", "ENT-TYPE-7")
async def test_ent_phase_9_a_restart_keeps_the_forcing(bench: Bench) -> None:
    heater, _, _, _ = await at_rest(bench)
    await ac(bench).set_hvac_mode("heat_cool")
    await bench.restart()
    assert ac(bench).state == "heat_cool"
    assert not resting(bench)
    assert heater.hvac_mode == "heat"


@spec("ENT-PHASE-9", "ENT-TYPE-7")
async def test_ent_phase_9_the_forcing_ends_when_the_stored_mode_changes(
    bench: Bench,
) -> None:
    await at_rest(bench)
    await ac(bench).set_hvac_mode("heat_cool")
    await ac(bench).set_hvac_mode("off")
    await ac(bench).set_hvac_mode("heat_cool")
    assert resting(bench)


@spec("ENT-PHASE-9", "ENT-TYPE-5")
async def test_ent_phase_9_a_phase_source_turned_on_is_a_takeover(
    bench: Bench,
) -> None:
    """The heater turned on from its remote at rest: the entity goes to heat."""
    heater, _, _, _ = await at_rest(bench)
    await heater.set(hvac_mode="heat")
    assert ac(bench).state == "heat"
    assert phase(bench) is None
    assert heater.hvac_mode == "heat"
