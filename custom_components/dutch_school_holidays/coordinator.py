"""Data update coordinator for the Dutch school holidays integration."""

from datetime import timedelta

from aiodutch_school_holidays import (
    Region,
    SchoolHoliday,
    SchoolHolidaysClient,
    SchoolHolidaysError,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import CONF_REGION, DOMAIN, LOGGER

type SchoolHolidaysConfigEntry = ConfigEntry[SchoolHolidaysCoordinator]


class SchoolHolidaysCoordinator(DataUpdateCoordinator[list[SchoolHoliday]]):
    """Fetch the school holidays of a region."""

    config_entry: SchoolHolidaysConfigEntry

    def __init__(
        self,
        hass: HomeAssistant,
        entry: SchoolHolidaysConfigEntry,
        client: SchoolHolidaysClient,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            LOGGER,
            config_entry=entry,
            name=DOMAIN,
            # The ministry publishes the dates years ahead and rarely changes
            # them, so once a day is enough.
            update_interval=timedelta(days=1),
        )
        self.client = client
        self.region = Region(entry.data[CONF_REGION])

    async def _async_update_data(self) -> list[SchoolHoliday]:
        try:
            return await self.client.get_school_holidays(self.region)
        except SchoolHolidaysError as err:
            raise UpdateFailed(
                translation_domain=DOMAIN, translation_key="update_failed"
            ) from err
