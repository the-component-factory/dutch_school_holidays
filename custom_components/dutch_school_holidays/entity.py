"""Base entity for the Dutch school holidays integration."""

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SchoolHolidaysCoordinator


class SchoolHolidaysEntity(CoordinatorEntity[SchoolHolidaysCoordinator]):
    """Base class for Dutch school holidays entities."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SchoolHolidaysCoordinator) -> None:
        """Initialize the entity."""
        super().__init__(coordinator)
        region = coordinator.region.value
        self._attr_unique_id = region
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, region)},
            entry_type=DeviceEntryType.SERVICE,
            manufacturer="Rijksoverheid",
            translation_key="region",
            translation_placeholders={"region": coordinator.config_entry.title},
        )
