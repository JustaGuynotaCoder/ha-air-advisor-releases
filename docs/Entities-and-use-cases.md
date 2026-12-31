# Entities and use cases

[Deutsch](Entities-and-use-cases.de.md) · [Getting started](Getting-started.md) · [Overview](../README.md)

Applies to Air Advisor 0.6.0. Not every room needs every entity. The aim is to make the reasoning behind ventilation decisions available to Home Assistant without forcing you to build a collection of template helpers.

Air Advisor reads measurements, evaluates them and provides information. **It does not operate a window, fan, heater or dehumidifier.** The entity you use in an automation depends on what that automation is supposed to do. Retain independent device safeguards, manual overrides and fault handling.

## Which entities do I need?

- For a room dashboard, the ordinary temperature, humidity and advice readings are usually enough.
- For a humidity alert, enable **High humidity**. For a notice about a suitable ventilation opportunity, enable **Ventilation confirmed**. For a fan controller that needs full ventilation rather than a brief airing or extraction recommendation, check the exact advice state, actual active source and your own safety conditions.
- For more than one potential inlet, enable the relevant source readings and **Active source**. Do not select an inlet just because **Best drying source** reports it.
- Optional entities are disabled by default where indicated. After configuring the required inputs, open the Air Advisor device in **Settings → Devices & services**, show its disabled entities and enable the ones you actually need. Some entries only exist in the relevant room method or with the appropriate inputs. Reference temperature, relative/absolute reference humidity and calculated station AH are enabled by default; a room's ordinary readings and main assessment are enabled by default. First-source comparison readings and its drier indicator are enabled by default in comparison mode, disabled by default for other assessed methods; additional named-source readings are enabled by default. Fireplace entities appear when their relevant mode is enabled. The extra automation indicators and supplemental trend/diagnostic readings are disabled by default.
- Display labels follow Home Assistant's language. The keys below are the code's translation/reading identifiers, **not fixed Home Assistant entity IDs**. Select the entity in your own HA instance. Do not assume a German or English display name is the raw state. Missing/unknown data is not zero or an affirmative safety signal.

## Reference table

The following lists the actual sensor and binary-sensor names in 0.6.0. Conditions refer to whether an entity exists, whether it is enabled by default, or when it can have a meaningful value; an entity may exist but be unknown if the feature is not configured.

### Room readings and assessment

| Entity / key | Condition or meaning | Why it exists / use |
| --- | --- | --- |
| **Temperature** (`room_temperature`) | Room temperature (°C); all room methods. | Shows the measured temperature for comfort, cold-room or overheating checks, and historical comparison. It is not a thermostat setpoint. |
| **Relative humidity** (`room_relative`) | Room relative humidity (%); all room methods. | Useful for comfort and moisture limits. Relative humidity changes with temperature even without removing water, so do not use it alone to decide whether incoming air is drier. |
| **Absolute humidity** (`absolute`) | Absolute humidity (g/m³); room or reference. | The water content per volume of air. Use for drying comparisons and the effect of ventilation/dehumidification. For a room AA calculates it from its readings unless an external absolute humidity sensor is configured. |
| **Ventilation advice** (`status`) | Advice enum; assessed rooms. | Current full assessment. Use when an automation needs the specific type of advice, not just a yes/no. Attributes also contain reasons, sources, readings and statistics. |
| **Absolute humidity difference** (`difference`) | Room minus active supply AH (g/m³); assessed rooms. | Positive means a drying advantage; negative means the incoming air contains more water per m³. Use a threshold suitable for the room and current purpose. |
| **Supply air at room temperature** (`potential`) | Estimated relative supply humidity at room temperature (%); assessed rooms. | Explains why cold outside air with high RH can still dry a warm room. Not a forecast of the actual room RH after airing; values above 100% indicate calculated supersaturation. |

### Supply-air comparisons

| Entity / key | Condition or meaning | Why it exists / use |
| --- | --- | --- |
| **Supply temperature** (`source_temperature`) | Supply temperature (°C); active/labelled source. | Check cooling potential or undesirable cold/warm inflow instead of assuming every drier source is desirable. |
| **Absolute supply humidity** (`source_absolute`) | Supply absolute humidity (g/m³); active/labelled source. | Compare the available moisture content and diagnose which inlet measurements contribute to the current recommendation. |
| **Relative supply humidity** (`source_relative`) | Supply relative humidity (%); active/labelled source. | Shows the inlet reading at its own temperature; useful for inspection, not a stand-alone drying test. |
| **Temperature difference** (`delta_temperature`) | Room minus supply temperature (°C); active/labelled source. | Positive means the supply is colder. Use for heat-loss or cooling decisions separately from moisture advantage. |
| **Drier supply air** (`drier`) | On if the rounded absolute difference is positive; active/labelled source. | A plain physical comparison, deliberately independent of thresholds, hysteresis, temperature protection or confirmation. Useful as an input to your own rules, never by itself as a fan permission. |

### Advice, times and trends

| Entity / key | Condition or meaning | Why it exists / use |
| --- | --- | --- |
| **Confirmed advice** (`confirmed`) | Confirmed advice enum; optional. | Lets an automation distinguish a stable advice category from the immediate display. During transitions it may still contain the former category; check current advice too. |
| **Ventilation recommended** (`recommended`) | Immediate positive advice; optional. | True for air, short or extract; responds immediately, suitable for a dashboard cue or a notification that does not require persistence. |
| **Ventilation confirmed** (`stable`) | Confirmed positive advice; optional. | True when the confirmed and current categories are both positive. Avoids reacting to transient changes; resets on source change, loses positivity immediately on adverse advice, and used old readings can suppress confirmation. Not restricted to the air category. |
| **Air briefly** (`short_only`) | Current advice is short; optional. | For a brief airing reminder rather than treating cold air or strong drying like an unlimited ventilation request. False on a close-window instruction. |
| **Reason** (`reason`) | Machine-readable decision reason; optional. | Explain why advice changed (e.g. low humidity, insufficient advantage, warmth, fireplace, window time). Useful for notifications and debugging without guessing from a color. |
| **Active source** (`name`) | Name of the active source; optional. | Use when a room can receive air from two different locations and a rule is valid only for one source. The chosen source depends on settings/contacts, not on whichever looks driest. |
| **Best drying source** (`best`) | Name of the source with the largest positive AH difference, if any; optional. | Compares alternatives. It is informative, not the active source selection or evidence that air really flows from that location. |
| **Dew point** (`dew`) | Room dew point (°C); optional in all room methods and reference. | Useful to compare against a known surface temperature and understand possible condensation. Not a surface-temperature sensor or a mold verdict. |
| **Supply dew point** (`source_dew`) | Active supply dew point (°C); optional. | Compare dew points/known cool surfaces when examining incoming air; also useful for troubleshooting unusual humidity readings. |
| **Temperature change** (`temp_rate`) | Temperature change (°C/h); optional. | Short trend, scaled per hour over roughly ten minutes; identifies rapid cooling or warming. Distinct from the configurable fireplace-specific temperature rise. |
| **Relative humidity change** (`rh_rate`) | Relative humidity change (percentage points/h); optional. | Observe comfort change or humidity spikes. Interpret alongside temperature; it is not directly the water-removal rate. |
| **Absolute humidity change** (`ah_rate`) | Absolute humidity change (g/m³/h); optional. | Observe actual changing moisture in air during ventilation or dehumidification and identify a moisture spike. Not litres of water removed. |
| **Start threshold** (`start`) | Calculated start threshold (g/m³) when the selected method supplies one; optional. | Shows the drying advantage currently required for positive advice. Useful in a room with humidity-dependent thresholds; absent if the decision has no such threshold. |
| **Stop threshold** (`stop`) | Calculated continuation threshold (g/m³), where available; optional. | A lower threshold for continuing the same positive hysteresis decision prevents toggling near the start boundary. It is not an actuator stop command or a threshold for every method. |
| **Advice since** (`since`) | Timestamp of latest immediate advice category change; optional. | Useful for duration checks and explanations. This is not the time when a fan actually started, and should not be double-counted with a second wait. |
| **Last positive advice** (`last_positive`) | Timestamp of most recent positive advice; optional. | Useful for detecting recent opportunities or long periods without suitable ventilation. Not a record that anyone actually opened a window. |

### Limits, contacts and diagnostics

| Entity / key | Condition or meaning | Why it exists / use |
| --- | --- | --- |
| **Airing duration** (`minutes`) | Observed opening duration (min); optional with window contacts. | Supports reminders and review of an open-window session. After restart an already open window can be only partially observed. |
| **Window observed open since** (`opened_at`) | Timestamp when opening was observed; optional with window contacts. | For time-relative reminders and event correlation. It is the observation timestamp, not necessarily the physical opening time after a restart. |
| **CO₂** (`co2`) | Associated CO₂ (ppm); optional for assessed rooms with sensor. | Shows the value considered alongside climate, useful where air quality conflicts with moisture/temperature goals. |
| **Elevated CO₂** (`co2_high`) | On at or above configured CO₂ threshold; optional with sensor. | For air-quality notifications or combining with the specific advice category. A CO₂ warning alone is not a full ventilation assessment. |
| **High humidity** (`high`) | Room RH at or above configured upper limit; optional. | Warn when the room is humid regardless of whether incoming air would improve it. Can remain high when ventilation is not helpful. |
| **Low humidity** (`low`) | Room RH below configured lower limit; optional. | Warn or suppress unnecessary further drying; independent of a positive raw drying advantage. |
| **Too cold** (`cold`) | Room temperature at or below minimum; optional. | For separate temperature alerts or your own device protection, not an instruction to switch a heater. |
| **Too warm** (`hot`) | Room temperature at or above maximum; optional. | For separate heat alerts or cooling decisions; does not say incoming air is suitable for cooling. |
| **Temperature restriction** (`temp_limit`) | Decision reason is cold, warm or cold_air; optional. | Shows when temperature is influencing the current assessment. Not a substitute for the independent cold/warm indicators. |
| **Fireplace restriction** (`fire_limit`) | Decision reason is fire; optional with fireplace mode. | Shows that fireplace operation is the reason for the restriction of the airing recommendation; separate from actual fireplace activity. |
| **Window open** (`opened`) | Any configured actual room window is open; optional. | Distinguishes physical opening from advice. Unknown contact states do not count as safely closed. Switch-route contacts are separately configured. |
| **Close window** (`close`) | Close-window recommendation; optional with contacts. | For a reminder when cooling, time limits, insufficient drying or other close criteria are met. Needs configured window contacts; not a physical window close command. |
| **Backup pair active** (`backup`) | Replacement measurement pair/selected fallback active; optional for assessed room/reference. | Shows use of a fallback where a primary pair or primary method has been configured. An excluded station alone does not necessarily mean backup is on. |
| **Check readings** (`fault`) | Measurement/assessment issue; optional. | Diagnostic flag, including issues in independent comparison or optional readings. Inspect measurement details; not a pure active-source control permission. Invalid input is not a valid zero or false. |

### Fireplace detection

| Entity / key | Condition or meaning | Why it exists / use |
| --- | --- | --- |
| **Temperature rise** (`slope`) | Fireplace temperature rise (°C/h); automatic fireplace mode. | Uses configured rolling detection window; helps understand why the inferred fireplace activity started/extended. Unlike the general short trend, used by the fireplace detector. |
| **Fireplace active** (`fire`) | Fireplace activity; automatic or external signal. | Restricts ventilation assessment while heat is being produced or retained. An automatic inference can include retained heat; never a combustion or safety sensor. |
| **Fireplace detection restricted** (`blocked`) | Fireplace detection restricted; automatic mode only. | Explains why a strong rise after ventilation is not automatically recognized as a newly lit fireplace. The restriction pertains to detection, not a safety interlock. |

### Shared outdoor reference and climate monitoring

| Entity / key | Condition or meaning | Why it exists / use |
| --- | --- | --- |
| **Reference temperature** (`temperature`) | Aggregated reference T (°C); reference entry. | Shared source for multiple rooms, including temperature-only stations where configured. Its diagnostic attributes identify contributing stations and readings. |
| **Relative reference humidity** (`relative`) | Derived relative reference humidity (%); reference entry. | Calculated from aggregated temperature and absolute humidity. It is not necessarily the arithmetic mean of station RH values; temperature-only fallback does not fabricate humidity. |
| **Stations in use** (`count`) | Number of distinct stations used for T and/or AH; optional reference. | Check redundancy. A station included only for temperature still counts; this is not necessarily the number of humidity readings. |
| **Unused stations** (`excluded`) | Number of configured stations not used for either aggregate; optional reference. | Understand how much of the configured group is currently unused. Depending on aggregation, non-selected stations are expected and not automatically broken. |
| **Temperature range** (`spread_temperature`) | Max minus min of available valid station temperatures (°C); optional reference. | Check discrepancies between outdoor thermometers and placement effects; unknown with fewer than two readings. |
| **Absolute humidity range** (`spread_absolute`) | Max minus min of available valid AH values (g/m³); optional reference. | Identify disagreement among moisture readings; helps choose conservative aggregation rather than guessing from RH. |
| **Measurement quality** (`quality`) | Reference quality enum, ok / limited / error; optional reference. | Distinguish a usable but limited group from invalid aggregate. Check station details and actual values; no invented AH if humidity unavailable. |
| **Absolute humidity {tag}** (`station_absolute`) | Calculated station-specific AH (g/m³) for a station configured with RH; reference. | Inspect individual station against the aggregate. A station that already provides absolute humidity does not get this additional calculated entity. |
| **Room climate** (`climate`) | Room input quality enum, ok / limited / outdated / error; monitor and ventilation-monitoring methods. | For rooms not receiving actionable ventilation advice. Its attributes provide readings/trends and, in automatic ventilation monitoring, the vent observation. This is not a fan health guarantee. |

## Why the different ventilation signals?

| Raw advice state | Meaning |
| --- | --- |
| `air` | Ventilate |
| `short` | Air briefly |
| `optional` | Optional |
| `no` | Keep closed |
| `extract` | Extraction makes sense |
| `avoid` | Avoid extraction |
| `unneeded` | Extraction unnecessary |
| `compare` | Comparison without assessment |
| `error` | Sensor error |
| `monitor` | Climate display (card/status attribute; monitor entity itself reports quality) |

The two positive-advice binary signals include `air`, `short` and `extract`; they do not mean the same thing as **Drier supply air**. A drier source may still chill the room, contribute too little to drying or be unnecessary. Positive **confirmed** advice requires the configured wait; the current advice must still be positive. During a transition between positive categories, the confirmed category can briefly differ from the current category. Source changes reset confirmation. A restriction or invalid data can revoke the positive signal immediately.

Some display details are not separate entities: e.g. relative humidity difference (percentage points), source list and individual assessment, measurement alerts, current temperature/RH limits, observed daily high/low, window statistics, and the automatic-ventilation observation (`vent`). Read these from the main assessment/climate entity's attributes only when needed. The reference temperature exposes reference diagnostics and selected stations. Do not build your own duplicated entities merely to reproduce the card.

**About the first source:** The unqualified supply readings/drier indicator and main difference/potential follow the currently active source. Additional readings labelled with a source name remain attached to that configured source; they are not automatically chosen for control. All source-specific details, including the first configured source even when inactive, are in the main entity's `sources` attribute in configuration order. `extra_source_temperature`, `extra_source_absolute`, `extra_source_relative`, `extra_delta_temperature`, `extra_difference`, `extra_potential` and `extra_drier` are labels for those additional-source readings, not different calculation methods.

## Practical examples

### Storage room supplied through a neighboring room

Imagine a storage room with a fan that draws air from a hallway. The hallway sometimes has a window open; the storage room may otherwise receive air from the hallway. The hallway is the primary supply; the outside reference is a separate comparison. Configure an explicit contact-driven alternative only if an open contact actually changes the relevant air path. The contact for switching the source is not the same thing as the storage room's window contact.

Suppose the storage room has 10.0 g/m³ absolute humidity, the hallway 8.8 and outdoor air 9.8. The hallway offers 1.2 g/m³ drying advantage, the outdoor air only 0.2. The comparison remains available when the hallway is active. If the contact selects outdoor air, Air Advisor evaluates its 0.2 advantage instead. A larger advantage in the hallway is not permission to pretend that the hallway is still supplying the room.

If this room uses humidity-dependent hysteresis, a start threshold of 1.0 and continuation threshold of 0.8 g/m³ prevent repeated switching on small fluctuations. A separate external dehumidification-demand signal and its stop threshold optionally influence which band is used. **Start threshold**, **Stop threshold**, **Active source**, **Ventilation advice** and **Ventilation confirmed** are useful together here. A sample fan automation should check the intended category (e.g. `air`), its confirmation and active source, then apply its own actual contacts, power/switch feedback, minimum pause and maximum runtime. When source or required measurements fail, do not treat that as permission to run. Device prioritization and a portable dehumidifier's location/safety logic remain external to AA.

### Two outdoor stations and a temperature backup

Two temperature/humidity stations report 8 and 10 g/m³, and the room is at 9.7 g/m³. The mean is 9; the comparison shows a drying advantage of +0.7. With **maximum** absolute humidity, the reference is 10 and the comparison shows −0.3. The latter is useful when you want a conservative drying decision. Neither aggregate is a claim of the exact moisture at your window. Temperature aggregation can use the average of available thermometers configured as humidity pairs, with the first valid remaining temperature station as fallback when no paired thermometer is valid. Reference quality and station count/exclusions/spread help diagnose disagreements rather than blindly trusting the mean. If only a pure temperature backup remains, humidity stays unknown.

### A living room with a fireplace

Enable automatic inference or provide an existing activity signal. The separate inferred activity, temperature rise, detection restriction and recommendation restriction explain why sudden temperature increases after airing should not necessarily be recognized as a newly lit fireplace. A humidity spike may still change the recommendation. None of these entities is a smoke detector, appliance control or substitute for independent safety equipment.

### A bathroom with an independently controlled fan

Use **Monitor automatic ventilation** rather than a fictitious outside supply or advice-triggered fan. Temperature and humidity suffice for moisture recovery observation; optional fan, power, door and suitable inlet/outside sensor pairs help interpret drying in summer or with damp supply air. The main **Room climate** entity and its `vent` attribute provide the observation; **Check readings** flags input problems. Slow drying does not by itself prove a fan fault. Switching this room to monitoring mode removes previous supply assignments, so back up before changing an existing configuration.

### A window notification

Use the actual **Window open** indicator plus **Close window** for a reminder after configured time/temperature/moisture criteria. Use the observed opening time/duration if available and avoid duplicate messages. A window that was already open when Home Assistant started may be only partly observed. Never assume an unknown contact is closed.

For setup details and exact configurable thresholds, see the [English setup guide](Getting-started.md) and [detailed German guide](Anleitung-und-Entwicklung.md). All examples here are illustrative; confirm your own source assignments, configured limits, input validity and actual operation before connecting an automation.
