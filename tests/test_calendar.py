"""Tests for the Dutch school holidays calendar."""

from http import HTTPStatus

from homeassistant.const import STATE_OFF
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
import pytest
from pytest_homeassistant.common import MockConfigEntry, snapshot_platform
from pytest_homeassistant.typing import ClientSessionGenerator
from syrupy.assertion import SnapshotAssertion

from . import setup_integration

ENTITY_ID = "calendar.school_holidays_midden"


@pytest.mark.freeze_time("2026-12-16 12:00:00+00:00")
@pytest.mark.usefixtures("mock_school_holidays_client")
async def test_entities(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    entity_registry: er.EntityRegistry,
    snapshot: SnapshotAssertion,
) -> None:
    """Test the calendar entity. The next event is the Christmas holiday."""
    await setup_integration(hass, mock_config_entry)
    await snapshot_platform(hass, entity_registry, snapshot, mock_config_entry.entry_id)


@pytest.mark.freeze_time("2027-03-10 12:00:00+00:00")
@pytest.mark.usefixtures("mock_school_holidays_client")
async def test_no_next_holiday(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Test the calendar after the last published holiday."""
    await setup_integration(hass, mock_config_entry)
    state = hass.states.get(ENTITY_ID)
    assert state.state == STATE_OFF
    assert "message" not in state.attributes


@pytest.mark.usefixtures("mock_school_holidays_client")
async def test_get_events(
    hass: HomeAssistant,
    mock_config_entry: MockConfigEntry,
    hass_client: ClientSessionGenerator,
) -> None:
    """Test the holidays in a time range, including one that overlaps the start."""
    await setup_integration(hass, mock_config_entry)
    client = await hass_client()
    response = await client.get(
        f"/api/calendars/{ENTITY_ID}",
        params={
            "start": "2026-10-20T00:00:00+01:00",
            "end": "2027-01-01T00:00:00+01:00",
        },
    )
    assert response.status == HTTPStatus.OK
    events = await response.json()
    assert [
        (event["summary"], event["start"], event["end"], event["uid"])
        for event in events
    ] == [
        (
            "Herfstvakantie",
            {"date": "2026-10-17"},
            {"date": "2026-10-26"},
            "2026-2027_Herfstvakantie",
        ),
        (
            "Kerstvakantie",
            {"date": "2026-12-19"},
            {"date": "2027-01-04"},
            "2026-2027_Kerstvakantie",
        ),
    ]
