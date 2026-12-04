"""Config and options flow for Advent."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_EVENING_EVENT,
    CONF_EXTENSION_DAYS,
    CONF_EXTENSION_MODE,
    CONF_MORNING_EVENT,
    CONF_OFF_OFFSET,
    CONF_ON_OFFSET,
    DEFAULT_EVENING_EVENT,
    DEFAULT_EXTENSION_DAYS,
    DEFAULT_EXTENSION_MODE,
    DEFAULT_MORNING_EVENT,
    DEFAULT_OFFSET,
    DOMAIN,
    EVENING_EVENTS,
    EXTENSION_MODES,
    MAX_EXTENSION,
    MAX_OFFSET,
    MORNING_EVENTS,
)


def _offset_selector() -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=-MAX_OFFSET,
            max=MAX_OFFSET,
            step=1,
            mode=selector.NumberSelectorMode.BOX,
            unit_of_measurement="min",
        )
    )


def _schema(defaults: dict[str, Any]) -> vol.Schema:
    return vol.Schema(
        {
            vol.Required(
                CONF_EVENING_EVENT,
                default=defaults.get(CONF_EVENING_EVENT, DEFAULT_EVENING_EVENT),
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=EVENING_EVENTS,
                    translation_key=CONF_EVENING_EVENT,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(
                CONF_MORNING_EVENT,
                default=defaults.get(CONF_MORNING_EVENT, DEFAULT_MORNING_EVENT),
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=MORNING_EVENTS,
                    translation_key=CONF_MORNING_EVENT,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(
                CONF_EXTENSION_MODE,
                default=defaults.get(CONF_EXTENSION_MODE, DEFAULT_EXTENSION_MODE),
            ): selector.SelectSelector(
                selector.SelectSelectorConfig(
                    options=EXTENSION_MODES,
                    translation_key=CONF_EXTENSION_MODE,
                    mode=selector.SelectSelectorMode.DROPDOWN,
                )
            ),
            vol.Required(
                CONF_EXTENSION_DAYS,
                default=defaults.get(CONF_EXTENSION_DAYS, DEFAULT_EXTENSION_DAYS),
            ): selector.NumberSelector(
                selector.NumberSelectorConfig(
                    min=0,
                    max=MAX_EXTENSION,
                    step=1,
                    mode=selector.NumberSelectorMode.BOX,
                    unit_of_measurement="d",
                )
            ),
            vol.Required(
                CONF_ON_OFFSET, default=defaults.get(CONF_ON_OFFSET, DEFAULT_OFFSET)
            ): _offset_selector(),
            vol.Required(
                CONF_OFF_OFFSET, default=defaults.get(CONF_OFF_OFFSET, DEFAULT_OFFSET)
            ): _offset_selector(),
        }
    )


def _clean(user_input: dict[str, Any]) -> dict[str, Any]:
    return {
        **user_input,
        CONF_EXTENSION_DAYS: int(user_input[CONF_EXTENSION_DAYS]),
        CONF_ON_OFFSET: int(user_input[CONF_ON_OFFSET]),
        CONF_OFF_OFFSET: int(user_input[CONF_OFF_OFFSET]),
    }


class AdventConfigFlow(ConfigFlow, domain=DOMAIN):
    """Single-instance config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured(reload_on_update=False)

        if user_input is not None:
            return self.async_create_entry(
                title="Advent", data={}, options=_clean(user_input)
            )
        return self.async_show_form(step_id="user", data_schema=_schema({}))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry) -> AdventOptionsFlow:
        return AdventOptionsFlow()


class AdventOptionsFlow(OptionsFlow):
    """Change sun events and offsets later."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=_clean(user_input))
        current = {**self.config_entry.data, **self.config_entry.options}
        return self.async_show_form(step_id="init", data_schema=_schema(current))
