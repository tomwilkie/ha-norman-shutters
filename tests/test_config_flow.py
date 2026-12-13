from ipaddress import IPv4Address
from unittest.mock import MagicMock

import pytest
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo
from pytest_homeassistant.common import MockConfigEntry

from custom_components.norman_shutters.const import (
    CONF_HOST,
    CONF_MAC,
    CONF_SCAN_INTERVAL,
    DOMAIN,
)


def make_discovery(name: str, host: str) -> ZeroconfServiceInfo:
    return ZeroconfServiceInfo(
        ip_address=IPv4Address(host),
        ip_addresses=[IPv4Address(host)],
        hostname=name.split(".")[0] + ".local.",
        name=name,
        port=80,
        type="_http._tcp.local.",
        properties={},
    )


async def _zeroconf(hass: HomeAssistant, name: str, host: str = "192.168.1.10"):
    return await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": config_entries.SOURCE_ZEROCONF},
        data=make_discovery(name, host),
    )


# ---------------------------------------------------------------------------
# Zeroconf discovery
# ---------------------------------------------------------------------------


async def test_zeroconf_shows_confirm_form(hass: HomeAssistant, mock_login: MagicMock) -> None:
    result = await _zeroconf(hass, "NORMANHUB_9DDAA3._http._tcp.local.")

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "zeroconf_confirm"
    assert result["description_placeholders"] == {"host": "192.168.1.10"}


@pytest.mark.parametrize(
    ("name", "data", "unique_id"),
    [
        pytest.param(
            "NORMANHUB_9DDAA3._http._tcp.local.",
            {CONF_HOST: "192.168.1.10", CONF_MAC: "805E4F9DDAA3"},
            "805E4F9DDAA3",
            id="mac-from-name",
        ),
        pytest.param(
            "NORMANHUB_ZZZZZZ._http._tcp.local.",
            {CONF_HOST: "192.168.1.10"},
            "192.168.1.10",
            id="suffix-not-hex",
        ),
    ],
)
async def test_zeroconf_confirm_creates_entry(
    hass: HomeAssistant, mock_login: MagicMock, name: str, data: dict, unique_id: str
) -> None:
    """Norman OUI + the 6-character service name suffix makes the full MAC, else the IP is used."""
    result = await _zeroconf(hass, name)
    result = await hass.config_entries.flow.async_configure(result["flow_id"], {})

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == data
    assert result["result"].unique_id == unique_id


async def test_zeroconf_already_configured_updates_host(hass: HomeAssistant) -> None:
    entry = MockConfigEntry(
        domain=DOMAIN,
        data={CONF_HOST: "192.168.1.5", CONF_MAC: "805E4F9DDAA3"},
        unique_id="805E4F9DDAA3",
    )
    entry.add_to_hass(hass)

    result = await _zeroconf(hass, "NORMANHUB_9DDAA3._http._tcp.local.", "192.168.1.10")

    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
    assert entry.data[CONF_HOST] == "192.168.1.10"


# ---------------------------------------------------------------------------
# Manual (user) setup
# ---------------------------------------------------------------------------


async def test_user_step_shows_form(hass: HomeAssistant) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"


async def test_user_step_connection_failure(hass: HomeAssistant, mock_login: MagicMock) -> None:
    mock_login.side_effect = OSError("cannot connect")
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: "192.168.1.100"}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}


async def test_user_step_success(hass: HomeAssistant, mock_login: MagicMock) -> None:
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_HOST: "192.168.1.100"}
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Norman Hub (192.168.1.100)"
    assert result["data"] == {CONF_HOST: "192.168.1.100"}
    mock_login.assert_called_with("192.168.1.100")


# ---------------------------------------------------------------------------
# Options flow
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("options", "default"),
    [
        pytest.param({}, 60, id="unset"),
        pytest.param({CONF_SCAN_INTERVAL: 180}, 180, id="set"),
    ],
)
async def test_options_flow_defaults_to_current_interval(
    hass: HomeAssistant, init_integration: MockConfigEntry, options: dict, default: int
) -> None:
    hass.config_entries.async_update_entry(init_integration, options=options)
    await hass.async_block_till_done()

    result = await hass.config_entries.options.async_init(init_integration.entry_id)

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "init"
    assert result["data_schema"]({}) == {CONF_SCAN_INTERVAL: default}


async def test_options_flow_saves_interval(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    result = await hass.config_entries.options.async_init(init_integration.entry_id)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {CONF_SCAN_INTERVAL: 120}
    )
    await hass.async_block_till_done()

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert init_integration.options == {CONF_SCAN_INTERVAL: 120}
