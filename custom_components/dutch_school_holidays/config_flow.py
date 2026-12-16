"""Config flow for the Dutch school holidays integration."""

from typing import Any

from aiodutch_school_holidays import (
    Region,
    SchoolHolidaysConnectionError,
    SchoolHolidaysError,
)
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.helpers.selector import (
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
)
import probatio

from . import create_client
from .const import CONF_REGION, DOMAIN, LOGGER

STEP_USER_DATA_SCHEMA = probatio.Schema(
    {
        probatio.Required(CONF_REGION): SelectSelector(
            SelectSelectorConfig(
                options=list(Region),
                mode=SelectSelectorMode.LIST,
                translation_key=CONF_REGION,
            )
        )
    }
)

REGIONS_URL = "https://www.rijksoverheid.nl/themas/onderwijs/schoolvakanties/regios-schoolvakantie"


class SchoolHolidaysConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for the Dutch school holidays."""

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the user step."""
        errors: dict[str, str] = {}
        if user_input is not None:
            region = Region(user_input[CONF_REGION])
            await self.async_set_unique_id(region.value)
            self._abort_if_unique_id_configured()
            try:
                await create_client(self.hass).get_school_holidays(region)
            except SchoolHolidaysConnectionError:
                errors["base"] = "cannot_connect"
            except SchoolHolidaysError:
                LOGGER.exception("Unexpected error")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title=region.capitalize(), data={CONF_REGION: region.value}
                )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(
                STEP_USER_DATA_SCHEMA, user_input
            ),
            errors=errors,
            description_placeholders={"regions_url": REGIONS_URL},
        )
