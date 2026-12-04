"""Constants for the Advent integration."""

from homeassistant.const import Platform

DOMAIN = "advent"

CONF_EVENING_EVENT = "evening_event"
CONF_MORNING_EVENT = "morning_event"
CONF_ON_OFFSET = "on_offset"
CONF_OFF_OFFSET = "off_offset"
CONF_EXTENSION_MODE = "extension_mode"
CONF_EXTENSION_DAYS = "extension_days"

DEFAULT_EVENING_EVENT = "dusk"
DEFAULT_MORNING_EVENT = "dawn"
DEFAULT_OFFSET = 0

EVENING_EVENTS = ["dusk", "sunset"]
MORNING_EVENTS = ["dawn", "sunrise"]

MAX_OFFSET = 240  # minutes

EXT_NONE = "none"
EXT_THREE_KINGS = "three_kings"
EXT_CUSTOM = "custom"
EXTENSION_MODES = [EXT_NONE, EXT_THREE_KINGS, EXT_CUSTOM]
DEFAULT_EXTENSION_MODE = EXT_NONE
DEFAULT_EXTENSION_DAYS = 0
MAX_EXTENSION = 60  # days
THREE_KINGS_DAYS = 13  # Dec 24 -> Jan 6 (Three Kings is the last day)

PLATFORMS = [Platform.BINARY_SENSOR, Platform.NUMBER, Platform.SELECT, Platform.SENSOR]
