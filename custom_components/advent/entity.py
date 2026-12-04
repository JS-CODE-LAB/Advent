"""Base entity."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import AdventCoordinator


class AdventEntity(CoordinatorEntity[AdventCoordinator]):
    """Base class for Advent entities."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: AdventCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry_id = coordinator.config_entry.entry_id
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry_id)},
            name="Advent",
            manufacturer="Advent",
            entry_type=DeviceEntryType.SERVICE,
        )
