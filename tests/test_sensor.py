import pytest
from homeassistant.components.sensor import DOMAIN as SENSOR_DOMAIN
from homeassistant.const import STATE_UNKNOWN
from homeassistant.core import HomeAssistant
from pytest_homeassistant.common import MockConfigEntry

from .conftest import MAC, WINDOW_A, entity_id_for

WINDOW_ID = str(WINDOW_A["Id"])
WINDOW_A_NO_READINGS = {k: v for k, v in WINDOW_A.items() if k not in ("battery", "temp", "Rssi")}


@pytest.mark.parametrize(
    ("suffix", "name", "value", "unit", "device_class"),
    [
        ("battery", "Right Window 1 Battery", "57", "%", "battery"),
        ("temperature", "Right Window 1 Temperature", "17", "°C", "temperature"),
        ("rssi", "Right Window 1 Signal Strength", "67", "dBm", "signal_strength"),
    ],
    ids=["battery", "temperature", "rssi"],
)
async def test_window_sensors(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    suffix: str,
    name: str,
    value: str,
    unit: str,
    device_class: str,
) -> None:
    state = hass.states.get(entity_id_for(hass, SENSOR_DOMAIN, f"{WINDOW_ID}_{suffix}"))

    assert state.state == value
    assert state.attributes["friendly_name"] == name
    assert state.attributes["unit_of_measurement"] == unit
    assert state.attributes["device_class"] == device_class
    assert state.attributes["state_class"] == "measurement"


async def test_connected_shutters_sensor(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    state = hass.states.get(entity_id_for(hass, SENSOR_DOMAIN, f"hub_{MAC}_connected_shutters"))

    assert state.state == "2"
    assert state.attributes["friendly_name"] == "Norman Hub Connected Shutters"


@pytest.mark.parametrize("windows", [pytest.param([WINDOW_A_NO_READINGS], id="no-readings")])
@pytest.mark.parametrize("suffix", ["battery", "temperature", "rssi"])
async def test_window_sensor_unknown_when_hub_omits_field(
    hass: HomeAssistant, init_integration: MockConfigEntry, suffix: str
) -> None:
    state = hass.states.get(entity_id_for(hass, SENSOR_DOMAIN, f"{WINDOW_ID}_{suffix}"))

    assert state.state == STATE_UNKNOWN
