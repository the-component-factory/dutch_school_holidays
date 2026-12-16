"""Calendar platform for the Dutch school holidays integration."""

from datetime import datetime, timedelta

from aiodutch_school_holidays import SchoolHoliday
from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import SchoolHolidaysConfigEntry
from .entity import SchoolHolidaysEntity

# The coordinator does all updates.
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SchoolHolidaysConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the school holidays calendar."""
    async_add_entities([SchoolHolidaysCalendar(entry.runtime_data)])


def _event(holiday: SchoolHoliday) -> CalendarEvent:
    return CalendarEvent(
        start=holiday.start,
        # The end of an all-day event is the day after the last day.
        end=holiday.end + timedelta(days=1),
        summary=holiday.name,
        uid=f"{holiday.school_year}_{holiday.name}",
    )


class SchoolHolidaysCalendar(SchoolHolidaysEntity, CalendarEntity):
    """The school holidays of a region."""

    _attr_name = None
    _attr_translation_key = "school_holidays"

    @property
    def event(self) -> CalendarEvent | None:
        """Return the current or next school holiday."""
        today = dt_util.now().date()
        return next(
            (
                _event(holiday)
                for holiday in self.coordinator.data
                if holiday.end >= today
            ),
            None,
        )

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Return the school holidays in a time range."""
        events = [_event(holiday) for holiday in self.coordinator.data]
        return [
            event
            for event in events
            if event.end_datetime_local > start_date
            and event.start_datetime_local < end_date
        ]
