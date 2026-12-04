"""Number entities: lighting on/off offsets in minutes."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.const import EntityCategory, UnitOfTime
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import (
    CONF_EXTENSION_DAYS,
    CONF_EXTENSION_MODE,
    CONF_OFF_OFFSET,
    CONF_ON_OFFSET,
    EXT_CUSTOM,
    MAX_EXTENSION,
    MAX_OFFSET,
)
from .coordinator import AdventConfigEntry, AdventCoordinator
from .entity import AdventEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: AdventConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [
            AdventOffsetNumber(coordinator, "on_offset", CONF_ON_OFFSET, "mdi:timer-plus-outline"),
            AdventOffsetNumber(coordinator, "off_offset", CONF_OFF_OFFSET, "mdi:timer-minus-outline"),
            AdventExtensionNumber(coordinator),
        ]
    )


class AdventOffsetNumber(AdventEntity, NumberEntity):
    """Offset (minutes, +/-) applied to lighting switch-on / switch-off."""

    _attr_native_min_value = -MAX_OFFSET
    _attr_native_max_value = MAX_OFFSET
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = UnitOfTime.MINUTES
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        coordinator: AdventCoordinator,
        key: str,
        conf_key: str,
        icon: str,
    ) -> None:
        super().__init__(coordinator, key)
        self._attr_translation_key = key
        self._attr_icon = icon
        self._conf_key = conf_key

    @property
    def native_value(self) -> float:
        data = self.coordinator.data
        return data.on_offset if self._conf_key == CONF_ON_OFFSET else data.off_offset

    async def async_set_native_value(self, value: float) -> None:
        entry = self.coordinator.config_entry
        self.hass.config_entries.async_update_entry(
            entry, options={**entry.options, self._conf_key: int(value)}
        )


class AdventExtensionNumber(AdventEntity, NumberEntity):
    """Advent extension in days. Shows the effective value; setting it selects 'custom'."""

    _attr_translation_key = "extension_days"
    _attr_icon = "mdi:calendar-plus"
    _attr_native_min_value = 0
    _attr_native_max_value = MAX_EXTENSION
    _attr_native_step = 1
    _attr_mode = NumberMode.BOX
    _attr_native_unit_of_measurement = UnitOfTime.DAYS
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: AdventCoordinator) -> None:
        super().__init__(coordinator, "extension_days")

    @property
    def native_value(self) -> float:
        return self.coordinator.data.extension_days

    async def async_set_native_value(self, value: float) -> None:
        entry = self.coordinator.config_entry
        self.hass.config_entries.async_update_entry(
            entry,
            options={
                **entry.options,
                CONF_EXTENSION_MODE: EXT_CUSTOM,
                CONF_EXTENSION_DAYS: int(value),
            },
        )
