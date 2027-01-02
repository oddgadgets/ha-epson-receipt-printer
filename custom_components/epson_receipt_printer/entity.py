"""What the printer's entities share: one device, and what its page is set to print."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN


@dataclass
class QuickPrint:
    """The note and the to-do list the device page's buttons print."""

    note: str = ""
    todo: str | None = None


def device_info(entry: ConfigEntry) -> DeviceInfo:
    return DeviceInfo(
        identifiers={(DOMAIN, entry.entry_id)},
        name=entry.title,
        manufacturer="Epson",
        model="ESC/POS receipt printer",
        configuration_url=f"http://{entry.data[CONF_HOST]}",
    )
