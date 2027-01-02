"""Which to-do list the Print list button prints."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_state_added_domain, async_track_state_removed_domain
from homeassistant.helpers.restore_state import RestoreEntity

from .entity import device_info


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([TodoSelect(entry)])


def todo_lists(hass: HomeAssistant) -> dict[str, str]:
    """Shown name -> entity id, for every to-do list."""
    names: dict[str, str] = {}
    for state in sorted(hass.states.async_all("todo"), key=lambda s: s.name.lower()):
        name = state.name
        if name in names:
            name = f"{name} ({state.entity_id})"
        names[name] = state.entity_id
    return names


def chosen_list(hass: HomeAssistant, picked: str | None) -> str | None:
    """The picked list while it exists; otherwise HA's own shopping list, or the only list."""
    lists = list(todo_lists(hass).values())
    if picked in lists:
        return picked
    if "todo.shopping_list" in lists:
        return "todo.shopping_list"
    return lists[0] if len(lists) == 1 else None


class TodoSelect(SelectEntity, RestoreEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "todo_list"

    def __init__(self, entry: ConfigEntry) -> None:
        self._quick = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_todo_list"
        self._attr_device_info = device_info(entry)

    @property
    def options(self) -> list[str]:
        return list(todo_lists(self.hass))

    @property
    def available(self) -> bool:
        return bool(self.options)

    @property
    def current_option(self) -> str | None:
        picked = chosen_list(self.hass, self._quick.todo)
        return next((name for name, entity in todo_lists(self.hass).items() if entity == picked), None)

    async def async_added_to_hass(self) -> None:
        if (last := await self.async_get_last_state()) and last.attributes.get("entity_id"):
            self._quick.todo = last.attributes["entity_id"]

        @callback
        def lists_changed(_event) -> None:
            self.async_write_ha_state()

        self.async_on_remove(async_track_state_added_domain(self.hass, "todo", lists_changed))
        self.async_on_remove(async_track_state_removed_domain(self.hass, "todo", lists_changed))

    @property
    def extra_state_attributes(self) -> dict:
        return {"entity_id": chosen_list(self.hass, self._quick.todo)}

    async def async_select_option(self, option: str) -> None:
        self._quick.todo = todo_lists(self.hass)[option]
        self.async_write_ha_state()
