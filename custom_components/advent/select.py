"""Select entity: Advent extension preset."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import CONF_EXTENSION_MODE, EXTENSION_MODES
from .coordinator import AdventConfigEntry, AdventCoordinator
from .entity import AdventEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AdventConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    async_add_entities([AdventExtensionSelect(entry.runtime_data)])


class AdventExtensionSelect(AdventEntity, SelectEntity):
    """Preset: none / until Three Kings / custom number of days."""

    _attr_translation_key = "extension_mode"
    _attr_icon = "mdi:calendar-star"
    _attr_options = EXTENSION_MODES
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: AdventCoordinator) -> None:
        super().__init__(coordinator, "extension_mode")

    @property
    def current_option(self) -> str:
        return self.coordinator.data.extension_mode

    async def async_select_option(self, option: str) -> None:
        entry = self.coordinator.config_entry
        self.hass.config_entries.async_update_entry(
            entry, options={**entry.options, CONF_EXTENSION_MODE: option}
        )
