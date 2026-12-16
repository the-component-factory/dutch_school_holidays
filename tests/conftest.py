"""Fixtures for the Dutch school holidays integration tests."""

from collections.abc import Generator
from datetime import date
from unittest.mock import AsyncMock, patch

from aiodutch_school_holidays import SchoolHoliday
import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.dutch_school_holidays.const import CONF_REGION, DOMAIN


@pytest.fixture
def mock_setup_entry() -> Generator[AsyncMock]:
    """Override async_setup_entry."""
    with patch(
        "custom_components.dutch_school_holidays.async_setup_entry",
        return_value=True,
    ) as mock_setup:
        yield mock_setup


@pytest.fixture
def holidays() -> list[SchoolHoliday]:
    """Return the school holidays of region midden."""
    return [
        SchoolHoliday(
            name="Herfstvakantie",
            school_year="2026-2027",
            start=date(2026, 10, 17),
            end=date(2026, 10, 25),
            compulsory=False,
            nationwide=False,
        ),
        SchoolHoliday(
            name="Kerstvakantie",
            school_year="2026-2027",
            start=date(2026, 12, 19),
            end=date(2027, 1, 3),
            compulsory=True,
            nationwide=True,
        ),
        SchoolHoliday(
            name="Voorjaarsvakantie",
            school_year="2026-2027",
            start=date(2027, 2, 20),
            end=date(2027, 2, 28),
            compulsory=False,
            nationwide=False,
        ),
    ]


@pytest.fixture
def mock_school_holidays_client(
    holidays: list[SchoolHoliday],
) -> Generator[AsyncMock]:
    """Mock the school holidays client."""
    with patch(
        "custom_components.dutch_school_holidays.SchoolHolidaysClient", autospec=True
    ) as mock_client:
        client = mock_client.return_value
        client.get_school_holidays.return_value = holidays
        yield client


@pytest.fixture
def mock_config_entry() -> MockConfigEntry:
    """Return a config entry for region midden."""
    return MockConfigEntry(
        domain=DOMAIN,
        title="Midden",
        unique_id="midden",
        data={CONF_REGION: "midden"},
    )
