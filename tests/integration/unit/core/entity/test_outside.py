"""The outside temperature of the core (ENT-OUT-2, ENT-OUT-3): the forecast points, the control."""

from datetime import UTC, datetime

import pytest

from custom_components.adaptative_climate.core.entity.acsem.outside import (
    _interpolate,
    _parse,
)
from custom_components.adaptative_climate.core.model.events import (
    O_FORECAST,
    U_SET_OUTSIDE_CONTROL,
    Event,
)
from tests.integration.unit.core.kit import Core, climate

HEATER = "climate.heater"
WEATHER = "weather.home"
NINE = datetime(2026, 1, 15, 9, 0, tzinfo=UTC)
TEN = datetime(2026, 1, 15, 10, 0, tzinfo=UTC)


# --- _parse ------------------------------------------------------------------------------------


def test_parse_keeps_the_valid_points_sorted() -> None:
    points = _parse(
        [
            ("2026-01-15T10:00:00+00:00", 16),
            ("2026-01-15T09:00:00+00:00", 12.5),
        ]
    )
    assert points == [(NINE, 12.5), (TEN, 16.0)]


@pytest.mark.parametrize(
    "point",
    [
        pytest.param(("2026-01-15T09:00:00+00:00", None), id="no temperature"),
        pytest.param(("2026-01-15T09:00:00+00:00", "warm"), id="not a number"),
        pytest.param(("tomorrow", 12.0), id="not a time"),
        pytest.param((None, 12.0), id="no time"),
    ],
)
def test_parse_leaves_an_invalid_point_out(point: tuple[object, object]) -> None:
    assert _parse([point, ("2026-01-15T10:00:00+00:00", 16.0)]) == [(TEN, 16.0)]


def test_parse_reads_a_time_without_zone_as_utc() -> None:
    assert _parse([("2026-01-15T09:00:00", 12.0)]) == [(NINE, 12.0)]


def test_parse_of_no_forecast() -> None:
    assert _parse(None) == []


# --- _interpolate --------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("minute", "expected"),
    [
        pytest.param(0, 12.0, id="on the first point"),
        pytest.param(30, 14.0, id="between"),
        pytest.param(60, 16.0, id="on the last point"),
    ],
)
def test_interpolate_between_two_points(minute: int, expected: float) -> None:
    at = NINE.replace(minute=minute) if minute < 60 else TEN
    assert _interpolate([(NINE, 12.0), (TEN, 16.0)], at) == expected


def test_interpolate_two_points_at_the_same_time() -> None:
    assert _interpolate([(NINE, 12.0), (NINE, 13.0)], NINE) == 12.0


@pytest.mark.parametrize(
    "points",
    [
        pytest.param([], id="no point"),
        pytest.param([(NINE, 12.0)], id="one point"),
        pytest.param([(TEN, 16.0), (TEN.replace(hour=11), 18.0)], id="all after"),
    ],
)
def test_interpolate_without_a_point_on_each_side(
    points: list[tuple[datetime, float]],
) -> None:
    assert _interpolate(points, NINE) is None


# --- In the entity --------------------------------------------------------------------------------


def weather_core(forecast: float = 2.0) -> Core:
    core = Core(
        {
            "heat_entity": HEATER,
            "outside_temperature_sensor": WEATHER,
            "outside_forecast": forecast,
        },
        snapshots={HEATER: climate("off", ["heat"])},
        outside=10.0,
    )
    core.start()
    return core


def test_the_forecast_received_is_read_ahead() -> None:
    core = weather_core()
    assert core.outside is not None and core.outside.asked == 1
    points = [
        (core.clock.at(1).isoformat(), 12.0),
        (core.clock.at(3).isoformat(), 16.0),
    ]
    core.stimulus((core.entity.actor_id, Event(O_FORECAST, "O", points)))
    assert core.entity.view().attributes["outside_temperature"] == 14.0
    core.advance(1800)
    assert core.outside.asked == 2


def test_the_outside_control_set_to_its_state_saves_nothing() -> None:
    core = weather_core()
    saved = list(core.store.saved)
    core.user(U_SET_OUTSIDE_CONTROL, True)
    assert core.store.saved == saved
    core.user(U_SET_OUTSIDE_CONTROL, False)
    assert core.entity.stored.outside_control is False
    assert len(core.store.saved) == len(saved) + 1
