"""Read-only ventilation monitoring. Durations in minutes, humidity in g/m³."""

from statistics import median


def observe(
    stats,
    now,
    t,
    rh,
    ah,
    supply=None,
    outside=None,
    door=None,
    learn=True,
    outdoor_t=None,
):
    """Track excess moisture above the pre-event baseline, never infer fan failure."""
    s = stats.setdefault("ventilation", {})
    last = s.get("last", now)
    gap = now - last
    if not 0 <= gap <= 1200:
        for key in ("event", "points", "last_high", "since", "persistent"):
            s.pop(key, None)
        gap = 0
    s["last"] = now
    if s.get("last_high") and rh > 70:
        s["high_seconds"] = s.get("high_seconds", 0) + gap
    s["last_high"] = rh > 70
    s["peak"] = max(s.get("peak", rh), rh)
    points = s["points"] = [p for p in s.get("points", []) if now - 900 <= p[0] <= now]
    base = min((p[1] for p in points), default=ah)
    if not points or now - points[-1][0] >= 30:
        points.append([now, ah])
    event = s.get("event")
    if not event and ah >= base + 1.0:
        event = s["event"] = {
            "start": now,
            "base": base,
            "peak": ah,
            "temp": t,
            "door": door,
            "supply": supply,
            "outside": outside,
            "outdoor_t": outdoor_t,
            "limited": False,
            "usable": True,
        }
    records = s["records"] = [
        x for x in s.get("records", []) if 0 <= now - x["end"] <= 90 * 86400
    ][-100:]
    state = "elevated" if rh > 70 else "normal"
    out = {}
    if event:
        e = event
        e["peak"] = max(ah, e["peak"])
        elapsed = (now - e["start"]) / 60
        # The inlet may be an adjacent room. Outdoor readings alone cannot
        # establish that incoming air prevents drying.
        restricted = supply is not None and supply >= e["base"] + 0.3
        e["limited"] |= restricted
        for key, value, tolerance in (
            ("supply", supply, 1.5),
            ("outside", outside, 2.0),
            ("outdoor_t", outdoor_t, 5),
            ("door", door, 0),
        ):
            if not near(e[key], value, tolerance):
                e["usable"] = False
        if not learn:
            e["usable"] = False
        similar = (
            [
                x
                for x in records
                if x["usable"]
                and not x["limited"]
                and all(
                    near(x[k], e[k], delta)
                    for k, delta in (
                        ("base", 1.3),
                        ("temp", 3),
                        ("supply", 1.5),
                        ("outside", 2),
                        ("outdoor_t", 5),
                        ("door", 0),
                    )
                )
                and abs((x["peak"] - x["base"]) - (e["peak"] - e["base"])) <= 1.5
            ]
            if e["usable"]
            else []
        )
        typical = median(x["minutes"] for x in similar) if len(similar) >= 5 else None
        out.update(
            minutes=round(elapsed, 1),
            base=round(e["base"], 2),
            typical=typical,
            comparable=len(similar),
        )
        if ah <= e["base"] + 0.3:
            e.setdefault("recovered", now)
        else:
            e.pop("recovered", None)
        if "recovered" in e and now - e["recovered"] >= 120:
            e.update(minutes=round((e["recovered"] - e["start"]) / 60, 1), end=now)
            records.append(s.pop("event"))
            del records[:-100]
            s["points"] = [[now, ah]]
            out = {}
            if rh > 70:
                state = "elevated"
        else:
            previous = next(
                (p[1] for p in points if p[0] >= max(now - 300, e["start"])), e["peak"]
            )
            delta = ah - previous
            state = (
                "falling"
                if delta <= -0.15 or "recovered" in e
                else "rising"
                if delta >= 0.15 or elapsed < 1
                else "elevated"
            )
            if restricted:
                state = "limited"
            elif rh > 70 and now - s.get("since", now) >= 7200:
                state = "high"
            elif (
                typical
                and elapsed > max(30, typical * 1.6)
                and not e["limited"]
                and "recovered" not in e
            ):
                recent = sorted(similar, key=lambda x: x["end"])[-2:]
                if any(x["minutes"] > 1.6 * typical for x in recent):
                    state = "slow"
            if elapsed >= 360:
                s.pop("event", None)
                s["points"] = [[now, ah]]
                s["persistent"] = rh > 70 and now - s.get("since", now) >= 7200
    if rh <= 70:
        s.pop("persistent", None)
    elif s.get("persistent") or (not event and s.get("since", now) <= now - 7200):
        state = "high"
    if rh > 70:
        s.setdefault("since", now)
    else:
        s.pop("since", None)
    times = [x["minutes"] for x in records]
    week = [[], []]
    for x in records:
        i = int((now - x["end"]) // 604800)
        if i in (0, 1):
            week[i].append(x["minutes"])
    return dict(
        out,
        state=state,
        peak=s["peak"],
        high_minutes=round(s.get("high_seconds", 0) / 60, 1),
        count=len(times),
        mean=sum(times) / len(times) if times else None,
        longest=max(times, default=None),
        weeks=[median(w) if w else None for w in week],
    )


def near(a, b, delta):
    return a is b if a is None or b is None else abs(a - b) <= delta
