"""Tests for the Dutch school holidays config flow."""

from unittest.mock import AsyncMock

from aiodutch_school_holidays import (
    Region,
    SchoolHolidaysConnectionError,
    SchoolHolidaysError,
)
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
import pytest
from pytest_homeassistant.common import MockConfigEntry

from custom_components.dutch_school_holidays.const import CONF_REGION, DOMAIN


@pytest.mark.usefixtures("mock_setup_entry")
async def test_full_flow(
    hass: HomeAssistant, mock_school_holidays_client: AsyncMock
) -> None:
    """Test the full user flow."""
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {}

    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_REGION: "zuid"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Zuid"
    assert result["result"].unique_id == "zuid"
    assert result["data"] == {CONF_REGION: "zuid"}
    mock_school_holidays_client.get_school_holidays.assert_called_once_with(
        Region.SOUTH
    )


@pytest.mark.usefixtures("mock_setup_entry")
@pytest.mark.parametrize(
    ("exception", "error"),
    [
        (SchoolHolidaysConnectionError, "cannot_connect"),
        (SchoolHolidaysError, "unknown"),
    ],
)
async def test_flow_errors(
    hass: HomeAssistant,
    mock_school_holidays_client: AsyncMock,
    exception: type[Exception],
    error: str,
) -> None:
    """Test that the flow shows an error and recovers."""
    mock_school_holidays_client.get_school_holidays.side_effect = exception
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_REGION: "noord"}
    )
    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": error}

    mock_school_holidays_client.get_school_holidays.side_effect = None
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_REGION: "noord"}
    )
    assert result["type"] is FlowResultType.CREATE_ENTRY


@pytest.mark.usefixtures("mock_setup_entry", "mock_school_holidays_client")
async def test_already_configured(
    hass: HomeAssistant, mock_config_entry: MockConfigEntry
) -> None:
    """Test that a region can be added only once."""
    mock_config_entry.add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}
    )
    result = await hass.config_entries.flow.async_configure(
        result["flow_id"], {CONF_REGION: "midden"}
    )
    assert result["type"] is FlowResultType.ABORT
    assert result["reason"] == "already_configured"
