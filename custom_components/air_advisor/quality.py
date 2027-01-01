"""Freshness per HA entity, based on reports, never on a change of value."""

from collections.abc import Mapping
from datetime import datetime
from math import ceil

from homeassistant.helpers.storage import Store

from . import DOMAIN


class Cadence:
    """Sparse daily histograms. Do not count restarts or long outages as intervals."""

    def __init__(self, hass):
        self.store = Store(hass, 1, "air_advisor.cadence")
        self.days = {}
        self.last = {}
        self.saved = 0

    async def load(self):
        self.days = await self.store.async_load() or {}

    def observe(self, eid, ts, now, record):
        day = int(now // 86400)
        prev = self.last.get(eid)
        rows = self.days.get(eid, {})
        if record and (prev is None or ts > prev):
            self.last[eid] = ts
            if prev is not None and 0 < ts - prev <= 21600:
                rows = self.days.setdefault(eid, {})
                bucket = rows.setdefault(str(day), {})
                interval = str(ceil((ts - prev) / 60))
                bucket[interval] = bucket.get(interval, 0) + 1
                for d in list(rows):
                    if int(d) <= day - 14:
                        del rows[d]
                if now - self.saved > 300:
                    self.saved = now
                    for name, history in list(self.days.items()):
                        for d in list(history):
                            if int(d) <= day - 14:
                                del history[d]
                        if not history:
                            self.days.pop(name, None)
                    self.store.async_delay_save(lambda: self.days, 1)
        bins = {}
        active = 0
        for d, row in rows.items():
            if day - 14 < int(d) <= day:
                active += 1
                for minutes, n in row.items():
                    bins[int(minutes)] = bins.get(int(minutes), 0) + n
        n = sum(bins.values())
        if active < 3 or n < 24:
            return None
        target = ceil(n * 0.95)
        for minutes in sorted(bins):
            target -= bins[minutes]
            if target <= 0:
                return minutes
        return None


def inspect(hass, c, entities, now, details, record=True):
    times = []
    errors = []
    for eid in dict.fromkeys(entities):
        if not eid:
            continue
        row = details.setdefault(eid, {})
        st = hass.states.get(eid)
        reported = getattr(st, "last_reported", None)
        try:
            ts = reported.timestamp() if isinstance(reported, datetime) else None
        except (ValueError, OverflowError, OSError):
            ts = None
        if (
            not st
            or not isinstance(getattr(st, "state", None), str)
            or st.state in ("unknown", "unavailable")
            or not isinstance(getattr(st, "attributes", None), Mapping)
        ):
            row["issue"] = "missing"
        elif ts is None or st.attributes.get("restored") or ts > now + 5:
            row["issue"] = "uncertain"
        else:
            age = max(0, (now - ts) / 60)
            times.append(ts)
            row.update(age=round(age, 1), reported=int(ts))
            cadence = hass.data.get(DOMAIN, {}).get("cadence")
            warn = c["warn"]
            if cadence and c["learn"]:
                normal = cadence.observe(eid, ts, now, record)
                if normal:
                    row["interval"] = normal
                    warn = min(c["strong"], max(warn, normal * 4))
            strong = (
                min(c["strong"], c["age"] * 2 / 3)
                if c["strong"] >= c["age"]
                else c["strong"]
            )
            warn = warn if warn <= strong else strong / 2
            row["warn_at"] = warn
            row["strong_at"] = strong
            if age >= 1440:
                row["issue"] = "lost"
            elif age >= c["age"]:
                row["issue"] = "stale"
            elif age >= strong:
                row["issue"] = "old"
            elif age >= warn:
                row["issue"] = "aging"
        if row.get("issue") in ("uncertain", "missing", "lost", "stale"):
            errors.append(row["issue"])
    if errors:
        raise ValueError(errors[0])
    if times and max(times) - min(times) > 60 * c["skew"]:
        for eid in entities:
            if eid and details[eid].get("reported") in (
                int(min(times)),
                int(max(times)),
            ):
                details[eid]["skew"] = round((max(times) - min(times)) / 60, 1)
        if c["strict"]:
            raise ValueError("skew")


def notes(details):
    return [
        eid + " · " + reason
        for eid, row in details.items()
        for reason in [row.get("issue"), "skew" if row.get("skew") else None]
        if reason
    ]
