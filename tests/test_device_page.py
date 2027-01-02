"""Printing from the device page: a note, or a to-do list picked from a list."""
from __future__ import annotations

from unittest.mock import patch

import pytest
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.epson_receipt_printer.const import DOMAIN

BASE = "custom_components.epson_receipt_printer"


@pytest.fixture
async def entry(hass):
    entry = MockConfigEntry(domain=DOMAIN, unique_id="192.0.2.40:9100", title="Receipts",
                            data={"name": "Receipts", "host": "192.0.2.40", "port": 9100})
    entry.add_to_hass(hass)
    with patch(f"{BASE}.config_flow._can_connect", return_value=True):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()
    return entry


async def _press(hass, button):
    await hass.services.async_call("button", "press", {"entity_id": f"button.receipts_{button}"}, blocking=True)


async def test_the_typed_note_prints(hass, entry):
    with pytest.raises(ServiceValidationError):
        await _press(hass, "print_note")
    await hass.services.async_call("text", "set_value",
                                   {"entity_id": "text.receipts_note", "value": "Bins out tonight"}, blocking=True)
    with patch(f"{BASE}.print_text") as job:
        await _press(hass, "print_note")
    assert job.call_args.args[2] == "Bins out tonight"


async def test_the_list_picker_follows_the_lists_there_are(hass, entry):
    select = "select.receipts_list_to_print"
    assert hass.states.get(select).state == "unavailable"
    with pytest.raises(ServiceValidationError):
        await _press(hass, "print_list")

    hass.states.async_set("todo.groceries", "2", {"friendly_name": "Groceries"})
    hass.states.async_set("todo.hardware", "1", {"friendly_name": "Hardware"})
    await hass.async_block_till_done()
    assert hass.states.get(select).attributes["options"] == ["Groceries", "Hardware"]
    await hass.services.async_call("select", "select_option", {"entity_id": select, "option": "Hardware"},
                                   blocking=True)
    with patch(f"{BASE}._async_todo_items", return_value=["Screws"]), \
            patch(f"{BASE}.build_shopping_receipt", return_value=b"receipt") as job, patch(f"{BASE}.send_raw") as sent:
        await _press(hass, "print_list")
    assert job.call_args.args == ("Hardware", ["Screws"]) and sent.call_args.args[2] == b"receipt"
