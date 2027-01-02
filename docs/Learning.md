# Why does the card sometimes show minutes?

[Deutsch](Lernen.md) · [Setup](Getting-started.md)

**Air briefly · approx. 5–8 min** is an estimate for reaching the humidity target at the starting room temperature. Follow a close indication even if the estimated time is not up. During an opening, the card shows the actual window state. A time estimate never enables an automation.

## Set up one room

For comfort, drying and summer heat protection, select **Ventilation → Detect airing**. The manual setup offers the same option. Under **Ventilation → Windows and ventilation results**, leave **Record sessions** enabled. Existing contacts work without reconfiguration.

- **With contacts**, select the actual windows under **Room and sensors → CO₂ and window contacts**. Opening one window and opening two can give different results. A change during an observation disqualifies it for learning. If several comparable combinations exist, no single duration is shown before opening.
- **Without contacts**, opt into possible airings. The statistics show their count and last occurrence separately. No window state, closing instruction, training sample or duration follows from an inference. Leaving both inputs empty disables detection.
- **With appliances**, select the relevant types and a distinct operating signal for each, e.g. a binary sensor that is on during operation. Configured fan and dryer signals are checked too. Activity, an unavailable signal or too few signals suspend analysis. A climate entity in auto mode can stay enabled while idle. Prefer a binary activity signal. For a self-controlled bathroom fan use the separate ventilation monitoring method.
- **To start over**, select **Ventilation → Reset window learning**. This clears learned samples and inferred events for this room. It keeps HA history, regular contact statistics and settings. Disabling recording pauses collection. An SL configuration export is not a full HA data backup.

## Read the result

Open **Why this advice?** for the target and expected cooling when available. Under sensor quality and statistics, **Airing detection** shows comparable humidity and temperature observations separately. Five is a minimum, not a promise. Samples may cease to match as the weather or source changes. The last result refers to the time of evaluation, including the follow-up.

For example, the default comfort settings use a 55% target. At 60% RH the normal start difference falls from 2.5 to 1.5 g/m³. A 2.0 g/m³ difference can therefore be sufficient at 61% and insufficient at 58%. Temperature, fireplace, CO₂, cooling and spikes can change the outcome. A comparison source is informational until selected as the active supply. With comparison hysteresis, a lower stop threshold avoids incessant changes. A delayed automation confirmation is distinct from the current card indication.

## Calculations and limits

- Saturation pressure over water in hPa is approximated by eₛ(T) = 6.112 exp(17.62 T / (243.12 + T)), with T in °C. Vapour pressure e = RH × eₛ(T) / 100 and absolute humidity a = 216.7 e / (273.15 + T) in g/m³. For dew point invert eₛ at e. For the 80% surface temperature invert it at e / 0.8. The inverse uses 243.12 ln(p / 6.112) / (17.62 − ln(p / 6.112)).
- At 21 °C and 55% RH the dew point is 11.6 °C and the 80% threshold is 15.0 °C. This assumes the same vapour pressure near the surface. Actual wall temperature is unknown. A prolonged humid surface can support growth even before condensation. 80% is a comparison value. No safety guarantee, risk score or change in advice follows. The optional sensor is disabled by default. Invalid inputs and results outside the model range are omitted.
- Humidity and temperature are fitted separately to x(t) = source + (start − source) exp(−t/τ). Moisture values are compared at the same starting temperature using the ratio of absolute temperatures in kelvin. The observed fraction f gives τ = −minutes / ln(1 − f). For the required fraction g the duration is −τ ln(1 − g). Cooling follows the temperature fit. The range uses retained extremes rounded outwards to whole minutes. It is not a confidence interval. Wind, opening width, heating, moisture buffering and sensor location limit accuracy. This is not a measured air change rate.

## Implementation choices in 0.8.1

These values are provisional engineering choices, not standards.

- An inferred event needs fresh reports at least two minutes apart within 15 minutes. A fall of 1.5 g/m³, or 0.6 g/m³ alongside at least 1 °C cooling with colder supply, is a candidate if supply is at least 1 g/m³ drier than the initial reading. Count at most once per 30 minutes. Other causes remain possible.
- Complete contact events of 3–60 minutes have a five-minute tail for delayed readings, independent of the usual 30-minute follow-up. Both readings must report after opening and near closing. Reports may be up to two minutes apart. Analysis skips old, incomplete or changing inputs and interrupted openings. A 30-minute freshness limit here leaves ordinary sensor warning times unchanged.
- For humidity require at least 1 g/m³ initial difference and 0.3 g/m³ change. For temperature require 5 °C and 0.3 °C respectively. Only fractions from 5% through 95% count. Compare the same sensors, active supply and contacts, with starting temperature within 3 °C, temperature difference within 5 °C and moisture difference within 2 g/m³. Use up to 200 events within a year per room. A change in the measurement setup separates samples. Returning to a previous setup may make its samples relevant again.
- At least five values and at least 75% of each required set must lie within 35% of its median. With colder supply, insufficient cooling data suppress the estimate. The target must be reachable and the interval must respect temperature and time limits. No estimates for CO₂ alerts, active cooling or moisture spikes.

[Sources and model notes](Sources.md)
