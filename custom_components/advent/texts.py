"""Localised text helpers (Czech / English)."""

from __future__ import annotations

from .calc import Countdown

_UNITS = {
    "cs": {
        "months": ("měsíc", "měsíce", "měsíců"),
        "days": ("den", "dny", "dní"),
        "hours": ("hodina", "hodiny", "hodin"),
        "minutes": ("minuta", "minuty", "minut"),
    },
    "en": {
        "months": ("month", "months"),
        "days": ("day", "days"),
        "hours": ("hour", "hours"),
        "minutes": ("minute", "minutes"),
    },
}

MESSAGES = {
    "cs": {
        "in_progress": "Advent právě probíhá",
        "all_lit": "Všechny svíčky už hoří",
    },
    "en": {
        "in_progress": "Advent is in progress",
        "all_lit": "All candles are lit",
    },
}


def normalize_lang(language: str | None) -> str:
    """Reduce HA language to a supported one."""
    return "cs" if (language or "").lower().startswith("cs") else "en"


def _plural(lang: str, n: int, forms: tuple[str, ...]) -> str:
    if lang == "cs":
        if n == 1:
            return forms[0]
        if 2 <= n <= 4:
            return forms[1]
        return forms[2]
    return forms[0] if n == 1 else forms[1]


def format_countdown(cd: Countdown, language: str | None) -> str:
    """Return e.g. '2 měsíce, 3 dny, 4 hodiny, 5 minut'."""
    lang = normalize_lang(language)
    parts = []
    for key in ("months", "days", "hours", "minutes"):
        value = getattr(cd, key)
        if value:
            parts.append(f"{value} {_plural(lang, value, _UNITS[lang][key])}")
    if not parts:
        return f"0 {_plural(lang, 0, _UNITS[lang]['minutes'])}"
    return ", ".join(parts)


def message(key: str, language: str | None) -> str:
    """Return a localised status message."""
    return MESSAGES[normalize_lang(language)][key]
