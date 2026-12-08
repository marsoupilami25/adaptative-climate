"""The outside control switch (spec ENT-OUT-3, §2.1)."""

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.util import slugify

from ...core.model.events import U_SET_OUTSIDE_CONTROL, Event
from ..entry.host import EntryHost
from .climate_view import device_info


class OutsideSwitch(SwitchEntity):
    """`switch.<name>_outside_control`: its state is the outside control stored by the entity."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_translation_key = "outside_control"

    def __init__(self, host: EntryHost) -> None:
        """Initialize the outside control switch of the entry."""
        self._host = host
        self._attr_unique_id = f"{host.model.entry_id}_outside_control"
        self._attr_device_info = device_info(host)
        # Spec §2.1: the entity id does not follow the language of Home Assistant
        self.entity_id = f"switch.{slugify(host.model.name)}_outside_control"
        self._written: bool | None = None

    async def async_added_to_hass(self) -> None:
        """Registered as a view of the host."""
        self._host.views.append(self)

    async def async_will_remove_from_hass(self) -> None:
        """No longer a view."""
        if self in self._host.views:
            self._host.views.remove(self)

    def refresh(self) -> None:
        """Written after each stimulus, when it changed."""
        if self.is_on == self._written or self.hass is None:
            return
        self._written = self.is_on
        self.async_write_ha_state()

    @property
    def is_on(self) -> bool:
        """The outside control stored by the entity (ENT-OUT-3)."""
        return self._host.entity.stored.outside_control

    async def async_turn_on(self, **kwargs: Any) -> None:
        """U=>AC_set_outside_control(on)."""
        self._host.submit(
            self._host.entity.actor_id, Event(U_SET_OUTSIDE_CONTROL, "U", True)
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        """U=>AC_set_outside_control(off)."""
        self._host.submit(
            self._host.entity.actor_id, Event(U_SET_OUTSIDE_CONTROL, "U", False)
        )


def outside_switches(host: EntryHost) -> list[OutsideSwitch]:
    """The switch, only with outside_temperature_sensor and rest_management on (§2.1)."""
    return [OutsideSwitch(host)] if host.model.rest_enabled else []
