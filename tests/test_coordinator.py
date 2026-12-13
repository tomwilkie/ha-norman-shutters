"""Polling the hub: the regular schedule, retries, and the follow-up polls after a command."""

from unittest.mock import MagicMock

import pytest
from homeassistant.components.cover import DOMAIN as COVER_DOMAIN
from homeassistant.components.cover import CoverState
from homeassistant.const import ATTR_ENTITY_ID, SERVICE_OPEN_COVER, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry

from custom_components.norman_shutters.const import CONF_SCAN_INTERVAL

from .conftest import MAC, WINDOW_A, entity_id_for, window_info

WINDOW_A_ID = str(WINDOW_A["Id"])
WINDOW_A_CLOSED = {**WINDOW_A, "position": 100}


def window_a_state(hass: HomeAssistant) -> str:
    return hass.states.get(entity_id_for(hass, COVER_DOMAIN, WINDOW_A_ID)).state


async def open_window_a(hass: HomeAssistant) -> None:
    await hass.services.async_call(
        COVER_DOMAIN,
        SERVICE_OPEN_COVER,
        {ATTR_ENTITY_ID: entity_id_for(hass, COVER_DOMAIN, WINDOW_A_ID)},
        blocking=True,
    )
    await hass.async_block_till_done()


async def test_polls_hub_every_scan_interval(
    hass: HomeAssistant, init_integration: MockConfigEntry, mock_client: MagicMock, advance
) -> None:
    mock_client.get_window_info.return_value = window_info(WINDOW_A_CLOSED)

    await advance(30)
    assert window_a_state(hass) == CoverState.OPEN

    await advance(30)
    assert window_a_state(hass) == CoverState.CLOSED


@pytest.mark.parametrize(
    ("responses", "logins", "sleeps"),
    [
        pytest.param([window_info(WINDOW_A_CLOSED)], 1, [], id="first-try"),
        pytest.param(
            [OSError("session expired"), window_info(WINDOW_A_CLOSED)],
            2,
            [1.0],
            id="error-then-ok",
        ),
        pytest.param(
            [window_info(), window_info(WINDOW_A_CLOSED)], 2, [1.0], id="empty-list-then-ok"
        ),
        pytest.param([{}, window_info(WINDOW_A_CLOSED)], 2, [1.0], id="no-windows-key-then-ok"),
        pytest.param(
            [OSError("not yet"), OSError("not yet"), window_info(WINDOW_A_CLOSED)],
            3,
            [1.0, 2.0],
            id="two-errors-then-ok",
        ),
    ],
)
async def test_poll_logs_in_again_and_retries_until_hub_answers(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_client: MagicMock,
    mock_login: MagicMock,
    slept: list[float],
    advance,
    responses: list,
    logins: int,
    sleeps: list,
) -> None:
    mock_client.get_window_info.side_effect = responses

    await advance(60)

    assert window_a_state(hass) == CoverState.CLOSED
    assert mock_login.call_count == logins
    assert slept == sleeps


async def test_poll_retries_when_logging_in_again_fails(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_client: MagicMock,
    mock_login: MagicMock,
    slept: list[float],
    advance,
) -> None:
    mock_login.side_effect = OSError("no route to host")
    mock_client.get_window_info.side_effect = [OSError("timeout"), window_info(WINDOW_A_CLOSED)]

    await advance(60)

    assert window_a_state(hass) == CoverState.CLOSED


async def test_hub_cover_unavailable_when_hub_silent_for_60s(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    mock_client: MagicMock,
    slept: list[float],
    advance,
) -> None:
    mock_client.get_window_info.side_effect = OSError("always fails")

    await advance(60)

    assert hass.states.get(entity_id_for(hass, COVER_DOMAIN, f"hub_{MAC}_cover")).state == (
        STATE_UNAVAILABLE
    )
    assert slept == [
        1.0,
        2.0,
        4.0,
        8.0,
        16.0,
        29.0,
    ]


async def test_new_scan_interval_applies_without_restart(
    hass: HomeAssistant, init_integration: MockConfigEntry, mock_client: MagicMock, advance
) -> None:
    hass.config_entries.async_update_entry(init_integration, options={CONF_SCAN_INTERVAL: 120})
    await hass.async_block_till_done()
    mock_client.get_window_info.return_value = window_info(WINDOW_A_CLOSED)

    await advance(60)
    assert window_a_state(hass) == CoverState.OPEN

    await advance(60)
    assert window_a_state(hass) == CoverState.CLOSED


async def test_command_polls_hub_at_once(
    hass: HomeAssistant, init_integration: MockConfigEntry, mock_client: MagicMock
) -> None:
    mock_client.get_window_info.return_value = window_info(WINDOW_A_CLOSED)

    await open_window_a(hass)

    assert window_a_state(hass) == CoverState.CLOSED


async def test_follow_up_polls_see_shutter_finish_moving(
    hass: HomeAssistant, init_integration: MockConfigEntry, mock_client: MagicMock, advance
) -> None:
    await open_window_a(hass)
    mock_client.get_window_info.return_value = window_info(WINDOW_A_CLOSED)

    await advance(14)

    assert window_a_state(hass) == CoverState.CLOSED


async def test_follow_up_polls_stop_before_scan_interval(
    hass: HomeAssistant, init_integration: MockConfigEntry, mock_client: MagicMock, advance
) -> None:
    await open_window_a(hass)
    await advance(10)
    await advance(10)
    await advance(10)
    mock_client.get_window_info.return_value = window_info(WINDOW_A_CLOSED)

    # The next doubling step would be at 62s; the next regular poll is 60s after the last.
    await advance(58)

    assert window_a_state(hass) == CoverState.OPEN


async def test_unload_stops_follow_up_polls(
    hass: HomeAssistant, init_integration: MockConfigEntry, mock_client: MagicMock, advance
) -> None:
    await open_window_a(hass)
    assert await hass.config_entries.async_unload(init_integration.entry_id)
    polls = mock_client.get_window_info.call_count

    await advance(60)

    assert mock_client.get_window_info.call_count == polls
