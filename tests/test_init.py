"""Tests for the Dutch school holidays integration setup."""

from datetime import timedelta
from unittest.mock import AsyncMock

from aiodutch_school_holidays import SchoolHolidaysConnectionError
from freezegun.api import FrozenDateTimeFactory
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import STATE_ON, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
import pytest
from pytest_homeassistant.common import MockConfigEntry, async_fire_time_changed

from . import setup_integration

ENTITY_ID = "calendar.school_holidays_midden"

pytestmark = pytest.mark.freeze_time("2026-12-21 12:00:00+00:00")


@pytest.mark.usefixtures("mock_school_holidays_client")
async def test_setup_and_unload(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Test setting up and unloading the integration."""
    await setup_integration(hass, mock_config_entry)
    assert mock_config_entry.state is ConfigEntryState.LOADED

    await hass.config_entries.async_unload(mock_config_entry.entry_id)
    assert mock_config_entry.state is ConfigEntryState.NOT_LOADED


async def test_setup_retry(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_school_holidays_client: AsyncMock,
) -> None:
    """Test that setup retries when the API cannot be reached."""
    mock_school_holidays_client.get_school_holidays.side_effect = (
        SchoolHolidaysConnectionError
    )
    await setup_integration(hass, mock_config_entry)
    assert mock_config_entry.state is ConfigEntryState.SETUP_RETRY


async def test_unavailable_when_offline(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    mock_school_holidays_client: AsyncMock,
    freezer: FrozenDateTimeFactory,
) -> None:
    """Test that the calendar is unavailable while the API is offline."""
    await setup_integration(hass, mock_config_entry)
    assert hass.states.get(ENTITY_ID).state == STATE_ON

    mock_school_holidays_client.get_school_holidays.side_effect = (
        SchoolHolidaysConnectionError
    )
    freezer.tick(timedelta(days=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(ENTITY_ID).state == STATE_UNAVAILABLE

    mock_school_holidays_client.get_school_holidays.side_effect = None
    freezer.tick(timedelta(days=1))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(ENTITY_ID).state == STATE_ON
