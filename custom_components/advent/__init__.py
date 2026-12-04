"""The Advent integration."""

from __future__ import annotations

from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_change

from .const import PLATFORMS
from .coordinator import AdventConfigEntry, AdventCoordinator


async def async_setup_entry(hass: HomeAssistant, entry: AdventConfigEntry) -> bool:
    """Set up Advent from a config entry."""
    coordinator = AdventCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    # refresh on every full minute so countdowns stay accurate
    entry.async_on_unload(
        async_track_time_change(hass, coordinator.async_tick, second=0)
    )
    entry.async_on_unload(entry.add_update_listener(_async_update_listener))

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def _async_update_listener(hass: HomeAssistant, entry: AdventConfigEntry) -> None:
    """Options changed (options flow or number entity) -> recompute."""
    await entry.runtime_data.async_refresh()


async def async_unload_entry(hass: HomeAssistant, entry: AdventConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
