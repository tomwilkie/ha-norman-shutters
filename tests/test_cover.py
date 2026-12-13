from unittest.mock import MagicMock

import pytest
from homeassistant.components.cover import DOMAIN as COVER_DOMAIN
from homeassistant.const import (
    ATTR_ENTITY_ID,
    SERVICE_CLOSE_COVER,
    SERVICE_OPEN_COVER,
    STATE_CLOSED,
    STATE_OPEN,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry

from .conftest import MAC, WINDOW_A, WINDOW_B, entity_id_for, window_info

WINDOW_A_ID = str(WINDOW_A["Id"])
HUB_COVER_UID = f"hub_{MAC}_cover"
WINDOW_A_NO_POSITION = {k: v for k, v in WINDOW_A.items() if k != "position"}


@pytest.mark.parametrize(
    ("windows", "expected"),
    [
        pytest.param([{**WINDOW_A, "position": 37}], STATE_OPEN, id="open"),
        pytest.param([{**WINDOW_A, "position": 99}], STATE_OPEN, id="nearly-closed"),
        pytest.param([{**WINDOW_A, "position": 100}], STATE_CLOSED, id="closed"),
        pytest.param([WINDOW_A_NO_POSITION], STATE_UNKNOWN, id="no-position"),
    ],
)
async def test_window_cover_state(
    hass: HomeAssistant, init_integration: MockConfigEntry, expected: str
) -> None:
    assert hass.states.get(entity_id_for(hass, COVER_DOMAIN, WINDOW_A_ID)).state == expected


@pytest.mark.parametrize(
    ("windows", "expected"),
    [
        pytest.param([WINDOW_A, WINDOW_B], STATE_OPEN, id="one-open"),
        pytest.param([{**WINDOW_A, "position": 100}, WINDOW_B], STATE_CLOSED, id="all-closed"),
        pytest.param([WINDOW_A_NO_POSITION, WINDOW_B], STATE_UNKNOWN, id="one-without-position"),
    ],
)
async def test_hub_cover_state(
    hass: HomeAssistant, init_integration: MockConfigEntry, expected: str
) -> None:
    assert hass.states.get(entity_id_for(hass, COVER_DOMAIN, HUB_COVER_UID)).state == expected


@pytest.mark.parametrize(
    ("unique_id", "name"),
    [
        pytest.param(WINDOW_A_ID, "Right Window 1", id="window"),
        pytest.param(HUB_COVER_UID, "Norman Hub All Shutters", id="hub"),
    ],
)
async def test_cover_is_a_named_shutter(
    hass: HomeAssistant, init_integration: MockConfigEntry, unique_id: str, name: str
) -> None:
    state = hass.states.get(entity_id_for(hass, COVER_DOMAIN, unique_id))

    assert state.attributes["friendly_name"] == name
    assert state.attributes["device_class"] == "shutter"


async def test_window_cover_unavailable_when_window_disappears(
    hass: HomeAssistant, init_integration: MockConfigEntry, mock_client: MagicMock, advance
) -> None:
    mock_client.get_window_info.return_value = window_info(WINDOW_B)

    await advance(60)

    assert hass.states.get(entity_id_for(hass, COVER_DOMAIN, WINDOW_A_ID)).state == (
        STATE_UNAVAILABLE
    )


@pytest.mark.parametrize(
    ("unique_id", "service", "method", "args"),
    [
        pytest.param(WINDOW_A_ID, SERVICE_OPEN_COVER, "open_window", (52280,), id="window-open"),
        pytest.param(WINDOW_A_ID, SERVICE_CLOSE_COVER, "close_window", (52280,), id="window-close"),
        pytest.param(HUB_COVER_UID, SERVICE_OPEN_COVER, "fullopen", (), id="hub-open"),
        pytest.param(HUB_COVER_UID, SERVICE_CLOSE_COVER, "fullclose", (), id="hub-close"),
    ],
)
async def test_cover_service_commands_hub(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_client: MagicMock,
    unique_id: str,
    service: str,
    method: str,
    args: tuple,
) -> None:
    await hass.services.async_call(
        COVER_DOMAIN,
        service,
        {ATTR_ENTITY_ID: entity_id_for(hass, COVER_DOMAIN, unique_id)},
        blocking=True,
    )

    getattr(mock_client, method).assert_called_once_with(*args)
