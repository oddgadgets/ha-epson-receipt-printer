"""Print the note or the picked to-do list from the device page."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_CONFIG_ENTRY_ID, CONF_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, SERVICE_PRINT_SHOPPING_LIST, SERVICE_PRINT_TEXT
from .entity import device_info
from .select import chosen_list


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([PrintNote(entry), PrintList(entry)])


class _PrintButton(ButtonEntity):
    _attr_has_entity_name = True

    def __init__(self, entry: ConfigEntry, key: str) -> None:
        self._entry = entry
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = device_info(entry)

    async def _print(self, action: str, data: dict) -> None:
        await self.hass.services.async_call(
            DOMAIN, action, {ATTR_CONFIG_ENTRY_ID: self._entry.entry_id, **data}, blocking=True
        )


class PrintNote(_PrintButton):
    def __init__(self, entry: ConfigEntry) -> None:
        super().__init__(entry, "print_note")

    async def async_press(self) -> None:
        if not (note := self._entry.runtime_data.note.strip()):
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_note")
        await self._print(SERVICE_PRINT_TEXT, {"text": note})


class PrintList(_PrintButton):
    def __init__(self, entry: ConfigEntry) -> None:
        super().__init__(entry, "print_list")

    async def async_press(self) -> None:
        if not (todo := chosen_list(self.hass, self._entry.runtime_data.todo)):
            raise ServiceValidationError(translation_domain=DOMAIN, translation_key="no_list")
        state = self.hass.states.get(todo)
        await self._print(SERVICE_PRINT_SHOPPING_LIST, {CONF_ENTITY_ID: todo, "store": state.name if state else "Shopping"})
