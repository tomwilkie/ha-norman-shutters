from unittest.mock import MagicMock

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from pytest_homeassistant.common import MockConfigEntry

from custom_components.norman_shutters.const import CONF_HOST, CONF_MAC, DOMAIN

from .conftest import HOST, MAC, WINDOW_A


async def test_setup_and_unload(hass: HomeAssistant, init_integration: MockConfigEntry) -> None:
    assert init_integration.state is ConfigEntryState.LOADED

    assert await hass.config_entries.async_unload(init_integration.entry_id)
    await hass.async_block_till_done()
    assert init_integration.state is ConfigEntryState.NOT_LOADED


async def test_setup_retries_when_login_fails(
    hass: HomeAssistant, config_entry: MockConfigEntry, mock_login: MagicMock
) -> None:
    mock_login.side_effect = OSError("no route to host")
    config_entry.add_to_hass(hass)

    await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()

    assert config_entry.state is ConfigEntryState.SETUP_RETRY


@pytest.mark.parametrize(
    ("entry_data", "identifier", "connections"),
    [
        pytest.param(
            {CONF_HOST: HOST, CONF_MAC: MAC},
            f"hub_{MAC}",
            {(dr.CONNECTION_NETWORK_MAC, "aa:bb:cc:dd:ee:ff")},
            id="with-mac",
        ),
        pytest.param({CONF_HOST: HOST}, f"hub_{HOST}", set(), id="host-only"),
    ],
)
async def test_hub_device_registered(
    hass: HomeAssistant, init_integration: MockConfigEntry, identifier: str, connections: set
) -> None:
    registry = dr.async_get(hass)
    hub = registry.async_get_device_by_identifier((DOMAIN, identifier), init_integration.entry_id)

    assert hub.name == "Norman Hub"
    assert hub.manufacturer == "Norman"
    assert hub.connections == connections


async def test_window_devices_link_to_hub(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    registry = dr.async_get(hass)
    entry_id = init_integration.entry_id
    hub = registry.async_get_device_by_identifier((DOMAIN, f"hub_{MAC}"), entry_id)
    window = registry.async_get_device_by_identifier((DOMAIN, str(WINDOW_A["Id"])), entry_id)

    assert window.name == "Right Window 1"
    assert window.model == "PerfectTilt"
    assert window.via_device_id == hub.id
