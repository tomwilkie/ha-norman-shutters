"""Shared fixtures. Tests run against a real Home Assistant via pytest-homeassistant."""

import asyncio
from collections.abc import Generator
from datetime import timedelta
from unittest.mock import MagicMock, create_autospec, patch

import pytest
from freezegun.api import FrozenDateTimeFactory
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from pynormanshutters import Client
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from custom_components.norman_shutters.const import CONF_HOST, CONF_MAC, DOMAIN

HOST = "192.168.1.100"
MAC = "AABBCCDDEEFF"

# Windows in the shape the hub's getWindowInfo returns them.
WINDOW_A = {
    "Id": 52280,
    "Name": "Right Window 1",
    "position": 37,
    "angle": 0,
    "battery": "57",
    "solar": 245,
    "Rssi": 67,
    "temp": 17,
}
WINDOW_B = {**WINDOW_A, "Id": 52281, "Name": "Left Window 1", "position": 100}


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations: None) -> None:
    """Load integrations from custom_components/."""


def window_info(*windows: dict) -> dict:
    """A getWindowInfo response listing the given windows."""
    return {"totalWindow": len(windows), "windows": [dict(w) for w in windows]}


@pytest.fixture
def windows() -> list[dict]:
    """The windows the hub reports at setup. Parametrize this to change them."""
    return [WINDOW_A, WINDOW_B]


@pytest.fixture
def mock_client(windows: list[dict]) -> MagicMock:
    """A pynormanshutters client reporting `windows`."""
    client = create_autospec(Client, instance=True)
    client.get_window_info.return_value = window_info(*windows)
    return client


@pytest.fixture
def mock_login(mock_client: MagicMock) -> Generator[MagicMock]:
    """Patch login() everywhere the integration imports it."""
    with (
        patch(
            "custom_components.norman_shutters.coordinator.login",
            autospec=True,
            return_value=mock_client,
        ) as login,
        patch("custom_components.norman_shutters.config_flow.login", new=login),
    ):
        yield login


@pytest.fixture
def slept() -> Generator[list[float]]:
    """Make the coordinator's retry back-off return at once, and list each delay.

    Home Assistant's own `asyncio.sleep(0)` calls, which only yield to the event loop,
    still yield and are left out of the list.
    """
    real_sleep = asyncio.sleep
    delays: list[float] = []

    async def _sleep(delay: float, result=None) -> None:
        if delay:
            delays.append(delay)
        await real_sleep(0)

    with patch("asyncio.sleep", autospec=True, side_effect=_sleep):
        yield delays


@pytest.fixture
def entry_data() -> dict:
    """The config entry's data. Parametrize this to set up a hub found without its MAC."""
    return {CONF_HOST: HOST, CONF_MAC: MAC}


@pytest.fixture
def config_entry(entry_data: dict) -> MockConfigEntry:
    return MockConfigEntry(
        domain=DOMAIN,
        title=f"Norman Hub ({HOST})",
        data=entry_data,
        unique_id=entry_data.get(CONF_MAC, HOST),
    )


@pytest.fixture
async def init_integration(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    mock_login: MagicMock,
    freezer: FrozenDateTimeFactory,
) -> MockConfigEntry:
    """Set up the integration with a mocked hub.

    Time is frozen first, so that the poll schedule doesn't jump when a test lets time pass.
    """
    config_entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(config_entry.entry_id)
    await hass.async_block_till_done()
    return config_entry


@pytest.fixture
def advance(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    """Let `seconds` pass, firing any timers that fall due."""

    async def _advance(seconds: float) -> None:
        freezer.tick(timedelta(seconds=seconds))
        async_fire_time_changed(hass)
        await hass.async_block_till_done(wait_background_tasks=True)

    return _advance


def entity_id_for(hass: HomeAssistant, platform: str, unique_id: str) -> str:
    """Look up an entity_id by its unique_id."""
    entity_id = er.async_get(hass).async_get_entity_id(platform, DOMAIN, unique_id)
    assert entity_id is not None, f"no {platform} entity with unique_id {unique_id}"
    return entity_id
