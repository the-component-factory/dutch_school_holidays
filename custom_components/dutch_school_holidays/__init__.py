"""The Dutch school holidays integration."""

from aiodutch_school_holidays import SchoolHolidaysClient
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .coordinator import SchoolHolidaysConfigEntry, SchoolHolidaysCoordinator

PLATFORMS = [Platform.CALENDAR]


def create_client(hass: HomeAssistant) -> SchoolHolidaysClient:
    """Create a school holidays client."""
    return SchoolHolidaysClient(session=async_get_clientsession(hass))


async def async_setup_entry(
    hass: HomeAssistant, entry: SchoolHolidaysConfigEntry
) -> bool:
    """Set up the school holidays of a region from a config entry."""
    coordinator = SchoolHolidaysCoordinator(hass, entry, create_client(hass))
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(
    hass: HomeAssistant, entry: SchoolHolidaysConfigEntry
) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
