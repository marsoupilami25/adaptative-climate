"""Interface module, no logic: platform setup -> ha/views (ARCHITECTURE ARCH-20)."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .ha.views.outside_switch import outside_switches


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """The outside control switch of the entry, when configured."""
    async_add_entities(outside_switches(entry.runtime_data))
