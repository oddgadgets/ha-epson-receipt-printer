"""A note to print from the device page."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .entity import device_info


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([NoteText(entry)])


class NoteText(TextEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "note"
    _attr_native_max = 255

    def __init__(self, entry: ConfigEntry) -> None:
        self._quick = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_note"
        self._attr_device_info = device_info(entry)

    @property
    def native_value(self) -> str:
        return self._quick.note

    async def async_added_to_hass(self) -> None:
        if (last := await self.async_get_last_state()) and last.state not in ("unknown", "unavailable"):
            self._quick.note = last.state

    async def async_set_value(self, value: str) -> None:
        self._quick.note = value
        self.async_write_ha_state()
