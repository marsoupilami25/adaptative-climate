"""Humidity of the AC entity (ENT-HUM-1 to ENT-HUM-14, ARCHITECTURE ARCH-16).

The reference humidity, and the one target humidity the entity keeps for
all its modes. The feature, the range and the step come from ACcam
(ENT-HUM-5 to ENT-HUM-7).
"""

import math
from typing import TYPE_CHECKING, Any

from ...model.values import HUMIDITY, clamp, clean, round_to_step

if TYPE_CHECKING:
    from ..entity import ACEntity

EPSILON = 1e-6


def reference(entity: ACEntity) -> float | None:
    """The reference humidity (ENT-HUM-1 to ENT-HUM-3)."""
    value = entity.sensor_humidity()
    if value is not None:
        return value
    chosen = entity.entry.humidity_reference
    if chosen is not None:
        source = entity.sources.get(chosen)
        return source.humidity if source is not None else None
    # The mean of the source entities, each one once (entity.sources is keyed by entity)
    values = [
        h for source in entity.sources.values() if (h := source.humidity) is not None
    ]
    return clean(sum(values) / len(values)) if values else None


def _nearest_down(value: float, step: float) -> float:
    """To the nearest step, down when exactly between two (ENT-HUM-13)."""
    return clean(math.ceil(value / step - 0.5 - 1e-9) * step)


def _fit(entity: ACEntity, value: float, nearest: Any = round_to_step) -> float:
    """On the step of the entity, within its range (rounded toward the inside)."""
    cam = entity.cam
    step = cam.humidity_step()
    low, high = cam.humidity_range()
    value = nearest(value, step)
    if value < low - EPSILON:
        value = round_to_step(low, step, 1)
    if value > high + EPSILON:
        value = round_to_step(high, step, -1)
    return clean(value)


def check(entity: ACEntity, value: Any) -> bool:
    """ENT-HUM-9: a value within the range shown."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        # Safety net (not reached): Home Assistant gives set_humidity an integer
        return False
    low, high = entity.cam.humidity_range()
    return low - EPSILON <= value <= high + EPSILON


def user_set(entity: ACEntity, value: float) -> None:
    """ENT-HUM-9: rounded to the step of the entity, and kept."""
    entity.stored.humidity = _fit(entity, float(value))
    entity.save()


def takeover(entity: ACEntity, value: float) -> None:
    """ENT-HUM-11: kept as it is, on the step of the entity, even outside the range."""
    entity.stored.humidity = round_to_step(value, entity.cam.humidity_step())
    entity.save()


def bring_in_line(entity: ACEntity) -> None:
    """ENT-HUM-12: on the step of the entity, within its range."""
    if entity.stored.humidity is not None and entity.cam.has_humidity():
        entity.stored.humidity = _fit(entity, entity.stored.humidity)
        entity.save()


def first_value(entity: ACEntity) -> bool:
    """ENT-HUM-13: when none is stored, taken from the sources. True when taken."""
    if entity.stored.humidity is not None or not entity.cam.has_humidity():
        return False
    value = None
    for (
        source
    ) in entity.entry.sources:  # in mode order of the first mode each one serves
        if not entity.source_state(source.entity_id).available:
            continue
        shown = entity.sources[source.entity_id].settings.get(HUMIDITY)
        if shown is not None:
            value = shown
            break
    if value is None:
        low, high = entity.cam.humidity_range()
        value = (low + high) / 2
    entity.stored.humidity = _fit(entity, value, _nearest_down)
    entity.save()
    return True


def send_values(entity: ACEntity, source_id: str) -> dict[str, float]:
    """ENT-HUM-10: in the range of the source, on its step, toward the inside."""
    caps = entity.cam.humidity_caps(source_id)
    value = entity.stored.humidity
    if caps is None or value is None:
        return {}
    step = caps.step
    value = round_to_step(clamp(value, caps.low, caps.high), step)
    if value < caps.low - EPSILON:
        value = round_to_step(caps.low, step, 1)
    if value > caps.high + EPSILON:
        value = round_to_step(caps.high, step, -1)
    return {HUMIDITY: clean(value)}


def shown(entity: ACEntity) -> float | None:
    """ENT-HUM-14: the target humidity as kept, while the entity declares the feature."""
    return entity.stored.humidity if entity.cam.has_humidity() else None
