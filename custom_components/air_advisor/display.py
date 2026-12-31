"""Format user-facing readings without changing their stored value."""

from math import isfinite


def reading(hass, value):
    try:
        x = float(value)
    except (ValueError, TypeError):
        return "—"
    if not isfinite(x):
        return "—"
    result = f"{x:z.1f}"
    return result.replace(".", ",") if hass.config.language.startswith("de") else result
