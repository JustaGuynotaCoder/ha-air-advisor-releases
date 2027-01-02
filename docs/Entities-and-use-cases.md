# Entities: what are they for?

[Deutsch](Entities-and-use-cases.de.md) · [Setup guide](Getting-started.md) · [Overview](../README.md)

Version 0.8.1. New entity IDs use `lueften_` after the domain. Check the actual IDs in Home Assistant.

Most rooms need only a handful of these entities. The rest are there because sometimes a simple recommendation isn't enough. You might be running a fan through a Home Assistant automation, for example, or the air coming into a room might come from different places.

If all you want to know is whether opening a window makes sense, use the card. If you want to do more with that information, the extra entities are available in Home Assistant. Most of them start out disabled, so you don't end up with dozens of sensors in every room. Go to **Settings → Devices & services → Stoßlüften → the room's device** to show and enable the ones you need.

Stoßlüften gives advice; it doesn't switch anything. The fan's maximum runtime, minimum pause and behaviour on failure belong in your own device control.

The tables use the English HA display names. The keys in brackets come from the code; HA assigns actual entity IDs for your rooms. What appears depends on the selected method and configured sensors. An unknown value is not zero or permission to switch something on.

## Dehumidification demand and supply air

Under **Devices and automations → Dehumidification demand**, select an existing input or enable calculation. The calculated binary sensor ends in `_dehumidification_demand`. At or above start it is on. At or below stop it is off. Between thresholds it remembers the previous state across restarts. A missing humidity reading gives unknown. Optionally import the old demand state once when enabling calculation. Without a previous state the middle range stays unknown until a threshold is reached.

Use 40% ≤ stop < start ≤ 70%. Both external thresholds must be valid readings in %. Otherwise both local values apply. For local thresholds, enable the optional `demand_start` and `demand_stop` number entities on the room device. Only comparison with hysteresis uses demand and stop for advice. There is no actuation.

The room status sensor exposes these attributes when assessing supply air.

| Attribute | Meaning |
| --- | --- |
| `active_source_id` | Matches `sources[].source_id`. Stable across renames. Null when switching is unknown. |
| `decision_valid` | The active assessment is usable. A separate comparison failure can still trigger `fault`. |
| `status`, `confirmed`, `stable` | Current advice, last confirmed state and positive confirmation. Brief airing and extraction also count as positive. |
| `air_confirmed` | True for continuously confirmed `air` with valid inputs. Timing restarts on a supply change. |
| `difference` | Room minus active supply absolute humidity in g/m³. Positive means drier supply air. |

For an eight-minute confirmation set the room’s positive delay to 8 minutes. Check `air_confirmed` without adding another delay. Check raw contacts, interlocks and the expected source as needed. Confirmation alone is insufficient to start a device. For a separate closing reminder, an automation can watch for a difference at or below 0.3 g/m³ for five continuous minutes with an open window. Reset on closing, invalid data, a source change or a return of the drying advantage.

## Room readings

Temperature, relative and absolute humidity are available for every room. Rooms with advice also have the last three readings in this table.

| Entity (key) | Why it's there |
| --- | --- |
| **Temperature** (`room_temperature`) | Measured room temperature in °C. Use it to see if airing is cooling the room too far. It has nothing to do with the radiator's setpoint. |
| **Relative humidity** (`room_relative`) | Room relative humidity in %. Useful for upper and lower humidity limits. Don't compare two rooms on RH alone: warming air lowers its RH without removing water. |
| **Absolute humidity** (`absolute`) | Water vapour in g/m³. This is what to look at if you want to know whether airing or dehumidifying helped. Stoßlüften calculates it from temperature and RH unless you've assigned an absolute humidity sensor. Also available for the outdoor reference. |
| **Ventilation advice** (`status`) | What Stoßlüften thinks you should do right now. See the raw states below. Its attributes contain the reasons, sources and readings. Use this entity when an automation needs to distinguish full ventilation from brief airing. |
| **Absolute humidity difference** (`difference`) | Room absolute humidity minus active supply-air absolute humidity, in g/m³. Positive means drier supply air; negative means it carries more moisture. Use it to judge whether a fan is likely to achieve enough drying. |
| **Supply air at room temperature** (`potential`) | What would the supply air's RH be at room temperature? This explains why cold outdoor air at 90% RH can dry a room. It doesn't predict the final room humidity. Above 100% means calculated supersaturation. |

## Supply air

These readings exist for each configured source in assessed rooms. For the primary source they're enabled by default in comparison mode; otherwise enable them if needed. Additional named-source readings are enabled by default.

| Entity (key) | Why it's there |
| --- | --- |
| **Supply temperature** (`source_temperature`) | Supply temperature in °C. Worth checking when you want to get moisture out without making the room too cold. The unlabelled reading follows the active source when source switching is configured. |
| **Absolute supply humidity** (`source_absolute`) | Supply absolute humidity in g/m³. Shows the actual moisture reading behind the drying assessment. |
| **Relative supply humidity** (`source_relative`) | Supply RH at its own temperature. Useful for checking the reading, not sufficient to decide which air is drier. |
| **Temperature difference** (`delta_temperature`) | Room temperature minus supply temperature in °C. Positive means colder supply air. Lets you judge heat loss or potential cooling separately from drying. |
| **Drier supply air** (`drier`) | On as soon as the absolute humidity difference, rounded to four decimal places, is positive. That's all it says. Stoßlüften's assessment, thresholds and limits decide whether that difference is worth airing for. |

## Advice and the reason behind it

Optional readings for assessed rooms. Dew point is also available for simple monitoring rooms and the outdoor reference.

| Entity (key) | Why it's there |
| --- | --- |
| **Confirmed advice** (`confirmed`) | The confirmed advice as a specific state. Useful when an automation is waiting for a particular recommendation. While the timer runs, the old category may still be shown; check the current advice too. |
| **Ventilation recommended** (`recommended`) | On for ventilate, brief airing or useful extraction, with no confirmation wait. Often enough for a dashboard or a reminder. |
| **Ventilation confirmed** (`stable`) | On when both the current and confirmed advice are positive. This lets you ignore brief fluctuations. Switching sources restarts confirmation; adverse advice or old readings used in the decision can clear it. Brief airing and extraction count as positive too. |
| **Air briefly** (`short_only`) | On for brief airing. Use it if your automation needs to keep the airing period short. Clears when Stoßlüften recommends closing the window. |
| **Reason** (`reason`) | Why Stoßlüften came to that decision: too dry, too cold, not enough drying advantage, fireplace activity, and so on. More useful in a notification than just a traffic-light colour. The raw value is a reason code. |
| **Active source** (`name`) | Which supply source Stoßlüften is currently using for the assessment. Useful if an automation needs to behave differently depending on where the air comes from. Configured assignments and contacts determine the active source. |
| **Best drying source** (`best`) | The available source with the largest positive moisture difference. Helps you choose an airing option, but does not switch sources. No value if none is drier. |
| **Dew point** (`dew`) | Dew point in °C. Compare it with the temperature of a known cold surface if you're interested in condensation. Without the surface temperature Stoßlüften can't assess that surface. Also available on an outdoor reference. |
| **Supply dew point** (`source_dew`) | Dew point of the active supply air. Useful for comparisons with the room, cold surfaces or other humidity readings. |

## Trends and times

Optional. Room trends are also available without ventilation advice. The opening time/duration require window contacts. A trend needs enough valid readings first; the first value isn't available immediately after setup.

| Entity (key) | Why it's there |
| --- | --- |
| **Temperature change** (`temp_rate`) | Temperature change over roughly ten minutes, expressed in °C/h. Shows whether the room is warming or cooling. Different from the configurable fireplace trend. |
| **Relative humidity change** (`rh_rate`) | Relative humidity change in percentage points per hour. Consider it alongside temperature; it doesn't measure the amount of water removed. |
| **Absolute humidity change** (`ah_rate`) | Absolute humidity change in g/m³ per hour. Shows, for example, whether the humidity is actually going down while a dehumidifier runs. Not litres of water in the tank. |
| **Start threshold** (`start`) | How much drying advantage the chosen method currently needs before advising ventilation. Only meaningful if the method calculates such a start threshold. In g/m³. |
| **Stop threshold** (`stop`) | Moisture difference in g/m³ above which an existing positive hysteresis decision can continue. A lower continuation threshold prevents cycling near the start boundary. Not a stop command. |
| **Advice since** (`since`) | When the current advice began. Lets you see how long Stoßlüften has been recommending ventilation. Not when the fan actually switched on. |
| **Last positive advice** (`last_positive`) | When Stoßlüften last recommended ventilation, brief airing or extraction. Useful if the room has gone a long time without a good opportunity. Not a record that anyone actually aired it. |
| **Airing duration** (`minutes`) | How many minutes a configured window has been observed open. Useful for reminders. Stoßlüften won't know how long it had already been open before a restart. |
| **Window observed open since** (`opened_at`) | When an opening was observed. Useful for notifications and history; after a restart this may not be the actual opening time. |

## CO₂, room limits and window contacts

Optional indicators for assessed rooms. CO₂ requires a sensor, window readings require actual room contacts, and Fireplace restriction requires fireplace mode.

| Entity (key) | Why it's there |
| --- | --- |
| **CO₂** (`co2`) | CO₂ in ppm, if a sensor is configured for the assessed room. It can affect advice when air quality is poor but temperature or humidity would otherwise argue against airing. |
| **Elevated CO₂** (`co2_high`) | On at or above the configured CO₂ limit. Useful for a separate air-quality alert; consult the ventilation advice for what to do next. |
| **High humidity** (`high`) | On when room RH reaches or exceeds the upper limit. A humidity alert is worth having even if the supply air is more humid at the moment. |
| **Low humidity** (`low`) | On below the lower humidity limit. Helps avoid further unnecessary drying, even if the supply air is dry. |
| **Too cold** (`cold`) | On when the room reaches or goes below its minimum temperature. For a separate alert or protection rule; does not switch a heater. |
| **Too warm** (`hot`) | On at or above the maximum temperature. Tells you the room is too warm, not whether the incoming air can cool it. |
| **Temperature restriction** (`temp_limit`) | On when the reported reason is a temperature restriction (cold, warm or cold_air). Different from the separate Too cold and Too warm indicators. |
| **Fireplace restriction** (`fire_limit`) | On when fireplace operation is the reported reason for restricting ventilation (fire). Separate from the fireplace activity signal itself. |
| **Window open** (`opened`) | On when at least one configured room window is open. Reports contacts, not advice. Unknown contacts aren't treated as closed. Air-source switching contacts are configured separately. |
| **Close window** (`close`) | Stoßlüften advises closing an open window, for example because the room is getting cold, the window has been open too long or drying has stalled. For reminders, not a window motor command. Requires configured window contacts. |

## Measurement diagnostics

Optional. Backup applies to assessed rooms and shared references; Check readings also exists in monitor-only rooms.

| Entity (key) | Why it's there |
| --- | --- |
| **Backup pair active** (`backup`) | Shows that Stoßlüften is using the configured replacement pair or a fallback thermometer/humidity reading for the selected reference method. An unused station doesn't necessarily mean fallback is active. |
| **Check readings** (`fault`) | Flags a measurement or assessment problem. That can include a separate, inactive comparison source. Look at the measurement details to find out why. Don't use it alone as a control permission; unknown is neither zero nor off. |

## Fireplace

With automatic detection these three entities are enabled by default. If you have an existing external fireplace signal, only Fireplace active is created from this group.

| Entity (key) | Why it's there |
| --- | --- |
| **Temperature rise** (`slope`) | Temperature rise in °C/h over the configured fireplace detection window. Shows why the inferred activity started or was extended. Only with automatic fireplace detection. |
| **Fireplace active** (`fire`) | On when Stoßlüften infers fireplace activity or when the external signal is active. Retained heat can count. Stoßlüften uses this in its advice; it doesn't measure fire or combustion gases. |
| **Fireplace detection restricted** (`blocked`) | Shows whether automatic detection is restricted, for example after a rapid temperature drop from airing. Rewarming the room needn't be mistaken for a newly lit fireplace. Not a safety interlock. |

## Outdoor reference and monitoring

A shared reference has its own device. Temperature, relative/absolute humidity and calculated station AH are enabled by default. Dew point and the diagnostic readings are optional. Room climate is the main sensor for monitor-only rooms.

| Entity (key) | Why it's there |
| --- | --- |
| **Reference temperature** (`temperature`) | Combined outdoor reference temperature. Reuse it in several rooms. Its attributes show stations and the actual contributing readings. Temperature-only sensors are allowed. |
| **Relative reference humidity** (`relative`) | Reference RH calculated from the combined temperature and absolute humidity. Not necessarily the average of the individual RH readings. No humidity value is invented when humidity readings are unavailable. |
| **Stations in use** (`count`) | How many distinct stations contribute to temperature or absolute humidity. A temperature-only contributor counts too. |
| **Unused stations** (`excluded`) | Number of stations not used in either calculation. Depending on the aggregation method, this can be perfectly normal. |
| **Temperature range** (`spread_temperature`) | Difference between the lowest and highest valid temperature. With two outside sensors, it shows if one is measuring much warmer than the other. Unknown with fewer than two readings. |
| **Absolute humidity range** (`spread_absolute`) | Difference between the lowest and highest valid absolute humidity, in g/m³. Makes disagreements between outdoor stations easier to spot. Don't confuse it with differences in RH. |
| **Measurement quality** (`quality`) | Outdoor reference quality (ok, limited, error). Shows if the group is fine, limited, or invalid. Check the station details to see why. |
| **Absolute humidity {tag}** (`station_absolute`) | Absolute humidity calculated for a specific station from temperature and RH. Compare each reading with the reference. If the station already provides absolute humidity, no extra calculated entity is created. |
| **Room climate** (`climate`) | Main entity for display-only and automatic ventilation monitoring rooms. Its state reports measurement quality (ok, limited, outdated, error). In monitoring mode the vent attribute contains drying observations. Not a diagnosis of the fan itself. |

## Why are there so many ventilation entities?

I didn't want to build yet another Home Assistant helper every time a small exception came up. On the other hand, knowing that incoming air is drier doesn't tell you whether opening the window is a good idea.

- **Drier supply air:** compares the actual moisture content, nothing else.
- **Ventilation advice:** takes that comparison, configured limits and the chosen room method into account.
- **Ventilation recommended:** the current decision is positive.
- **Ventilation confirmed:** the positive advice has passed the configured wait and is still positive. Changing sources restarts confirmation. Old readings used in the decision can block confirmation.

There are three positive categories: ventilate, brief airing and useful extraction. If an automation should act on one of them but not the others, check the exact advice state too. When moving between positive categories, the confirmed state may briefly have the previous value.

Use the untranslated states in automations:

| State | Display |
| --- | --- |
| `air` | Ventilate |
| `short` | Air briefly |
| `optional` | Optional |
| `no` | Keep closed |
| `extract` | Extract |
| `avoid` | Avoid extraction |
| `unneeded` | No extraction needed |
| `compare` | Comparison without advice |
| `error` | Sensor error |
| `monitor` | Climate (card/attribute; the monitoring entity itself reports quality) |

Not every number on the card needs another sensor. Relative humidity difference in percentage points, reasons, individual sources, measurement alerts, current limits, today's readings and window statistics are available as attributes of the main entity. For automatic ventilation monitoring, that includes `vent`.

### More than one source of supply air

When sources switch, the unlabelled supply readings, main humidity difference and supply air at room temperature follow the active source. Additional readings labelled with a specific source stay tied to that source. Their keys are `extra_source_temperature`, `extra_source_absolute`, `extra_source_relative`, `extra_delta_temperature`, `extra_difference`, `extra_potential` and `extra_drier`. To inspect every configured source (including the first when it's not active), look at the main advice entity's `sources` attribute in configuration order.

## Examples

### A storage room with a fan and an adjoining room

Take a storage room with a fan that draws air through an adjoining room. When someone opens a window or outside door there, the path the air takes may change. That's why Stoßlüften has separate supply sources and switching contacts. Adding a source for comparison alone won't switch anything. Match the contacts to the real path that air takes.

Say the storage room is at 10.0 g/m³, the adjoining room at 8.8 and the outside air at 9.8. The adjoining room offers a drying advantage of 1.2 g/m³, outside only 0.2. With the door closed the adjoining room might be the main source; if the contact selects outside air, the smaller advantage is what matters. There's no point in pretending the air still comes from the driest room.

The damper the storage room, the more a small drying advantage may be worth using. And you don't want a fan turning on and off every time a reading wobbles around the start threshold. A start threshold of 1.0 and a continuation threshold of 0.8 g/m³, for example, address that problem. An existing external dehumidification demand and its stop threshold can influence the humidity band. That's why the thresholds, demand and active source matter, rather than just the recommendation.

For a fan that should run on full ventilation advice, but not brief airing, the automation can check `air`, confirmation and the active source. It still needs its own real contacts, switch feedback, maximum runtime, minimum pause and any dehumidifier priority. If required readings are missing, don't start it. A confirmed recommendation isn't a replacement for those rules.

### Outdoor reference: which sensor do you trust?

Suppose two outdoor stations measure 8 and 10 g/m³ and the room is at 9.7. The average is 9, which suggests a drying advantage of 0.7. If you use the maximum (10), the difference is −0.3 instead. For a deliberately conservative decision about drying, that's a reason to use the highest valid absolute humidity.

Paired temperature mean first averages valid thermometers assigned to humidity pairs. If none of those temperature readings is valid, Stoßlüften uses the first valid remaining thermometer. If that is a temperature-only sensor, humidity remains unknown. Station counts, exclusions, spread and quality let you see how the reference was arrived at. Stoßlüften checks the time difference between temperature and humidity at each station. A larger time difference between stations is shown separately; strict checking can still block the group. An invalid station does not automatically make valid readings from other stations unusable. If no valid humidity reading remains, Stoßlüften cannot confirm advice that requires humidity.

The outdoor display and room-specific display overrides change only what the card shows. Hiding a station does not remove it from the reference calculation. The card explains which readings actually contribute to each metric.

### A fireplace

After you've aired a warm room, it can cool down suddenly and then warm back up. Assuming someone lit a new fire because of that temperature rise would be daft. This is why there's a separate fireplace trend, detection restriction and fireplace activity signal. Stoßlüften takes that into account when deciding whether to advise airing. If you already have a fireplace signal, assign that instead. None of this monitors combustion or tells you whether a fireplace is safe.

### A bathroom with its own fan controller

If the bathroom fan has its own controller, you probably don't want to build another one. You might want to know whether the moisture from showering is going away and how long it takes. That's what **Monitor automatic ventilation** is for. Fan status, power, door contact and inlet/outside readings can put that into context. In summer, the incoming air itself can be damp, so even a perfectly good fan may not achieve much. The observation is in the Room climate entity's `vent` attribute. Slow drying isn't automatically a fan fault. Switching an existing room to this method removes its old supply assignments, so back up before doing it.

### When should the window be closed?

Knowing when to open a window isn't much good if you forget to close it. Use **Window open** and **Close window** for a reminder when the room has cooled too far, airing has lasted too long or drying has stalled. The observed opening time/duration help here. After a restart Stoßlüften might not know when the window was actually opened. Don't treat an unknown contact as a closed one, or create a second reminder for the same event.

These are examples, not mandatory settings for your home. See the [setup guide](Getting-started.md) and [detailed German guide](Anleitung-und-Entwicklung.md) for the available settings. Make sure the readings and behaviour match your own installation before replacing existing controls.

## Critical surface temperature (80% RH)

Optional temperature sensor per room. The card still displays the result when the entity is disabled. [Interpretation](Learning.md)
