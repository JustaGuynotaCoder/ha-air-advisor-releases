/* Stoßlüften 0.8.1 • no external scripts or services */
const tag = "lueften-card";
const passive = (a) => ["monitor", "vent"].includes(a.profile);
const ventText = {
  normal: "Raumklima unauffällig|No humidity event",
  rising: "Feuchtigkeit steigt|Humidity rising",
  falling: "Feuchtigkeit sinkt|Humidity falling",
  elevated: "Feuchtigkeit erhöht|Humidity elevated",
  limited:
    "Trocknung durch feuchte Zuluft begrenzt|Humid inlet air limits drying",
  slow: "Trocknung wiederholt langsamer|Repeatedly slower drying",
  high: "Anhaltend hohe Feuchtigkeit|Persistently high humidity",
  uncertain: "Messwerte prüfen|Check readings",
};
const learningText = {
  suspended: "Diese Öffnung wird nicht gewertet|This opening is excluded",
  inferred: "Nur Hinweise · kein Fensterkontakt|Estimates only · no contact",
  observing: "Fenster geöffnet|Window open",
  tail: "Warte auf Nachmessung|Waiting for follow-up",
  combination:
    "Unterschiedliche Fenster geöffnet|Different window combinations",
  collect: "Sammle vergleichbare Lüftungen|Collecting comparable openings",
  ready: "Feuchteverlauf gelernt|Humidity response learned",
  cooling: "Abkühlung noch unklar|Cooling not yet reliable",
  other: "Kein reines Trocknungsziel|Advice is not for drying alone",
  goal: "Kein verlässliches Feuchteziel|No reliable drying target",
  limit:
    "Außerhalb der Zeit- oder Temperaturgrenzen|Outside time or temperature limits",
  vary: "Zu unterschiedliche Verläufe|Responses vary too much",
  quality: "Messungen fehlen oder sind zu alt|Readings missing or too old",
  contact: "Fensterzustand unbekannt|Window state unknown",
  device: "Gerät aktiv oder Status unbekannt|Device active or unavailable",
  untracked: "Betriebszustand fehlt|Device activity not configured",
  disturbed: "Wärme- oder Feuchteeinfluss|Heat or moisture disturbance",
  changed: "Fensterstellung gewechselt|Window combination changed",
  source: "Zuluft hat sich verändert|Supply changed",
  partial: "Beginn nicht erfasst|Opening time unknown",
  length: "Dauer außerhalb von 3–60 min|Duration outside 3–60 min",
  reports:
    "Keine frischen Messwerte beim Schließen|No fresh readings around closing",
  weak: "Änderung nicht eindeutig|Inconclusive change",
  used: "Berücksichtigt|Used",
};
const labels = {
  monitor: "Raumklima|Climate",
  unavailable: "nicht verfügbar|unavailable",
  unknown: "noch kein Messwert|no reading yet",
  not_found: "Entität fehlt|entity missing",
  unit: "falsche Einheit|wrong unit",
  invalid_value: "ungültiger Wert|invalid value",
  aging: "Älterer Messwert|Aging reading",
  old: "Stark verzögerte Meldung|Long reporting delay",
  lost: "Seit 24 Stunden keine Meldung|No report for 24 hours",
  reference_error: "Außenreferenz prüfen|Check outdoor reference",
  co2: "Luftqualität verbessern|Improve air quality",
  co2_cool: "Kühlen und Luftqualität verbessern|Cool and improve air quality",
  cool_dry: "Kühlen und trocknen|Cool and dry",
  cool_wet: "Kühlen, möglicher Feuchteeintrag|Cooling may add moisture",
  cool_limit:
    "Kühlung möglich, Feuchtegrenze überschritten|Cooling possible, humidity limit exceeded",
  spike: "Feuchte steigt schnell|Humidity rising quickly",
  hold: "Lüftung fortsetzen · Stoppgrenze noch nicht erreicht|Continue until stop threshold",
  stale: "Veralteter Messwert|Stale reading",
  skew: "Zeitabstand der Messwerte zu groß|Readings too far apart",
  spread: "Sensoren weichen zu stark ab|Sensors disagree",
  uncertain: "Zeitstempel unklar|Uncertain timestamp",
  contact: "Öffnungszustand unbekannt|Contact unavailable",
  route: "Zuluftzuordnung prüfen|Check supply setting",
  goal: "Lüftungsziel erreicht oder kein weiterer Bedarf|No further need",
  time: "Zeitgrenze erreicht|Time limit reached",
  flat: "Keine weitere Trocknung|Drying stalled",
  close: "Fenster schließen|Close window",
  running: "Fenster offen|Window open",

  air: "Lüften|Ventilate",
  short: "Kurz lüften|Air briefly",
  optional: "Lüften nach Bedarf|Optional",
  no: "Jetzt nicht lüften|Keep closed",
  extract: "Abluft sinnvoll|Extract air",
  avoid: "Abluft nicht sinnvoll|Avoid extraction",
  unneeded: "Abluft nicht nötig|No extraction needed",
  error: "Messwerte prüfen|Check readings",
  compare: "Vergleich|Comparison",
  low: "Raum bereits trocken|Room already dry",
  warm: "Wärmeeintrag vermeiden|Avoid adding heat",
  cold: "Auskühlung vermeiden|Avoid cooling",
  cold_air: "Kalte Zuluft|Cold supply air",
  strong: "Hohes Trocknungspotenzial|Strong drying potential",
  small: "Geringes Trocknungspotenzial|Little drying potential",
  fire: "Kaminbetrieb berücksichtigt|Fireplace active",
  fire_wet: "Trotz Kamin sehr feucht|Very humid despite fireplace",
  watch: "Hohe Feuchte beobachten|Monitor high humidity",
  summer: "Sommerkühlung|Summer cooling",
  fine: "Kein besonderer Bedarf|No particular need",
  near: "Nahe der Feuchteuntergrenze|Near humidity minimum",
  dry: "Zuluft ist trockener|Drier supply air",
  damp: "Zuluft ist feuchter|More humid supply air",
  equal: "Gleich feucht|Equal humidity",
  wet: "Erhöhte Raumfeuchte|High humidity",
  missing: "Messwerte fehlen oder sind ungültig|Missing or invalid readings",
  signal: "Kaminsignal fehlt|Missing fireplace signal",
};
const priority = [
  "error",
  "air",
  "short",
  "extract",
  "optional",
  "compare",
  "no",
  "avoid",
  "unneeded",
  "monitor",
];
const el = (name, text, cls) => {
  const e = document.createElement(name);
  if (text != null) e.textContent = text;
  if (cls) e.className = cls;
  return e;
};
const css = `
.outdoor{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:5px;padding:0 10px 12px}
.outdoor button{text-align:left;padding:10px;border-radius:12px;background:var(--secondary-background-color,#8881);border:1px solid var(--divider-color,#8884);display:flex;flex-direction:column;gap:4px;min-width:0}
.outdoor small{font-size:13px;font-variant-numeric:tabular-nums;line-height:1.35;color:inherit}
.outdoor b{font-size:14px;font-weight:550;margin-bottom:3px}
.outdoor button:hover{background:#8882}
ha-card{container-type:inline-size}
@container(max-width:425px){.outdoor{padding-inline:6px;gap:4px}.outdoor button{padding:8px 5px}.outdoor b,.outdoor small{font-size:12px}.outdoor .wide{display:none}}
@container(min-width:426px){.outdoor .narrow{display:none}}

.panel:only-child{grid-column:1/-1}
.pair>span{min-width:0;overflow-wrap:anywhere}
.report{padding:10px 15px;overflow-wrap:anywhere;font-size:13px}
.delta{display:flex;flex-wrap:wrap;column-gap:5px;font-variant-numeric:tabular-nums}.delta span{overflow-wrap:anywhere;white-space:normal}
.row.neutral{padding-block:10px}
.badge{--ink:var(--secondary-text-color,#a6aeb4);width:38px;height:38px;flex:none;border-radius:50%;display:grid;place-items:center;color:var(--ink);background:color-mix(in srgb,var(--ink) 17%,transparent)}
.badge ha-icon{display:grid;place-items:center;--mdc-icon-size:22px;color:inherit}
.badge[data-state=air],.badge[data-state=short],.badge[data-state=extract]{--ink:#93c757}
.badge[data-state=optional],.badge[data-state=close]{--ink:#f3b441}
.badge[data-state=no],.badge[data-state=avoid],.badge[data-state=unneeded]{--ink:#ef706d}
.badge[data-state=running]{--ink:#479ee2}
.badge.plain{background:none;width:16px;height:20px;--ink:var(--secondary-text-color,#959595)}
.badge.plain ha-icon{--mdc-icon-size:18px}
@container(max-width:355px){.row{gap:7px;padding-inline:9px}.badge{width:32px;height:32px}.badge ha-icon{--mdc-icon-size:20px}}

.row.neutral .left small{line-height:1.28}
.trend{display:inline-block;vertical-align:-.1em;}
.trend svg{display:block;width:1em;height:1em}
.badge ha-icon:not(:defined){position:relative;height:18px}
.badge ha-icon:not(:defined)::before{content:"";position:absolute;top:0;width:4px;height:12px;border:1.6px solid currentColor;border-radius:4px}
.badge ha-icon:not(:defined)::after{content:"";position:absolute;bottom:0;width:8px;height:8px;border-radius:50%;background:currentColor}
.trend{display:inline-block;width:1em;margin-inline-start:4px;text-align:center;font-weight:500;line-height:1;color:var(--secondary-text-color,#959595)}
summary{line-height:1.4;white-space:normal;overflow-wrap:break-word;hyphens:auto}
.detail{line-height:1.4}
.detail details{min-width:0}
.panel,.tiles>div,.facts>div,.station>div{min-width:0}
.station{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px 10px}
.station .metric{font-size:clamp(16px,4cqi,23px);white-space:nowrap;letter-spacing:-.6px}
.station small{margin:0 0 3px}
.outdoor small{overflow-wrap:anywhere;white-space:normal}.panel .extremes{display:flex;flex-wrap:wrap;column-gap:5px;font-size:12px;line-height:1.45;margin-top:8px;white-space:normal;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}.dayline{margin-top:12px;padding-top:10px;border-top:1px solid var(--divider-color,#8883)}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:12px;padding-bottom:12px}
.facts .group{background:var(--secondary-background-color,#82959913);border-radius:12px;padding:12px;min-width:0;align-self:start}
.facts h4{margin:0 0 8px;padding:0;border:none;font-size:14px}
.facts .pair{margin-block:7px;line-height:1.4}
.facts .note{border-top:1px solid var(--divider-color,#8883);padding-top:8px;margin-top:8px}
.facts .note b{font-size:13px;font-weight:550}
.facts .note small{font-size:12px}
.facts .note .pair{font-size:13px}
@container(max-width:645px){.facts{grid-template-columns:minmax(0,1fr)}.station{grid-template-columns:repeat(2,minmax(0,1fr))}.station .metric{font-size:clamp(16px,5.3cqi,22px)}}
@container(max-width:315px){.station .metric{font-size:15px}.panel{padding:10px}.station{column-gap:5px}}

.row.neutral .left small{margin-top:3px}

.matrix{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr));align-items:start}
details{margin-top:10px;padding:0 12px;border:1px solid var(--divider-color,#8883);border-radius:14px}
summary{cursor:pointer;font-size:14px;font-weight:550;padding:12px 0}
details[open]{padding-bottom:10px}
.total{padding:4px 15px 12px;font-size:13px;line-height:1.75;color:var(--secondary-text-color,#657780)}
.total .dot{display:inline-block;margin:0 5px 0 10px;width:12px;height:12px}
.dot.running{background:#328ad1}.dot.close{background:#d79b16}
.full,.row{min-width:0}.warn{color:var(--warning-color,#bc791a);font-weight:550}
:host{display:block;color:var(--primary-text-color);font:inherit}
ha-card{display:block;overflow:hidden}
header,.pair,.row{display:flex;align-items:center;justify-content:space-between;gap:10px}
header{padding:14px 15px 9px;font-size:17px}
button,select{cursor:pointer;background:transparent;border:none;font:inherit;color:inherit}
select{max-width:48%;font-size:13px;color:var(--secondary-text-color)}
option{background:var(--card-background-color,#fff)}
.row{text-align:left;padding:13px 15px;width:100%;line-height:1.45;box-sizing:border-box}
.row+.row{border-top:1px solid var(--divider-color,#8883)}
.row:hover{background:#8881}
b,small,strong{display:block;overflow-wrap:anywhere}
b{font-size:15px}strong{font-size:14px;font-weight:500}
small,.pair span:first-child{font-size:13px;color:var(--secondary-text-color)}
.dot{height:16px;width:16px;flex:none;box-shadow:inset 0 1px 2px #ffffff38,inset 0 -1px 2px #0002;border-radius:100%;background:#89949a}
.air,.short,.extract{background:#85b747}.optional{background:#efaa37}
.no,.avoid,.unneeded{background:#e75f59}
.left{flex:1;min-width:0}.right{flex:none;white-space:nowrap;text-align:right;font-variant-numeric:tabular-nums}
dialog{border:none;border-radius:18px;background:var(--ha-card-background,var(--card-background-color,#fff));color:inherit;
width:min(820px,calc(100vw - 16px));max-width:calc(100vw - 16px);max-height:92dvh;box-sizing:border-box;padding:0 18px 16px;box-shadow:0 10px 40px #0003}
dialog::backdrop{background:#0007}
dialog header{z-index:2;padding:8px 0;position:sticky;top:0;background:inherit}
dialog header button{font-size:26px;width:42px;height:42px}
h4{margin:14px 0 6px;padding-top:12px;border-top:1px solid var(--divider-color,#8884)}
.pair{font-size:14px;margin:6px 0}.pair span:last-child{text-align:right}
p{font-size:14px;margin:8px 0}
.detail{container-type:inline-size;overflow-wrap:anywhere;padding:0 0 6px}
.full{padding:0 16px 14px;border-top:1px solid var(--divider-color,#8883)}
.panels{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}
.panel{padding:14px;background:var(--secondary-background-color,#82959913);border-radius:16px}
.panel .station+h4{margin-top:14px;padding-top:12px;border-top:1px solid var(--divider-color,#8883)}.panel h4{border:0;padding:0;margin:0 0 12px;font-size:15px}
.panel small{margin-top:6px}
.tiles{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.metric{font-size:clamp(17px,5cqi,26px);font-weight:550;letter-spacing:-.4px}
.track{height:6px;position:relative;background:linear-gradient(90deg,#499ed7,#35b697 50%,#e6a646);border-radius:8px;margin:12px 4px 8px}
.pin{position:absolute;height:10px;width:10px;background:var(--primary-text-color,#202f38);border:2px solid var(--card-background-color,#fff);border-radius:99px;top:-4px;transform:translateX(-50%)}
.tick{position:absolute;width:2px;top:-2px;height:10px;background:var(--primary-text-color,#21364b)}
.summary{display:flex;align-items:center;gap:12px;padding:10px 0 16px}
.summary b{font-size:18px}
.summary .dot{margin-left:5px;width:18px;height:18px}
.summary small{margin-top:3px}
.note{line-height:1.45;margin:12px 0 0}
.pair span{min-width:0;overflow-wrap:anywhere}.pair{font-variant-numeric:tabular-nums;flex-wrap:wrap;gap:4px 10px}
@container(max-width:570px){.panels{grid-template-columns:minmax(0,1fr)}.panel{padding:12px}}
@media(max-width:470px){dialog{padding:0 12px 12px}.row{padding:12px}}


dialog{overscroll-behavior:contain;overflow-y:auto;touch-action:pan-y pinch-zoom}
dialog[open][data-anchor]{
  --edge-top:max(10dvh,env(safe-area-inset-top,0px));
  --edge-bottom:max(10dvh,env(safe-area-inset-bottom,0px));
  position:fixed;inset:var(--edge-top) 0 auto;margin:0 auto;
  max-height:calc(100dvh - var(--edge-top) - var(--edge-bottom));
  scrollbar-gutter:stable;overflow-anchor:none;
}
dialog[open][data-anchor="bottom"]{
  top:auto;bottom:var(--edge-bottom);display:flex;flex-direction:column;padding-bottom:0;
}
dialog[data-anchor="bottom"]>.detail{flex:none;padding-top:12px}
dialog[data-anchor="bottom"]>header{order:2;bottom:0;top:auto;border-top:1px solid var(--divider-color,#8883)}
dialog[data-anchor]>header{flex:none;height:62px;box-sizing:border-box}
dialog[data-anchor]>header b{min-width:0;overflow-wrap:anywhere;line-height:20px;max-height:40px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
dialog[data-anchor]>header button{flex:none}
dialog header.nav{display:grid;grid-template-columns:44px minmax(0,1fr) 44px 44px;gap:2px;text-align:center}
dialog header.nav button{width:44px;height:44px;font-size:28px}
.nav button:hover,.nav button:focus-visible,.link:hover{background:#8882;border-radius:22px}
.nav b{font-size:17px}
.panels{grid-template-columns:minmax(0,1fr)}
.right .reading{padding-block:3px}.reading{cursor:pointer;user-select:none;-webkit-touch-callout:none;touch-action:manipulation}
.reading:hover,.reading:focus-visible{color:var(--primary-color,#03a9f4)}
.issue{display:inline-grid;place-items:center;min-width:16px;height:16px;border-radius:50%;font:bold 12px Arial;background:#ffb640;color:#292116;vertical-align:middle}
.severe{background:#c53132;color:white}
.symbol{position:relative;display:grid;place-items:center;flex:none}
.symbol .issue{position:absolute;top:-5px;right:-5px}
.link,.help{padding:7px 5px;color:var(--primary-color,#039bd3);font-size:14px}
.help{padding:0 4px;min-height:24px}
.tip[hidden]{display:none}
.tip{font-weight:400;line-height:1.45;max-width:34em;white-space:normal}
.pair .reading,.pair>span:last-child{margin-inline-start:auto}
.reference{font-size:13px;margin:6px 12px}
.detail .notice{font-size:13px;padding:8px 0}
.outdoor small{overflow-wrap:anywhere;white-space:normal}
.detail .since{display:inline-block;font-size:13px;font-weight:400}
.badge.invert:is([data-state=air],[data-state=short],[data-state=extract]){--ink:#ef706d}
.badge.invert:is([data-state=no],[data-state=avoid],[data-state=unneeded]){--ink:#93c757}
.dot.invert:is(.air,.short,.extract){background:#e75f59}
.dot.invert:is(.no,.avoid,.unneeded){background:#85b747}
.weather{padding:10px 15px 12px;border-bottom:1px solid var(--divider-color,#8884);overflow-wrap:anywhere}
.weather-picker{padding:9px 10px;margin-bottom:8px;max-width:100%;width:100%;border:1px solid var(--divider-color,#8884);border-radius:10px;font-size:14px;color:inherit}
.weather-head{display:flex;align-items:center;gap:6px;margin-bottom:6px}
.weather-head b{font-size:17px;flex:1}.weather-head small{font-weight:400;margin-top:3px}
.weather-head .link{min-height:40px}
.weather-alert{padding:6px;vertical-align:middle}
.weather-values,.weather-row{display:grid;align-items:center;gap:5px}
.weather-values{grid-template-columns:repeat(var(--count),minmax(0,1fr));align-items:start}
.weather-values>div{border-radius:11px;background:var(--secondary-background-color,#8881);padding:10px;display:flex;flex-direction:column;justify-content:space-between;align-self:stretch}
.weather-values small{font-size:12px;line-height:1.35}
.weather-value{display:block;font-variant-numeric:tabular-nums;white-space:nowrap;line-height:1.4;padding:8px 0}
.weather-values .weather-value{font-size:clamp(16px,4.6cqi,23px);font-weight:600;letter-spacing:-.4px;padding:4px 0 0}
.weather details{border:none;border-top:1px solid var(--divider-color,#8883);border-radius:0;padding:0}
.weather summary{padding:10px 0 2px;color:var(--secondary-text-color)}
.weather-row{grid-template-columns:minmax(0,1fr) repeat(var(--count),clamp(44px,15cqi,100px));font-size:14px;text-align:right;min-height:42px}
.weather-row+.weather-row{border-top:1px solid var(--divider-color,#8883)}
.weather-name,.weather-labels>small{text-align:left;padding-block:6px}
.weather-labels button{text-align:right;font-size:12px;padding:6px 0;line-height:1.4}
.weather-labels small{font-size:12px}
.weather-row.is-ref{font-weight:650}
@container(max-width:425px){.weather{padding-inline:11px}.weather-values>div{padding:9px 7px}.weather-values:has(>div:nth-child(4)){grid-template-columns:repeat(2,minmax(0,1fr))}}
@container(max-width:365px){.weather-row{font-size:13px;gap:3px}.weather-table.four .weather-row{grid-template-columns:minmax(0,1fr) repeat(4,42px)}.weather-values small{font-size:11px}.weather-values .weather-value{font-size:15px}.weather-values>div{padding:8px 5px}}
@container(max-width:285px){.weather-values{grid-template-columns:1fr 1fr}.weather-table.four .weather-row{grid-template-columns:repeat(4,1fr)}.weather-table.four .weather-row>:first-child{grid-column:1/-1}}

.badge[data-state=monitor],.badge[data-state=compare]{--ink:#81BCE8}
.dot.compare{background:#81BCE8}
.badge[data-state=error]{--ink:#89949a}
.matrix.fixed{grid-template-columns:minmax(0,1fr)}
@container(min-width:560px){.matrix.fixed{grid-template-columns:repeat(2,minmax(0,1fr))}}
@container(min-width:840px){.matrix.fixed.three{grid-template-columns:repeat(3,minmax(0,1fr))}}
.matrix>.row{height:100%;border-top:1px solid var(--divider-color,#8883)}
.matrix>.row .delta span{white-space:normal;overflow-wrap:anywhere}
`;
const outdoorFields = [
  ["temperature", "Temperatur|Temperature", "Temp.|Temp.", "°C"],
  ["relative", "Relative Feuchte|Relative humidity", "Rel.|RH", "%"],
  ["absolute", "Absolute Feuchte|Absolute humidity", "Abs.|AH", "g/m³"],
  ["dew", "Taupunkt|Dew point", "Taup.|Dew", "°C"],
];
const valuesOf = (v) => (Array.isArray(v) ? v : []);
const recordsOf = (v) =>
  valuesOf(v).filter((x) => x && typeof x === "object" && !Array.isArray(x));
const stationsOf = (a) =>
  recordsOf(a?.stations).filter((m) => typeof m.temp_id === "string");
function safeReadings(a) {
  const result = { ...a };
  for (const k of ["history", "issues"])
    if (k in a) result[k] = valuesOf(a[k]).filter((x) => typeof x === "string");
  for (const k of ["sources", "measurement_alerts", "stations"])
    if (k in a) result[k] = k === "stations" ? stationsOf(a) : recordsOf(a[k]);
  for (const k of ["details", "reference_details"])
    if (k in a)
      result[k] = Object.fromEntries(
        Object.entries(a[k] || {}).filter(
          ([, v]) => v && typeof v === "object",
        ),
      );
  if ("room" in a) result.room = String(a.room ?? "");
  return result;
}
function outdoorOptions(c, h) {
  const groups = Object.entries(h.states).filter(
    ([, v]) => v.attributes.lueften_reference,
  );
  const preferred =
    groups.find(([, v]) => v.attributes.lueften_preferred) || groups[0];
  const automatic =
    !c.entity && !c.entities && !c.label && (!c.view || c.view === "overview");
  let mode = c.outdoor_display;
  // Preserve visibility and the original three columns on saved cards.
  if (!mode)
    mode =
      c.view === "outdoor"
        ? "both"
        : c.outdoor === "off" || (!c.outdoor && !automatic)
          ? "off"
          : "legacy";
  if (mode === "auto")
    mode = c.outdoor !== "off" && (automatic || c.outdoor) ? "both" : "off";
  if (c.view === "outdoor" && mode === "off") mode = "both";
  const fixed = c.outdoor && !["auto", "off"].includes(c.outdoor);
  const group = fixed
    ? groups.find(([, v]) => v.attributes.lueften_reference === c.outdoor)
    : preferred;
  const a = group?.[1].attributes;
  const ids = new Map(stationsOf(a).map((m) => [m.temp_id, m]));
  const order = [
    ...new Set([...(c.outdoor_order || []), ...ids.keys()]),
  ].filter((id) => ids.has(id));
  const stations = order.map((id) => ids.get(id));
  const selected =
    mode === "custom"
      ? stations.filter((m) => c.outdoor_stations?.includes(m.temp_id))
      : mode === "reference"
        ? []
        : stations;
  const reference =
    mode === "both" ||
    mode === "reference" ||
    (mode === "custom" && !!c.outdoor_reference);
  const fields = outdoorFields.filter(([key]) =>
    c.outdoor_metrics?.length ? c.outdoor_metrics.includes(key) : key !== "dew",
  );
  return {
    mode,
    groups,
    preferred,
    group,
    fixed,
    stations,
    selected,
    reference,
    fields,
    order,
  };
}

function matchesLabel(h, c, id) {
  if (!c.label) return true;
  const ent = h.entities?.[id],
    device = h.devices?.[ent?.device_id],
    a = h.states[id]?.attributes;
  if (a?.lueften_labels?.[c.label]) return true;
  return [
    ent,
    device,
    h.areas?.[a?.area_id],
    h.areas?.[ent?.area_id || device?.area_id],
    ...(a?.history || []).slice(0, 2).flatMap((x) => {
      const e = h.entities?.[x],
        d = h.devices?.[e?.device_id];
      return [e, d, h.areas?.[e?.area_id || d?.area_id]];
    }),
  ].some((x) => x?.labels?.includes(c.label));
}

const extraReadings = [
  ["show_dew", "Taupunkt", "Dew point"],
  ["show_co2", "CO₂", "CO₂"],
  [
    "show_temp_rate",
    "Temperaturänderung pro Stunde",
    "Hourly temperature change",
  ],
  ["show_rh_rate", "Feuchteänderung pro Stunde", "Hourly humidity change"],
  [
    "show_day",
    "Temperatur heute · Min. und Max.",
    "Temperature today · min and max",
  ],
  [
    "show_day_rh",
    "Relative Feuchte heute · Min. und Max.",
    "Relative humidity today · min and max",
  ],
];
const supplyReadings = [
  ["potential", "Zuluft bei Raumtemperatur", "Supply at room temperature"],
  [
    "difference",
    "Feuchteunterschied · Raum minus Zuluft",
    "Humidity difference · room minus supply",
  ],
];
function showReading(c, a, key) {
  const value = c.room_overrides?.[a.id]?.[key] ?? c[key];
  if (value != null) return value;
  if (key === "show_dew") return passive(a);
  if (key === "show_temp_rate" || key === "show_rh_rate") return !!c.show_trend;
  if (key === "potential") return true;
  if (key === "difference") return c.view === "compact";
  return false;
}
function columnMode(c) {
  return c.columns === true
    ? "auto"
    : ["auto", "2", "3"].includes(String(c.columns))
      ? String(c.columns)
      : "1";
}
class Advisor extends HTMLElement {
  static getStubConfig() {
    return { sort: "priority", outdoor_display: "auto" };
  }
  static getConfigElement() {
    return document.createElement("lueften-editor");
  }
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this.card = el("ha-card");
    this.dialog = el("dialog");
    this.dialog.onclick = (e) => {
      if (e.target === this.dialog) {
        const r = e.target.getBoundingClientRect();
        if (
          e.clientX < r.left ||
          e.clientX > r.right ||
          e.clientY > r.bottom ||
          e.clientY < r.top
        )
          this.dialog.close();
      }
    };
    this.dialog.addEventListener("close", () => {
      if (!this.dialog.open) this.unlock();
    });
    this.shadowRoot.append(el("style", css), this.card, this.dialog);
  }
  connectedCallback() {
    this.restoreSort = () => {
      if (
        this.config &&
        this.h &&
        this.sort !== (this.config.sort || "priority")
      ) {
        this.sort = this.config.sort || "priority";
        this.hass = this.h;
      }
    };
    this.restoreSort();
    window.addEventListener("location-changed", this.restoreSort);
    window.addEventListener("popstate", this.restoreSort);
    window.addEventListener("pageshow", this.restoreSort);
  }
  disconnectedCallback() {
    this.dialog.close();
    this.unlock();
    for (const ev of ["location-changed", "popstate", "pageshow"])
      window.removeEventListener(ev, this.restoreSort);
  }
  setConfig(c) {
    this.opened?.clear();
    this.config = c;
    this.sort = c.sort || "priority";
    this.signature = null;
    if (this.h) this.hass = this.h;
  }
  getCardSize() {
    return (this.config?.view === "detail" ? 8 : 2) * (this.rows?.length || 1);
  }
  set hass(h) {
    this.h = h;
    if (!this.config) return;
    const c = this.config,
      ids =
        c.view === "outdoor"
          ? []
          : c.entity
            ? [c.entity]
            : c.entities ||
              Object.keys(h.states).filter(
                (k) => h.states[k].attributes.lueften,
              );
    const rows = ids
      .filter((id) => matchesLabel(h, c, id))
      .filter((id) => !c.exclude?.includes(id))
      .map((id) => {
        const s = h.states[id];
        return s?.attributes.lueften && labels[s.attributes.status || s.state]
          ? {
              ...safeReadings(s.attributes),
              id,
              area_icon:
                h.areas?.[s.attributes.area_id]?.icon || s.attributes.area_icon,
            }
          : {
              id,
              room: s?.attributes.friendly_name || id,
              status: "error",
              reason: "missing",
            };
      });
    const weather = outdoorOptions(c, h);
    const outside = weather.mode === "off" ? undefined : weather.group;
    const sig = JSON.stringify([
      h.language,
      rows,
      this.sort,
      outside?.[1].attributes,
      outside &&
        Object.keys(h.states).filter(
          (k) =>
            h.states[k].attributes.lueften_group_id ===
            outside[1].attributes.lueften_reference,
        ),
    ]);
    if (this.signature === sig) return;
    this.signature = sig;
    this.languageIndex = h.language?.startsWith("de") ? 0 : 1;
    this.txt = (s) => {
      const name = String(s ?? "");
      return (
        (Object.hasOwn(labels, name) ? labels[name] : name).split("|")[
          this.languageIndex
        ] || name
      );
    };
    this.num = (v, n = 1) =>
      Number.isFinite(v)
        ? v
            .toFixed(Math.min(n, 1))
            .replace(/^-0(\.0)?$/, "0$1")
            .replace(".", this.languageIndex ? "." : ",")
        : "–";
    this.pot = (v) =>
      Number.isFinite(v) ? (v > 100 ? ">100" : this.num(v)) + " %" : "–";
    const t = this.txt,
      n = this.num;
    if (this.sort === "manual") {
      const order = c.order || c.entities || [];
      const rank = (id) =>
        order.includes(id) ? order.indexOf(id) : order.length;
      rows.sort((a, b) => rank(a.id) - rank(b.id));
    } else
      rows.sort(
        (a, b) =>
          (this.sort === "humidity"
            ? (b.relative ?? -1) - (a.relative ?? -1)
            : this.sort === "priority"
              ? priority.indexOf(a.status) - priority.indexOf(b.status)
              : 0) || a.room.localeCompare(b.room),
      );
    this.rows = rows;
    this.visible = rows.filter(
      (a) =>
        !c.action ||
        (!passive(a) &&
          (a.close ||
            a.fault ||
            ["air", "extract", "short", "error"].includes(a.status))),
    );
    this.card.replaceChildren();
    if (outside) {
      if (weather.mode === "legacy") this.drawOutdoor(...outside);
      else this.drawWeather(...outside, weather);
    } else if (
      weather.mode !== "off" &&
      (weather.fixed ||
        c.view === "outdoor" ||
        (c.outdoor_display && c.outdoor_display !== "auto"))
    )
      this.card.append(
        el(
          "small",
          t("Außenreferenz nicht verfügbar|Outdoor reference unavailable"),
          "warn report",
        ),
      );
    if (
      (!outside || rows.length) &&
      (c.view || (c.entity ? "compact" : "overview")) === "overview"
    ) {
      const header = el("header"),
        select = el("select");
      select.setAttribute("aria-label", t("Sortierung|Sort"));
      for (const [k, v] of Object.entries({
        priority: "Empfehlung|Advice",
        name: "Raumname (A–Z)|Room name (A–Z)",
        humidity: "Luftfeuchtigkeit (absteigend)|Humidity (descending)",
        manual: "Eigene Reihenfolge|Custom order",
      }))
        select.add(new Option(t(v), k));
      select.value = this.sort;
      select.onchange = () => {
        this.sort = select.value;
        this.hass = this.h;
      };
      const assessed = rows.filter((a) => !passive(a));
      header.append(
        el(
          "b",
          c.title ||
            (assessed.length ? t("Lüftung|Ventilation") : t("monitor")),
        ),
      );
      if (c.show_sort !== false) header.append(select);
      this.card.append(header);
      if (c.summary !== false && assessed.length > 1) {
        const info = el("div", assessed.length + t(" Räume| rooms"), "total");
        for (const v of [
          "close",
          "running",
          "air",
          "short",
          "extract",
          "optional",
          "no",
          "avoid",
          "unneeded",
          "compare",
          "error",
        ]) {
          const count = assessed.filter((a) => this.display(a) === v).length;
          if (count)
            info.append(
              el(
                "span",
                null,
                "dot " + v + (c.color_scheme === "action" ? " invert" : ""),
              ),
              document.createTextNode(count + " " + t(v)),
            );
        }
        this.card.append(info);
      }
    }
    const refs = new Map();
    for (const a of this.visible) {
      if (
        a.reference_id &&
        a.reference_quality &&
        a.reference_quality !== "ok" &&
        a.reference_id !== outside?.[1].attributes.lueften_reference
      )
        refs.set(a.reference_id, a);
    }
    for (const a of refs.values()) {
      const button = el("button", null, "reference");
      button.append(
        this.flag(a.reference_quality === "error"),
        " " + (a.name || t("Außenreferenz|Outdoor reference")),
      );
      button.onclick = () => this.showQuality(a);
      this.card.append(button);
    }
    if (!rows.length && !outside && c.view !== "outdoor")
      this.card.append(
        el(
          "div",
          t(
            "Keine Räume für diese Karte ausgewählt|No rooms selected for this card",
          ),
          "row",
        ),
      );
    if (
      c.title &&
      (c.view === "detail" || c.view === "compact" || (!c.view && c.entity))
    )
      this.card.append(el("header", c.title));
    const layout = columnMode(c);
    const wrap =
      layout === "1"
        ? this.card
        : el(
            "div",
            null,
            layout === "auto"
              ? "matrix"
              : "matrix fixed" + (layout === "3" ? " three" : ""),
          );
    if (wrap !== this.card) this.card.append(wrap);
    for (const a of this.visible) {
      if (c.view === "detail") {
        const box = el("section", null, "full");
        box.append(el("header", a.room));
        this.content(a, box);
        wrap.append(box);
        continue;
      }
      const btn = el("button", null, "row"),
        left = el("div", null, "left"),
        right = el("div", null, "right");
      if (passive(a)) {
        btn.classList.add("neutral");
        left.append(el("b", a.room));
        if (a.vent) left.append(el("strong", t(ventText[a.vent.state])));
      } else
        left.append(
          el("b", a.room),
          el(
            "strong",
            this.display(a) !== a.status
              ? t(this.display(a))
              : a.status === "compare"
                ? t(a.reason)
                : a.status === "optional" && a.profile === "extract"
                  ? t("Abluft nach Bedarf|Optional extraction")
                  : t(a.status) + this.timing(a),
          ),
        );
      const show = (key) => showReading(c, a, key);
      const add = (value, id) => {
        const line = el("small", value);
        if (id) this.bind(line, id);
        left.append(line);
      };
      if (show("show_dew") && Number.isFinite(a.dew))
        add(t("Taupunkt |Dew point ") + n(a.dew) + " °C", a.measures?.dew);
      if (show("show_co2") && Number.isFinite(a.co2))
        add("CO₂ " + n(a.co2, 0) + " ppm", a.measures?.co2);
      if (show("show_temp_rate") && Number.isFinite(a.temp_rate))
        add(n(a.temp_rate) + " °C/h");
      if (show("show_rh_rate") && Number.isFinite(a.rh_rate))
        add(n(a.rh_rate) + t(" %-Pkt./h| pp/h"));
      for (const [key, values, unit] of [
        ["show_day", a.today, " °C"],
        ["show_day_rh", a.today_r, " %"],
      ]) {
        if (show(key) && values?.length === 2 && values.every(Number.isFinite))
          add(t("Heute |Today ") + values.map((v) => n(v)).join(" – ") + unit);
      }
      if (show("potential") && !passive(a) && a.name && a.status !== "error")
        left.append(
          el(
            "small",
            a.name +
              " · " +
              this.pot(a.potential) +
              t(" bei Raumtemperatur| at room temperature"),
          ),
        );
      if (
        show("difference") &&
        !passive(a) &&
        a.status !== "error" &&
        Number.isFinite(a.difference)
      ) {
        const diff = el("small", null, "delta");
        const [abs, rel] = this.deltas(a, a);
        diff.title = t(
          "Feuchteunterschied · Raum minus Zuluft|Humidity difference · room minus supply",
        );
        diff.append(el("span", "Δ " + (a.name ? a.name + " " : "") + abs));
        if (rel) diff.append(el("span", "· " + rel));
        diff.setAttribute(
          "aria-label",
          diff.title + " " + abs + " " + (rel || ""),
        );
        left.append(diff);
      }
      if (a.close || a.cooling_now || a.co2_high || a.spike_now)
        left.append(el("small", t(a.close_reason || a.reason)));
      const local =
        a.status === "error" ||
        (a.confirmation_blocked && a.reference_quality !== "limited") ||
        a.measurement_alerts?.some(
          (x) => !a.reference_id || !x.id || !a.reference_details?.[x.id],
        ) ||
        a.issues?.length ||
        a.partial;
      right.append(
        el("b", n(a.temperature) + " °C"),
        el("small", n(a.relative) + " %"),
        el("small", n(a.absolute) + " g/m³", "absolute"),
      );
      right.lastChild.title = t(
        "Absolute Luftfeuchtigkeit im Raum|Room absolute humidity",
      );
      const symbol = el("span", null, "symbol");
      symbol.append(this.symbol(a));
      if (local) {
        const flag = this.flag(a.status === "error");
        flag.onclick = (e) => {
          e.stopPropagation();
          this.showQuality(a);
        };
        symbol.append(flag);
      }
      btn.append(symbol);
      Array.from(right.children).forEach((node, i) => {
        this.addTrend(node, a, i);
        this.bind(node, this.roomLink(a, i));
      });
      btn.append(left, right);
      if (c.popup === false) {
        btn.style.cursor = "default";
        btn.tabIndex = -1;
      } else btn.onclick = () => this.go(a);
      wrap.append(btn);
    }
    if (c.action && rows.length && !wrap.querySelector(".full,button.row"))
      wrap.append(el("p", t("Kein Handlungsbedarf|Nothing to do"), "total"));
    if (this.dialog.open && this.outdoorKey) {
      if (outside) this.openOutdoor(...outside, this.outdoorKey);
      else this.dialog.close();
    } else if (this.dialog.open) {
      const row = this.visible.find((a) => a.id === this.active);
      if (row) this.detail(row);
      else this.dialog.close();
    }
  }
  roomLink(a, i) {
    return (
      a.measures?.[["temperature", "relative", "absolute", "dew"][i]] ??
      (i < 2 ? a.history?.[i] : null)
    );
  }
  deltas(room, src) {
    const signed = (v) => (v >= 0.05 ? "+" : "") + this.num(v);
    const pp =
      src.relative_difference ??
      (Number.isFinite(room.relative) && Number.isFinite(src.potential)
        ? room.relative - src.potential
        : null);
    return [
      signed(src.difference) + " g/m³",
      Number.isFinite(pp) ? signed(pp) + this.txt(" %-Pkt.| pp") : null,
    ];
  }
  stations(a) {
    return a.stations || [];
  }
  outdoorLinks(id, a) {
    const ref = { temperature: id },
      station = new Map();
    for (const [eid, v] of Object.entries(this.h.states)) {
      const x = v.attributes;
      if (x.lueften_group_id !== a.lueften_reference) continue;
      if (x.lueften_station) station.set(x.lueften_station, eid);
      else if (x.lueften_metric) ref[x.lueften_metric] = eid;
    }
    return (m) =>
      m === a
        ? ref
        : {
            temperature: m.temp_id,
            relative: m.rh_id,
            absolute: m.abs_id || station.get(m.temp_id),
          };
  }
  drawWeather(id, s, options) {
    const a = safeReadings(s.attributes),
      c = this.config,
      t = this.txt;
    const { reference, selected, mode } = options;
    const links = this.outdoorLinks(id, a);
    const title =
      (c.view === "outdoor" ? c.title : c.outdoor_title) ||
      t("Draußen|Outside");
    const block = el("section", null, "weather");
    const heading = el("div", null, "weather-head");
    const name = el("b", title);
    const open = (key, quality = false) => {
      this.outdoorKey = key;
      if (quality) (this.opened ??= new Map()).set(id + "outside", true);
      this.openOutdoor(id, s, key);
      this.present();
      if (quality) this.scrollToQuality();
    };
    const details = el("button", t("Details ›|Details ›"), "link");
    details.onclick = () => open(fields[0]?.[0] || "temperature");
    heading.append(name, details);
    if (a.quality && a.quality !== "ok") {
      const b = el("button", null, "weather-alert");
      b.append(this.flag(a.quality === "error"));
      b.onclick = () => open("temperature", true);
      heading.append(b);
    }
    block.append(heading);
    this.card.append(block);
    const fields = options.fields.filter(
      ([k]) =>
        k === "temperature" ||
        (reference ? a.stations : selected)?.some((m) => m.pair),
    );
    const valid = selected.filter(
      (m) => m.pair || fields.some(([k]) => k === "temperature"),
    );
    if (!fields.length || (!reference && !valid.length)) {
      block.append(
        el(
          "small",
          t(
            "Keine passenden Messwerte ausgewählt. Prüfe die Außenwerte im Karteneditor.|No matching readings selected. Check outdoor settings in the card editor.",
          ),
        ),
      );
      return;
    }
    const measurement = (m, f, full) => {
      const [key, label, , unit] = f;
      if (m !== a && !m.pair && key !== "temperature") return el("span");
      const value = this.num(m[key]),
        eid = links(m)[key];
      const node = el(
        "span",
        value + (full ? " " + unit : ""),
        "weather-value",
      );
      const sensor =
        m === a ? eid : key === "temperature" ? m.temp_id : m.rh_id || m.abs_id;
      const desc =
        (m === a ? a.group : m.tag) +
        " · " +
        t(label) +
        " " +
        value +
        " " +
        unit;
      node.setAttribute("aria-label", desc);
      if (eid) this.bind(node, eid, sensor);
      else {
        const fallback = () => open(key);
        this.bind(node, null, sensor, fallback);
        node.title = t(
          "Berechneter Wert · Messquellen anzeigen|Calculated value · show sources",
        );
      }
      return node;
    };
    const table = (parent, items) => {
      if (!items.length) return;
      const grid = el("div", null, "weather-table");
      grid.style.setProperty("--count", fields.length);
      grid.classList.toggle("four", fields.length === 4);
      const head = el("div", null, "weather-row weather-labels");
      head.append(el("small", t("Messstelle|Station")));
      for (const [key, label, short, unit] of fields) {
        const column = el("button", t(short));
        column.append(el("small", unit));
        column.title = t(label);
        column.onclick = () => open(key);
        head.append(column);
      }
      grid.append(head);
      for (const m of items) {
        const row = el("div", null, "weather-row" + (m === a ? " is-ref" : ""));
        const name = el("span", m === a ? a.group : m.tag, "weather-name");
        const reports =
          m === a
            ? []
            : [m.temp_id, m.rh_id, m.abs_id]
                .filter(Boolean)
                .map((e) => a.details?.[e]);
        if (reports.some((x) => x?.issue || x?.skew)) {
          const warning = el("button", null, "weather-alert");
          warning.append(
            this.flag(
              !Number.isFinite(m.temperature) ||
                (m.pair && !Number.isFinite(m.absolute)),
            ),
          );
          warning.onclick = () => {
            open("temperature", true);
            const target = [...this.dialog.querySelectorAll(".note")].find(
              (node) => node.dataset.station === m.temp_id,
            );
            if (target)
              this.dialog.scrollTop +=
                target.getBoundingClientRect().top -
                this.dialog.querySelector("header").getBoundingClientRect()
                  .bottom -
                8;
          };
          name.append(warning);
        }
        row.append(name);
        for (const f of fields) row.append(measurement(m, f, false));
        grid.append(row);
      }
      parent.append(grid);
    };
    if (reference && (c.outdoor_expand !== false || !valid.length)) {
      name.append(
        el(
          "small",
          a.group + (a.backup ? t(" · Ersatz aktiv| · Backup active") : ""),
        ),
      );
      const values = el("div", null, "weather-values");
      values.style.setProperty("--count", fields.length);
      for (const f of fields) {
        const tile = el("div");
        tile.append(el("small", t(f[1])), measurement(a, f, true));
        values.append(tile);
      }
      block.append(values);
      if (valid.length) {
        const fold = el("details"),
          key = id + "/stations";
        fold.open = this.opened?.get(key) ?? false;
        fold.append(
          el(
            "summary",
            valid.length +
              t(valid.length === 1 ? " Messstelle| station" : " Messstellen"),
          ),
        );
        fold.ontoggle = () => {
          if (fold.isConnected) (this.opened ??= new Map()).set(key, fold.open);
        };
        table(fold, valid);
        block.append(fold);
      }
    } else table(block, reference ? [a, ...valid] : valid);
    if (
      mode === "custom" &&
      c.outdoor_stations?.some((e) => !options.order.includes(e))
    )
      block.append(
        el(
          "small",
          t(
            "Ausgewählte Messstelle nicht verfügbar.|Selected station unavailable.",
          ),
          "warn",
        ),
      );
  }
  drawOutdoor(id, s) {
    const t = this.txt,
      n = this.num,
      a = safeReadings(s.attributes);
    const heading = el("header");
    heading.append(el("b", t("Draußen|Outside")), el("small", a.group));
    if (a.backup)
      heading
        .querySelector("small")
        .append(" · " + t("Ersatz aktiv|Backup active"));
    if (a.quality && a.quality !== "ok") {
      const button = el("button");
      button.append(this.flag(a.quality === "error"));
      button.onclick = () => {
        (this.opened ??= new Map()).set(id + "outside", true);
        this.outdoorKey = "temperature";
        this.openOutdoor(id, s, this.outdoorKey);
        this.present();
        this.scrollToQuality();
      };
      heading.append(button);
    }
    this.card.append(heading);
    const wrap = el("div", null, "outdoor");
    for (const [key, title, short, unit] of this.metrics()) {
      const btn = el("button");
      btn.type = "button";
      btn.setAttribute("aria-label", t(title));
      btn.append(el("b", t(title), "wide"), el("b", t(short), "narrow"));
      if (key !== "temperature" && !a.stations?.some((m) => m.pair))
        btn.append(el("small", "–"));
      for (const row of this.stations(a)) {
        if (key !== "temperature" && !row.pair) continue;
        btn.append(el("small", row.tag + ": " + n(row[key]) + " " + unit));
      }
      btn.onclick = () => {
        this.outdoorKey = key;
        this.openOutdoor(id, s, key);
        this.present();
      };
      wrap.append(btn);
    }
    this.card.append(wrap);
  }
  metrics() {
    return [
      ["temperature", "Temperatur|Temperature", "Temp.|Temp.", "°C"],
      [
        "relative",
        "Luftfeuchtigkeit|Humidity",
        "Rel. Feuchte|Rel. humid.",
        "%",
      ],
      [
        "absolute",
        "Abs. Luftfeuchtigkeit|Absolute humidity",
        "Abs. Feuchte|Abs. humid.",
        "g/m³",
      ],
    ];
  }
  async openOutdoor(id, s, key) {
    if (!this.dialog.open) this.opened?.delete(id + "/" + key);
    const a = safeReadings(s.attributes),
      d = this.dialog,
      t = this.txt,
      n = this.num,
      [, title, , unit] = outdoorFields.find((x) => x[0] === key);
    const links = this.outdoorLinks(id, a);
    const header = el("header"),
      x = el("button", "×");
    x.onclick = () => d.close();
    x.setAttribute("aria-label", t("Schließen|Close"));
    const heading =
      ((this.config.view === "outdoor"
        ? this.config.title
        : this.config.outdoor_title) || t("Draußen|Outside")) +
      " · " +
      t(title);
    header.append(el("b", heading), x);
    delete d.dataset.anchor;
    d.setAttribute("aria-label", heading);
    const content = el("div", null, "detail"),
      entities = [];
    if (a.stations?.some((m) => m.pair)) {
      const picker = el("select", null, "weather-picker");
      picker.setAttribute("aria-label", t("Messgröße wechseln|Switch metric"));
      for (const [metric, label] of outdoorFields)
        picker.add(new Option(t(label), metric));
      picker.value = key;
      picker.onchange = () => {
        this.outdoorKey = picker.value;
        this.openOutdoor(id, this.h.states[id] || s, picker.value);
        d.scrollTop = 0;
      };
      content.append(picker);
    }
    const row = (name, value, eid, status, device) => {
      const line = el("div", null, "pair");
      line.append(el("span", name), el("b", n(value) + " " + unit));
      this.bind(line.lastChild, eid, device || eid);
      if (status) line.firstChild.append(el("small", status));
      if (device) line.firstChild.append(this.sensorButton(device));
      content.append(line);
      if (eid && this.h.states[eid]) entities.push({ entity: eid, name });
    };
    for (const m of this.stations(a)) {
      if (key !== "temperature" && !m.pair) {
        const note = el(
          "small",
          m.tag + " · " + t("Nur Temperatur|Temperature only"),
        );
        content.append(note);
        continue;
      }
      const eid = links(m)[key];
      const temperature = key === "temperature";
      const sensor = temperature ? m.temp_id : m.rh_id || m.abs_id;
      const used = (temperature ? a.used_temperature : a.used_humidity) || [];
      const method = temperature ? a.method : a.humidity_method;
      const status = a.group_blocked
        ? t("Gesperrt|Blocked")
        : !Number.isFinite(m[key])
          ? t("Kein gültiger Messwert|No valid reading")
          : used.includes(sensor)
            ? t("Verwendet|Used")
            : method === "primary" || method === "paired_mean"
              ? t("Reserve|Standby")
              : t("Nicht verwendet|Excluded");
      row(m.tag, m[key], eid, status, sensor);
    }
    row(a.group, a[key], links(a)[key]);
    if (key === "dew")
      content.append(
        el(
          "small",
          t(
            "Aus Temperatur und Luftfeuchte berechnet. Verlauf nur bei aktiver Taupunkt-Entität.|Calculated from temperature and humidity. History requires an enabled dew point entity.",
          ),
        ),
      );
    else content.append(el("small", this.method(a, key)));
    if (key === "relative")
      content.append(
        el(
          "small",
          t(
            "Aus absoluter Feuchte und Referenztemperatur berechnet.|Calculated from absolute humidity and reference temperature.",
          ),
        ),
      );
    const notes = el("details");
    notes.append(
      el("summary", t("Messqualität und Geräte|Sensor quality and devices")),
    );
    if (a.backup)
      content.append(el("small", t("Ersatzsensor aktiv|Backup active")));
    if (a.quality && a.quality !== "ok")
      content.append(el("p", this.impact(a), "notice warn"));
    if (
      a.group_gap &&
      (a.group_blocked ||
        !Object.values(a.details || {}).some((x) => x.skew === a.group_gap))
    )
      notes.append(
        el(
          "p",
          t("Zeitabstand zwischen Messstellen · |Gap between stations · ") +
            n(a.group_gap, 0) +
            t(
              a.group_blocked
                ? " min · gesperrt| min · blocked"
                : " min · nur zur Information| min · for information only",
            ),
        ),
      );
    for (const m of this.stations(a)) {
      const seen = new Set();
      for (const [metric, sensor] of [
        [0, m.temp_id],
        [1, m.rh_id],
        [2, m.abs_id],
      ]) {
        if (!sensor) continue;
        const x = a.details?.[sensor] || {};
        const item = el("div", null, "note");
        item.dataset.station = m.temp_id;
        item.append(el("b", m.tag + " · " + t(this.metrics()[metric][1])));
        if (Number.isFinite(x.age))
          item.append(
            el(
              "small",
              t("Letzte Meldung vor |Last report ") +
                n(x.age, 0) +
                t(" min| min ago"),
            ),
          );
        if (x.issue && x.issue !== "skew")
          item.append(el("small", t(x.issue), "warn"));
        if (x.skew && !seen.has(x.skew)) {
          item.append(
            el(
              "small",
              t(
                "Abstand zwischen Temperatur und Feuchte · |Gap between temperature and humidity · ",
              ) +
                n(x.skew, 0) +
                " min",
              "warn",
            ),
          );
          seen.add(x.skew);
        }
        item.append(this.sensorButton(sensor));
        notes.append(item);
      }
    }
    notes.className = "quality";
    content.append(notes);
    notes.open = this.opened?.get(id + "outside") || false;
    notes.ontoggle = () => {
      if (notes.isConnected)
        (this.opened ??= new Map()).set(id + "outside", notes.open);
    };
    const hours = Number(this.config.hours) || 12,
      chartBox = el("div");
    const graph = el("details");
    const graphKey = id + "/" + key;
    const state = this.historyState({ id: graphKey });
    graph.open =
      this.opened?.get(graphKey) ?? (this.mode() === "auto" || state.open);
    graph.append(
      el("summary", t("Letzte |Last ") + hours + t(" Stunden| hours")),
      chartBox,
    );
    if (entities.length && this.mode() !== "hidden") content.append(graph);

    const scroll = d.open ? d.scrollTop : 0;
    graph.dataset.history = JSON.stringify([
      graphKey,
      entities,
      hours,
      this.mode(),
      this.languageIndex,
    ]);
    if (this.updateDialog(header, content)) return;
    d.scrollTop = scroll;
    if (!entities.length || this.mode() === "hidden") return;
    const draw = async () => {
      if (!graph.open || chartBox.childElementCount || chartBox.dataset.loading)
        return;
      chartBox.dataset.loading = "true";
      try {
        const helpers = await window.loadCardHelpers();
        const chart = helpers.createCardElement({
          type: "history-graph",
          entities,
          hours_to_show: hours,
        });
        chart.hass = this.h;
        graph.historyCard = chart;
        chartBox.append(chart);
      } catch {
        const link = el("button", t("Messwert öffnen|Open reading"));
        link.onclick = () => this.openEntity(entities[0].entity);
        chartBox.append(link);
      }
    };
    graph.ontoggle = () => {
      if (!graph.isConnected) return;
      (this.opened ??= new Map()).set(graphKey, graph.open);
      state.remember(graph.open);
      draw();
    };
    await draw();
  }
  symbol(a) {
    const invert = this.config.color_scheme === "action" && !passive(a);
    const classic = this.config.room_symbols === false;
    if (classic && !passive(a))
      return el(
        "span",
        null,
        "dot " + this.display(a) + (invert ? " invert" : ""),
      );
    const badge = el("span", null, classic ? "badge plain" : "badge");
    if (invert) badge.classList.add("invert");
    badge.dataset.state =
      a.status === "error"
        ? "error"
        : a.vent
          ? {
              normal: "air",
              rising: "optional",
              falling: "running",
              limited: "optional",
              elevated: "optional",
              slow: "avoid",
              high: "avoid",
            }[a.vent.state] || "monitor"
          : passive(a)
            ? "monitor"
            : this.display(a);
    badge.setAttribute("aria-hidden", "true");
    const icon = el("ha-icon");
    const name = String(a.room || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
    const fallback = [
      [/schlaf|gastezimmer|bedroom/, "bed"],
      [/wohnzimmer|living room/, "sofa"],
      [/kinderzimmer|nursery/, "teddy-bear"],
      [/kuche|kueche|kitchen/, "silverware-fork-knife"],
      [/bad|bathroom|dusche/, "shower"],
      [/garage/, "garage"],
      [/heizung|boiler/, "radiator"],
      [/hwr|hauswirtschaft|laundry/, "washing-machine"],
      [/speise|vorrat|pantry/, "food-apple"],
      [/keller|basement/, "home-floor-b"],
      [/eingang|diele|flur|hallway/, "door"],
      [/buro|buero|office/, "desk"],
      [/werkstatt|workshop/, "tools"],
      [/abstell|storage/, "package-variant-closed"],
    ].find(([re]) => re.test(name));
    icon.setAttribute(
      "icon",
      a.area_icon ||
        (a.vent ? "mdi:fan" : null) ||
        "mdi:" + (fallback?.[1] || "thermometer"),
    );
    badge.append(icon);
    return badge;
  }
  friendly(id) {
    if (!id) return "";
    return (
      this.h.states[id]?.attributes?.friendly_name ||
      String(id ?? "")
        .split(".")
        .at(-1)
        .replaceAll("_", " ")
    );
  }
  notices(a) {
    const t = this.txt,
      result = new Set(),
      reports = { ...a.details, ...a.reference_details };
    for (const x of a.measurement_alerts || []) {
      if (reports[x.id]) continue;
      result.add(
        [x.name, this.friendly(x.id), t(x.reason)].filter(Boolean).join(" · "),
      );
    }
    for (const raw of a.issues || []) {
      const parts = raw.split(" · "),
        key = parts.pop(),
        name = parts.join(" · ");
      if (
        reports[name] ||
        a.measurement_alerts?.some((x) => x.name === name || x.id === name) ||
        (key === "skew" && a.reference_gap)
      )
        continue;
      result.add(
        [
          name.includes(".") ? this.friendly(name) : name,
          labels[key] ? t(key) : t("Messquelle prüfen|Check sensor"),
        ]
          .filter(Boolean)
          .join(" · "),
      );
    }
    return [...result];
  }
  addTrend(node, a, i) {
    if (this.config.trend_arrows === false || a.status === "error") return;
    const rate = [a.temp_rate, a.rh_rate, a.ah_rate][i];
    if (!Number.isFinite(rate)) return;
    const threshold = (a.trend_limits || [1, 3, 0.6])[i];
    const dir = Math.abs(rate) < threshold ? 0 : Math.sign(rate);
    const arrow = el("span", null, "trend");
    arrow.dataset.direction = String(dir);
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", "0 0 16 16");
    svg.setAttribute("aria-hidden", "true");
    const path = document.createElementNS(svg.namespaceURI, "path");
    path.setAttribute("d", "M2 8H14M9 3L14 8L9 13");
    path.setAttribute("stroke", "currentColor");
    path.setAttribute("stroke-width", "1.7");
    path.setAttribute("stroke-linecap", "round");
    path.setAttribute("stroke-linejoin", "round");
    path.setAttribute("fill", "none");
    path.setAttribute("transform", "rotate(" + -dir * 45 + " 8 8)");
    svg.append(path);
    arrow.append(svg);
    arrow.title =
      this.txt(
        dir === 1
          ? "Steigend|Rising"
          : dir === -1
            ? "Fallend|Falling"
            : "Stabil|Stable",
      ) +
      " · " +
      this.num(rate) +
      [" °C/h", this.txt(" %-Pkt./h| pp/h"), " g/m³/h"][i];
    arrow.setAttribute("role", "img");
    arrow.setAttribute("aria-label", arrow.title);
    node.append(arrow);
  }
  display(a) {
    return a.status === "error"
      ? "error"
      : a.close
        ? "close"
        : a.opened
          ? "running"
          : a.status;
  }
  present() {
    const d = this.dialog;
    if (d.open) return;
    this.unlock();
    const lock = (this.lock = new AbortController());
    const options = { signal: lock.signal, capture: true, passive: false };
    // HA can scroll inside a shadow host, independently of the document.
    const scrollers = new Set([document.scrollingElement]);
    for (
      let node = this;
      node;
      node = node.assignedSlot || node.parentElement || node.getRootNode().host
    ) {
      if (
        node.scrollHeight > node.clientHeight &&
        /^(scroll|auto|overlay)$/.test(getComputedStyle(node).overflowY)
      )
        scrollers.add(node);
    }
    for (const node of scrollers) {
      if (!node) continue;
      const style = node.style,
        old = style.overflowY,
        priority = style.getPropertyPriority("overflow-y");
      style.setProperty("overflow-y", "hidden", "important");
      lock.signal.addEventListener(
        "abort",
        () => {
          if (
            style.overflowY === "hidden" &&
            style.getPropertyPriority("overflow-y") === "important"
          )
            style.setProperty("overflow-y", old, priority);
        },
        { once: true },
      );
    }
    let y;
    const intercept = (e) => {
      if (e.touches?.length > 1 || e.ctrlKey) return;
      const point = e.touches?.[0] || e,
        rect = d.getBoundingClientRect();
      const next = e.touches?.[0]?.clientY;
      const dy = e.type === "wheel" ? e.deltaY : y - next;
      if (next != null) y = next;
      if (
        !e.composedPath().includes(d) ||
        point.clientX < rect.left ||
        point.clientX > rect.right ||
        point.clientY < rect.top ||
        point.clientY > rect.bottom ||
        d.scrollHeight <= d.clientHeight ||
        (dy < 0 && d.scrollTop <= 0) ||
        (dy > 0 && d.scrollTop + d.clientHeight >= d.scrollHeight - 1)
      ) {
        if (e.cancelable) e.preventDefault();
      }
    };
    window.addEventListener("touchstart", (e) => (y = e.touches[0]?.clientY), {
      ...options,
      passive: true,
    });
    for (const ev of ["wheel", "touchmove"])
      window.addEventListener(ev, intercept, options);
    for (const ev of ["popstate", "location-changed"])
      window.addEventListener(ev, () => d.close(), options);
    try {
      d.showModal();
    } catch (error) {
      this.unlock();
      throw error;
    }
    d.scrollTop = 0;
  }
  unlock() {
    this.lock?.abort();
    this.lock = null;
  }
  openEntity(id) {
    if (!id) return;
    this.dialog.close();
    this.unlock();
    this.dispatchEvent(
      new CustomEvent("hass-more-info", {
        detail: { entityId: id },
        bubbles: true,
        composed: true,
      }),
    );
  }
  async device(id) {
    let device = this.h.entities?.[id]?.device_id;
    if (!device && this.h.callWS) {
      try {
        device = (
          await this.h.callWS({
            type: "config/entity_registry/get",
            entity_id: id,
          })
        )?.device_id;
      } catch {}
    }
    if (!this.isConnected) return;
    if (!device) return this.openEntity(id);
    this.dialog.close();
    this.unlock();
    history.pushState(
      null,
      "",
      "/config/devices/device/" + encodeURIComponent(device),
    );
    window.dispatchEvent(
      new CustomEvent("location-changed", { detail: { replace: false } }),
    );
  }
  bind(node, id, device = id, fallback = null) {
    if (!node || (!id && !fallback)) return;
    if (id) node.dataset.entity = id;
    const activate = () => (id ? this.openEntity(id) : fallback());
    node.classList.add("reading");
    node.tabIndex = 0;
    node.setAttribute("role", "button");
    node.title = this.txt(
      "Antippen für Verlauf · Halten für Gerät|Tap for history · Hold for device",
    );
    let timer,
      held = false,
      x,
      y;
    const cancel = () => clearTimeout(timer);
    node.onpointerdown = (e) => {
      cancel();
      held = false;
      if (e.button !== 0 || e.isPrimary === false) return;
      x = e.clientX;
      y = e.clientY;
      timer = setTimeout(() => {
        if (node.isConnected) {
          held = true;
          if (device) this.device(device);
          else activate();
        }
      }, 550);
    };
    node.onpointermove = (e) => {
      if (Math.hypot(x - e.clientX, y - e.clientY) > 9) cancel();
    };
    node.onpointerleave = node.onpointerup = node.onpointercancel = cancel;
    node.oncontextmenu = (e) => e.preventDefault();
    node.onclick = (e) => {
      e.stopPropagation();
      cancel();
      if (!held) activate();
      held = false;
    };
    node.onkeydown = (e) => {
      if ([" ", "Enter"].includes(e.key)) {
        e.preventDefault();
        e.stopPropagation();
        if (!e.repeat) activate();
      }
    };
  }
  sensorButton(id) {
    const button = el(
      "button",
      this.txt(
        this.h.entities?.[id]?.device_id
          ? "Gerät öffnen|Open device"
          : "Zum Sensor|Open sensor",
      ),
      "link",
    );
    button.onclick = () => this.device(id);
    return button;
  }
  mode() {
    return (
      this.config.history_mode ??
      (this.config.history_open == null
        ? "auto"
        : this.config.history_open
          ? "open"
          : "closed")
    );
  }
  historyState(a) {
    const key = "lueften:history:" + a.id;
    let open = this.mode() === "open" || (this.mode() === "auto" && passive(a));
    if (this.mode() === "remember") {
      try {
        open = localStorage.getItem(key) === "1";
      } catch {}
    }
    return {
      open,
      remember: (value) => {
        if (this.mode() === "remember")
          try {
            localStorage.setItem(key, value ? "1" : "0");
          } catch {}
      },
    };
  }
  scrollToQuality() {
    const node = this.dialog.querySelector(".quality");
    if (node)
      this.dialog.scrollTop +=
        node.getBoundingClientRect().top -
        (this.dialog.dataset.anchor === "bottom"
          ? this.dialog.getBoundingClientRect().top
          : this.dialog.querySelector("header").getBoundingClientRect()
              .bottom) -
        8;
  }
  showQuality(a) {
    (this.opened ??= new Map()).set(a.id + "statspopup", true);
    this.go(a);
    this.scrollToQuality();
  }
  go(a, step = 0) {
    const current = this.visible.findIndex((v) => v.id === a.id);
    const item =
      this.visible[
        (current + step + this.visible.length) % this.visible.length
      ];
    if (!item) return;
    this.active = item.id;
    this.outdoorKey = null;
    this.opened?.delete(item.id + "historypopup");
    this.detail(item);
    this.present();
    this.dialog.scrollTop = 0;
    if (step)
      this.dialog
        .querySelector(step > 0 ? ".next" : ".prev")
        ?.focus({ preventScroll: true });
  }
  timing(a) {
    const span = a.learning?.range;
    if (
      !Array.isArray(span) ||
      span.length !== 2 ||
      !span.every(Number.isFinite) ||
      a.opened ||
      a.close ||
      !["short", "air"].includes(a.status)
    )
      return "";
    return (
      this.txt(" · ca. | · approx. ") +
      (span[0] === span[1] ? span[0] : span.join("–")) +
      " min"
    );
  }
  since(ts, prefix = true) {
    if (!ts) return "";
    const now = new Date(),
      date = new Date(ts * 1000),
      yesterday = new Date(now);
    yesterday.setDate(now.getDate() - 1);
    const lang = this.languageIndex ? "en-GB" : "de-DE";
    const day =
      date.toDateString() === now.toDateString()
        ? ""
        : date.toDateString() === yesterday.toDateString()
          ? this.txt("gestern, |yesterday, ")
          : date.toLocaleDateString(lang) + ", ";
    return (
      (prefix ? this.txt("seit |since ") : "") +
      day +
      date.toLocaleTimeString(lang, {
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
      }) +
      (this.languageIndex ? "" : " Uhr")
    );
  }
  flag(error) {
    const b = el("span", "!", "issue" + (error ? " severe" : ""));
    b.title = this.txt(
      error
        ? "Messwert fehlt oder ist ungültig|Missing or invalid reading"
        : "Hinweis zur Messqualität|Sensor quality notice",
    );
    b.setAttribute("aria-label", b.title);
    return b;
  }
  impact(a) {
    return this.txt(
      a.status === "error" || a.quality === "error"
        ? "Keine verlässliche Bewertung möglich.|Assessment unavailable."
        : a.confirmation_blocked
          ? "Keine neue Lüftungsfreigabe für Automationen.|No new ventilation approval for automations."
          : a.partial || a.backup || a.reference_backup
            ? "Berechnung mit verfügbaren Messwerten.|Using available readings."
            : "Hinweis · Berechnung weiterhin möglich.|Notice · calculation still available.",
    );
  }
  method(a, key) {
    const t = this.txt;
    const method = key === "temperature" ? a.method : a.humidity_method;
    return t(
      {
        primary: "Erste verfügbare Messstelle|First available station",
        auto: "Automatisch · abweichende Werte werden geprüft|Automatic · checks for outliers",
        mean: "Mittelwert · alle Werte zählen gleich|Mean · equal weights",
        weighted: "Gewichteter Mittelwert|Weighted mean",
        median: "Median · mittlerer Wert|Median · middle value",
        maximum: "Höchster Wert|Highest value",
        paired_mean:
          "Mittel der Messstellen mit Feuchtefühler · sonst Ersatz|Mean of paired stations · fallback if unavailable",
      }[method] || "Referenzwert|Reference value",
    );
  }
  help(node, body) {
    const note = el("small", this.txt(body), "tip"),
      button = el("button", "ⓘ", "help");
    button.setAttribute("aria-label", this.txt("Erklärung|Explanation"));
    button.setAttribute("aria-expanded", "false");
    note.hidden = true;
    button.onclick = () => {
      note.hidden = !note.hidden;
      button.setAttribute("aria-expanded", String(!note.hidden));
    };
    node.append(button, note);
  }
  supply(src) {
    const links = { ...src.supply_measures };
    if (src.ref_id)
      for (const [id, v] of Object.entries(this.h.states)) {
        const x = v.attributes;
        if (x.lueften_reference === src.ref_id) links.temperature = id;
        else if (
          x.lueften_group_id === src.ref_id &&
          !x.lueften_station &&
          x.lueften_metric
        )
          links[x.lueften_metric] = id;
      }
    return links;
  }
  // Keep the live HA history card connected, including while its data loads.
  // Removing and reattaching it resets the graph and collapses the dialog.
  updateDialog(header, content) {
    const dialog = this.dialog;
    const current = dialog.querySelector(".detail");
    const old = current?.querySelector(":scope > details[data-history]");
    const next = content.querySelector(":scope > details[data-history]");
    if (
      !dialog.open ||
      !old ||
      !next ||
      old.dataset.history !== next.dataset.history
    ) {
      dialog.replaceChildren(header, content);
      return false;
    }
    const scroll = dialog.scrollTop;
    if (!dialog.firstElementChild.isEqualNode(header))
      dialog.firstElementChild.replaceWith(header);
    // Patch siblings in place, without touching the chart or its ancestors.
    const patch = (prev, fresh, anchor) => {
      while (prev.length > fresh.length) prev.pop().remove();
      for (const [i, node] of fresh.entries()) {
        if (!prev[i]) current.insertBefore(node, anchor);
        else if (!prev[i].isEqualNode(node)) prev[i].replaceWith(node);
      }
    };
    const previous = [...current.children],
      incoming = [...content.children];
    const i = previous.indexOf(old),
      j = incoming.indexOf(next);
    patch(previous.slice(0, i), incoming.slice(0, j), old);
    patch(previous.slice(i + 1), incoming.slice(j + 1), null);
    if (old.historyCard) old.historyCard.hass = this.h;
    dialog.scrollTop = scroll;
    return true;
  }
  detail(a) {
    const d = this.dialog,
      t = this.txt,
      n = this.num,
      scroll = d.scrollTop;
    const header = el("header"),
      close = el("button", "×");
    close.onclick = () => d.close();
    close.setAttribute("aria-label", t("Schließen|Close"));
    d.dataset.anchor =
      this.config.navigation_position === "bottom" ? "bottom" : "top";
    d.setAttribute("aria-label", a.room);
    if (this.visible.length > 1) {
      header.className = "nav";
      const nav = (step) => {
        const b = el(
          "button",
          step < 0 ? "‹" : "›",
          step < 0 ? "prev" : "next",
        );
        b.setAttribute(
          "aria-label",
          t(
            step < 0
              ? "Vorheriger Raum|Previous room"
              : "Nächster Raum|Next room",
          ),
        );
        b.onclick = () => this.go(a, step);
        return b;
      };
      header.append(nav(-1), el("b", a.room), nav(1), close);
    } else header.append(el("b", a.room), close);
    header.querySelector("b").title = a.room;
    const fragment = document.createDocumentFragment();
    this.content(a, fragment, true);
    this.updateDialog(header, fragment.firstElementChild);
    d.scrollTop = scroll;
  }
  content(a, parent, popup = false) {
    const t = this.txt,
      n = this.num;
    const d = el("section", null, "detail"),
      summary = el("div", null, "summary"),
      text = el("div"),
      grid = el("div", null, "panels");
    d.lang = this.languageIndex ? "en" : "de";
    text.append(
      el(
        "b",
        t(
          this.display(a) !== a.status
            ? this.display(a)
            : a.status === "optional" && a.profile === "extract"
              ? "Abluft nach Bedarf|Optional extraction"
              : a.status,
        ),
      ),
      el("small", t(a.close_reason || a.reason)),
    );
    text.firstChild.append(this.timing(a));
    if (a.display_since && a.status !== "error")
      text.firstChild.append(
        el("small", " · " + this.since(a.display_since), "since"),
      );
    summary.append(this.symbol(a), text);
    if (!passive(a)) d.append(summary);
    else if (a.status === "error") d.append(el("p", t(a.reason), "warn"));
    if (
      a.status !== "error" &&
      (a.fault ||
        a.issues?.length ||
        (a.reference_quality && a.reference_quality !== "ok") ||
        a.confirmation_blocked)
    )
      d.append(el("small", this.impact(a), "warn notice"));
    d.append(grid);
    parent.append(d);
    const panel = (name) => {
      const box = el("div", null, "panel");
      box.append(el("h4", name));
      grid.append(box);
      return box;
    };
    const pair = (box, key, val) => {
      const row = el("div", null, "pair");
      row.append(el("span", t(key)), el("span", val));
      if (key.startsWith("Taupunkt"))
        this.help(
          row.firstChild,
          "Ab dieser Temperatur kann Wasser auf kalten Flächen kondensieren.|Water can condense on surfaces at or below this temperature.",
        );
      if (key.startsWith("Absolute Feuchte|"))
        this.help(
          row.firstChild,
          "Wasserdampf pro Kubikmeter Luft.|Water vapour per cubic metre of air.",
        );
      if (key.startsWith("Bei Raumtemperatur"))
        this.help(
          row.firstChild,
          "So feucht wäre die Zuluft bei deiner Raumtemperatur. In Klammern steht Raum minus Zuluft. Plus bedeutet trockenere Zuluft.|Supply humidity at room temperature. Brackets show room minus supply. Positive means drier supply.",
        );
      box.append(row);
    };
    const metric = (name, value, unit, limits, target) => {
      const box = el("div");
      box.append(
        el("small", t(name)),
        el("div", n(value) + " " + unit, "metric"),
      );
      if (limits && Number.isFinite(value)) {
        const [lo, hi] = limits;
        const pct = (v) =>
          Math.min(100, Math.max(0, (100 * (v - lo)) / (hi - lo))) + "%";
        const bar = el("div", null, "track"),
          pin = el("span", null, "pin"),
          tick = el("span", null, "tick");
        pin.style.left = pct(value);
        tick.style.left = pct(target);
        bar.append(tick, pin);
        box.append(bar);
        bar.title =
          n(lo) +
          " – " +
          n(hi) +
          " " +
          unit +
          " · " +
          t("Ziel |Target ") +
          n(target) +
          " " +
          unit;
        if (this.config.show_targets)
          box.append(
            el("small", n(lo) + " – " + n(hi) + " " + unit),
            el("small", t("Ziel |Target ") + n(target) + " " + unit),
          );
      }
      return box;
    };
    const extremes = (tile, range, unit) => {
      if (!range?.every(Number.isFinite)) return;
      const line = el("small", null, "extremes");
      line.append(
        el("span", t("Heute|Today")),
        el("span", "↓ " + n(range[0]) + " · ↑ " + n(range[1]) + " " + unit),
      );
      line.setAttribute(
        "aria-label",
        t("Heute Minimum |Minimum today ") +
          n(range[0]) +
          unit +
          t(", Maximum |, maximum ") +
          n(range[1]) +
          unit,
      );
      tile.append(line);
    };
    const climate = (
      box,
      temp,
      rh,
      ah,
      room,
      links = a.measures || {},
      diff = null,
    ) => {
      const tiles = el("div", null, "tiles");
      tiles.append(
        metric(
          "Temperatur|Temperature",
          temp,
          "°C",
          room && a.temperature_limits,
          a.target_temperature,
        ),
        metric(
          "Rel. Feuchte|Rel. humidity",
          rh,
          "%",
          room && a.humidity_limits,
          a.target_humidity,
        ),
      );
      if (room) {
        extremes(tiles.children[0], a.today, "°C");
        extremes(tiles.children[1], a.today_r, "%");
      }
      box.append(tiles);
      for (const [i, key] of ["temperature", "relative"].entries())
        this.bind(
          tiles.children[i].querySelector(".metric"),
          room ? this.roomLink(a, i) : links[key],
        );
      pair(
        box,
        "Absolute Feuchte|Absolute humidity",
        n(ah) + " g/m³" + (diff ? " (" + diff + ")" : ""),
      );
      this.bind(box.lastChild.lastChild, links.absolute);
    };
    const room = panel(t("Raumklima|Indoor climate"));
    if (passive(a)) {
      const tiles = el("div", null, "station");
      [
        ["Temperatur|Temperature", a.temperature, "°C"],
        ["Rel. Feuchte|Rel. humidity", a.relative, "%"],
        ["Abs. Feuchte|Abs. humidity", a.absolute, "g/m³"],
        ["Taupunkt|Dew point", a.dew, "°C"],
      ].forEach(([name, val, unit], i) => {
        const tile = metric(name, val, unit);
        if (i < 3) this.addTrend(tile.lastChild, a, i);
        this.bind(tile.lastChild, this.roomLink(a, i));
        if (i === 2 || i === 3)
          this.help(
            tile.firstChild,
            i === 2
              ? "Wasserdampf pro Kubikmeter Luft.|Water vapour per cubic metre of air."
              : "Ab hier kann Wasser kondensieren.|Water can condense at this temperature.",
          );
        if (i < 2) extremes(tile, [a.today, a.today_r][i], unit);
        tiles.append(tile);
      });
      room.append(tiles);
      if (a.vent) {
        const v = a.vent;
        room.append(el("h4", t(ventText[v.state])));
        if (v.minutes != null)
          pair(room, "Seit dem Anstieg|Since rise", n(v.minutes) + " min");
        if (v.base != null)
          pair(room, "Vor dem Anstieg|Before rise", n(v.base) + " g/m³");
        if (v.inlet != null)
          pair(room, "Zuluft|Supply air", n(v.inlet) + " g/m³");
        if (v.outdoor != null)
          pair(room, "Außen|Outside", n(v.outdoor) + " g/m³");
        if (v.typical != null)
          pair(room, "Übliche Dauer|Typical duration", n(v.typical) + " min");
        if (v.vent_fan != null)
          pair(room, "Lüfter|Fan", t(v.vent_fan ? "Ein|On" : "Aus|Off"));
        if (v.vent_power != null)
          pair(room, "Leistung|Power", n(v.vent_power) + " W");
        if (v.vent_door != null)
          pair(
            room,
            "Tür|Door",
            t(v.vent_door ? "Offen|Open" : "Geschlossen|Closed"),
          );
      }
    } else {
      climate(room, a.temperature, a.relative, a.absolute, true);
      pair(room, "Taupunkt|Dew point", n(a.dew) + " °C");
      this.bind(room.lastChild.lastChild, a.measures?.dew);
    }
    if (Number.isFinite(a.surface80)) {
      pair(
        room,
        "Kritische Oberflächentemperatur (80 % rF)|Critical surface temperature (80% RH)",
        n(a.surface80) + " °C",
      );
      this.help(
        room.lastChild.firstChild,
        "Bei dieser Temperatur läge die Oberflächenfeuchte bei 80 %. Anhaltende Feuchte kann Schimmel begünstigen. Die Wandtemperatur ist unbekannt.|At this temperature surface humidity would reach 80%. Persistent moisture can favour mould. Actual surface temperature is unknown.",
      );
      this.bind(room.lastChild.lastChild, a.measures?.surface80);
    }
    if (a.fire != null) {
      const time = (v) =>
        new Date(v * 1000).toLocaleTimeString(
          this.languageIndex ? "en-GB" : "de-DE",
          {
            hour: "2-digit",
            minute: "2-digit",
          },
        );
      pair(
        room,
        "Kamin|Fireplace",
        a.fire
          ? a.deadlines?.until
            ? t("Aktiv bis |Active until ") + time(a.deadlines.until)
            : t("Aktiv|Active")
          : t("Inaktiv|Inactive"),
      );
      if (a.lock === "hard" || a.lock === "soft")
        pair(
          room,
          a.lock === "hard"
            ? "Sperre bis|Blocked until"
            : "Erhöhte Schwelle bis|Raised threshold until",
          time(a.deadlines[a.lock]),
        );
      if (a.fire_settings) {
        pair(
          room,
          "Temperaturanstieg|Temperature rise",
          a.slope == null
            ? t("Messung läuft|Collecting data")
            : n(a.slope) + " °C/h",
        );
        if (!a.fire && a.lock !== "hard")
          pair(
            room,
            "Start über|Start above",
            n(
              a.lock === "soft"
                ? a.fire_settings.override
                : a.fire_settings.rise,
            ) + " °C/h",
          );
      }
    }
    if (a.fire_pending)
      room.append(
        el(
          "small",
          t(
            "Kaminanstieg erkannt · Bestätigung läuft|Confirming fireplace rise",
          ),
        ),
      );
    if (a.co2 != null) {
      pair(room, "CO₂|CO₂", n(a.co2, 0) + " ppm");
      this.bind(room.lastChild.lastChild, a.measures?.co2);
    }
    if (a.minutes != null)
      pair(
        room,
        a.partial_session
          ? "Beobachtet seit|Observed for"
          : "Fenster offen seit|Window open for",
        n(a.minutes) + " min",
      );
    this.opened ??= new Map();
    const section = (key, title) => {
      const box = el("details"),
        id = a.id + key + (popup ? "popup" : "inline");
      box.append(el("summary", t(title)));
      d.append(box);
      const state = key === "history" ? this.historyState(a) : null;
      box.open = this.opened.get(id) ?? state?.open ?? false;
      box.ontoggle = () => {
        if (box.isConnected) {
          this.opened.set(id, box.open);
          state?.remember(box.open);
        }
      };
      return box;
    };
    (a.sources || []).forEach((src, i) => {
      const active = i === (a.active_idx ?? 0);
      const summary =
        src.count && Number.isFinite(src.difference)
          ? Math.abs(src.difference) < 0.05
            ? t("gleich feucht|same humidity")
            : n(Math.abs(src.difference)) +
              (src.difference > 0
                ? t(" g/m³ trockener| g/m³ drier")
                : t(" g/m³ feuchter| g/m³ wetter"))
          : t("Messwerte prüfen|Check readings");
      const holder = section("src" + i, "");
      holder.firstChild.textContent =
        (active ? "" : t("Vergleich · |Comparison · ")) +
        src.name +
        " · " +
        summary;
      const box = el("div", null, "panel");
      holder.append(box);
      const links = this.supply(src);
      const [abs, rel] = Number.isFinite(src.difference)
        ? this.deltas(a, src)
        : [];
      if (!src.count) {
        box.append(el("p", t(src.reason || "missing")));
        return;
      }
      climate(
        box,
        src.source_temperature,
        src.source_relative,
        src.source_absolute,
        false,
        links,
        abs,
      );
      pair(box, "Taupunkt|Dew point", n(src.source_dew) + " °C");
      this.bind(box.lastChild.lastChild, links.dew);
      pair(
        box,
        "Bei Raumtemperatur|At room temperature",
        this.pot(src.potential) + (rel ? " (" + rel + ")" : ""),
      );
      this.bind(box.lastChild.lastChild, links.potential);
      if (src.count === 2)
        box.append(
          el(
            "small",
            t("Mittelwert aus zwei Messpaaren|Average of two sensor pairs"),
          ),
        );
      if (src.partial)
        box.append(
          el("small", t("Nur ein Messpaar verfügbar|Only one pair available")),
        );
    });
    if (a.history?.length && this.mode() !== "hidden") {
      const graph = section("history", "Verlauf|History");
      graph.dataset.history = JSON.stringify([
        a.id,
        a.history,
        this.config.hours,
        this.mode(),
        this.languageIndex,
      ]);
      const draw = async () => {
        if (!graph.open || graph.childElementCount > 1) return;
        const holder = el("div");
        graph.append(holder);
        try {
          const helpers = await window.loadCardHelpers();
          if (!holder.isConnected) return;
          const entities = [...new Set(a.history)];
          const chart = helpers.createCardElement({
            type: "history-graph",
            entities,
            hours_to_show: Number(this.config.hours) || 12,
          });
          chart.hass = this.h;
          graph.historyCard = chart;
          holder.append(chart);
        } catch {
          const b = el("button", t("Messwert öffnen|Open reading"));
          b.onclick = () => this.openEntity(a.history[0]);
          holder.append(b);
        }
      };
      graph.addEventListener("toggle", draw);
      if (graph.open)
        queueMicrotask(() => {
          if (graph.isConnected) draw();
        });
    }
    if (!passive(a)) {
      const why = section("why", "Warum diese Empfehlung?|Why this advice?");
      pair(why, "Aktuell|Current", t(a.status));
      const reasons = {
        small:
          "Die Zuluft trocknet den Raum zu wenig.|Supply air would remove too little moisture.",
        cold: "Der Raum könnte zu stark auskühlen.|The room could cool too much.",
        warm: "Die Zuluft würde den Raum erwärmen.|Supply air would warm the room.",
        skew: "Die Messungen liegen zeitlich zu weit auseinander.|Readings were taken too far apart.",
        fire: "Der Kamin heizt den Raum.|The fireplace is heating the room.",
        hold: "Die Stoppschwelle ist noch nicht erreicht.|The stop threshold has not been reached.",
        cold_air:
          "Die Zuluft ist sehr kalt. Kurz lüften begrenzt die Abkühlung.|Brief airing limits cooling in very cold supply air.",
        strong:
          "Die Zuluft wäre bei Raumtemperatur sehr trocken.|Supply air would be very dry at room temperature.",
      };
      pair(
        why,
        "Grund|Reason",
        t(Object.hasOwn(reasons, a.reason) ? reasons[a.reason] : a.reason),
      );
      if (this.timing(a)) {
        pair(
          why,
          "Feuchteziel bei Ausgangstemperatur|Humidity target at starting temperature",
          n(a.target_humidity) + " %",
        );
        const loss = a.learning.loss;
        if (
          Array.isArray(loss) &&
          loss.length === 2 &&
          loss.every(Number.isFinite)
        )
          pair(
            why,
            "Erwartete Abkühlung|Expected cooling",
            [...new Set(loss.map((v) => n(v)))].join("–") + " °C",
          );
        if (Array.isArray(a.learning.pattern))
          pair(
            why,
            "Für diese Fenster|For these windows",
            a.learning.pattern
              .map((id) => this.h.states[id]?.attributes?.friendly_name || id)
              .join(", "),
          );
        why.append(
          el(
            "small",
            t(
              "Schließhinweise haben Vorrang. Wind und Öffnungsweite können die Dauer verändern.|Follow close advice first. Wind and opening width affect timing.",
            ),
          ),
        );
      }
      if (a.difference != null)
        pair(
          why,
          "Absolute Differenz|Absolute difference",
          n(a.difference) + " g/m³",
        );
      if (a.start != null) pair(why, "Start ab|Start at", n(a.start) + " g/m³");
      if (a.stop != null) pair(why, "Stopp bei|Stop at", n(a.stop) + " g/m³");
      if (a.gap > 0 && a.reason === "small")
        pair(why, "Bis zur Startschwelle|Remaining gap", n(a.gap) + " g/m³");
      if (a.best)
        pair(why, "Größtes Trocknungspotenzial|Best drying potential", a.best);
      if (a.co2 != null && a.limits?.ppm != null)
        pair(why, "CO₂-Schwelle|CO₂ threshold", a.limits.ppm + " ppm");
      if (a.cooling_now)
        pair(why, "Grenze bei Kühlung|Cooling limit", a.limits.cool_cap + " %");
      if (a.spike_now) why.append(el("small", t("spike")));
      if (a.sources?.length) {
        const active = a.sources[a.active_idx ?? 0];
        if (active?.readings?.length)
          pair(
            why,
            "Messquelle|Reading source",
            active.readings.map((id) => this.friendly(id)).join(" · "),
          );
      }
      if (a.confirm_at)
        pair(
          why,
          "Bestätigung frühestens|Earliest confirmation",
          new Date(a.confirm_at * 1000).toLocaleTimeString(),
        );
      if (a.confirmed) pair(why, "Bestätigt|Confirmed", t(a.confirmed));
      for (const [label, limits, target, unit] of [
        [
          "Temperatur|Temperature",
          a.temperature_limits,
          a.target_temperature,
          "°C",
        ],
        [
          "Relative Feuchte|Relative humidity",
          a.humidity_limits,
          a.target_humidity,
          "%",
        ],
      ]) {
        if (limits)
          pair(
            why,
            label,
            limits.map((v) => n(v)).join(" – ") +
              " " +
              unit +
              " · " +
              t("Ziel |Target ") +
              n(target) +
              " " +
              unit,
          );
      }
      if (a.sources?.length)
        why.append(
          el(
            "small",
            t(
              "Δ bedeutet Raum minus Zuluft. Plus steht für trockenere Zuluft, Minus für feuchtere. Für die Differenz in Prozentpunkten rechnet Stoßlüften die Zuluft auf Raumtemperatur um. Wie stark die Raumfeuchte sinkt, hängt vom Luftaustausch ab.|Δ means room minus supply. Positive means drier supply, negative means wetter. Percentage points compare both at room temperature. The actual change depends on air exchange.",
            ),
            "note",
          ),
        );
    }
    const external = {
      fan: "Lüfter|Fan",
      automation: "Automatik|Automation",
      dryer: "Entfeuchter|Dehumidifier",
      wait_reason: "Wartegrund der Steuerung|Controller wait reason",
      locked: "Sperre|Lock",
      location: "Standort|Location",
      need: "Entfeuchtungsbedarf|Dehumidification demand",
      priority_until: "Lüftungsvorrang bis|Ventilation priority until",
      priority_timer: "Lüftungsvorrang|Ventilation priority",
      priority_paused: "Pausiert · Restzeit|Paused · remaining",
    };
    if (Object.keys(a.external || {}).length) {
      const ext = section(
        "ext",
        "Geräte und Automationen|Devices and automations",
      );
      const states = {
        away: "In anderem Raum|In another room",
        unknown: "Unbekannt|Unknown",
        on: "An|On",
        off: "Aus|Off",
        active: "Aktiv|Active",
        idle: "Inaktiv|Inactive",
        paused: "Pausiert|Paused",
      };
      for (const [k, v] of Object.entries(a.external)) {
        let value = String(v);
        if (k === "automation" && ["on", "off"].includes(v))
          value = t(v === "on" ? "Aktiviert|Enabled" : "Deaktiviert|Disabled");
        else if (
          ![
            "wait_reason",
            "location",
            "priority_until",
            "priority_paused",
          ].includes(k) &&
          Object.hasOwn(states, v)
        )
          value = t(states[v]);
        pair(ext, Object.hasOwn(external, k) ? external[k] : k, value);
      }
      if (
        a.dehumidification_demand !== undefined &&
        Number.isFinite(a.need_start) &&
        Number.isFinite(a.need_stop)
      ) {
        pair(
          ext,
          "Start / Stopp|Start / stop",
          n(a.need_start) + " / " + n(a.need_stop) + " %",
        );
        if (a.demand_fallback)
          ext.append(
            el(
              "small",
              t(
                "Externe Schwellen prüfen. Beide Raumwerte gelten.|Check external thresholds. Both room values apply.",
              ),
            ),
          );
      }
    }
    const reports = { ...a.details, ...a.reference_details };
    let facts;
    const group = (title) => {
      if (!facts) {
        const more = section(
          "stats",
          "Messqualität, Geräte und Statistik|Sensor quality, devices and statistics",
        );
        facts = el("div", null, "facts");
        more.append(
          el(
            "small",
            t(
              "Messqualität, Statistiken und Zahlen, nach denen keiner gefragt hat|Sensor quality, statistics and numbers nobody asked for",
            ),
          ),
          facts,
        );
      }
      const g = el("div", null, "group");
      g.append(el("h4", t(title)));
      facts.append(g);
      return g;
    };
    if (a.vent?.count != null) {
      const v = a.vent,
        g = group("Trocknung · bis zu 90 Tage|Drying · up to 90 days");
      pair(g, "Abgeschlossen|Completed", String(v.count));
      for (const [name, value] of [
        ["Mittlere Dauer|Mean duration", v.mean],
        ["Längste Dauer|Longest duration", v.longest],
        ["Median · letzte 7 Tage|Median · last 7 days", v.weeks[0]],
        ["Median · 7 Tage davor|Median · previous 7 days", v.weeks[1]],
      ]) {
        if (value != null) pair(g, name, n(value) + " min");
      }
      pair(
        g,
        "Höchste Feuchte seit Messbeginn|Highest humidity since monitoring began",
        n(v.peak) + " %",
      );
      pair(
        g,
        "Über 70 % seit Messbeginn|Above 70% since monitoring began",
        n(v.high_minutes) + " min",
      );
      g.append(
        el(
          "small",
          t(
            "Stoßlüften bewertet die Feuchteentwicklung. Ein Lüfterdefekt lässt sich daraus allein nicht ableiten.|Humidity trends alone cannot establish fan failure.",
          ),
        ),
      );
    }
    if (a.today) {
      const daily = group(
        "Heute · Tiefst- und Höchstwerte|Today · lows and highs",
      );
      for (const [name, range, unit] of [
        ["Temperatur|Temperature", a.today, " °C"],
        ["Relative Feuchte|Relative humidity", a.today_r, " %"],
        ["Absolute Feuchte|Absolute humidity", a.today_a, " g/m³"],
      ]) {
        if (range) pair(daily, name, range.map((v) => n(v)).join(" – ") + unit);
      }
    }
    if ([a.temp_rate, a.rh_rate, a.ah_rate].some(Number.isFinite)) {
      const rates = group(
        "Trends der letzten 10 Minuten|Trends over the last 10 minutes",
      );
      this.help(
        rates.firstChild,
        "Die Pfeile zeigen die Richtung. Stoßlüften rechnet die Änderung der letzten zehn Minuten auf eine Stunde hoch.|Arrows show direction. The last ten minutes of change are expressed as an hourly rate.",
      );
      for (const [name, rate, unit] of [
        ["Temperatur|Temperature", a.temp_rate, " °C/h"],
        ["Relative Feuchte|Relative humidity", a.rh_rate, t(" %-Pkt./h| pp/h")],
        ["Absolute Feuchte|Absolute humidity", a.ah_rate, " g/m³/h"],
      ]) {
        if (Number.isFinite(rate))
          pair(rates, name, (rate >= 0.05 ? "+" : "") + n(rate) + unit);
      }
    }
    if (
      Object.keys(reports).length ||
      a.issues?.length ||
      a.measurement_alerts?.length
    ) {
      const quality = group(
        "Messqualität · Sensoren und letzte Meldungen|Sensor quality · latest reports",
      );
      quality.classList.add("quality");
      if (
        a.fault ||
        a.issues?.length ||
        (a.reference_quality && a.reference_quality !== "ok")
      )
        facts.prepend(quality);
      if (a.reference_gap)
        pair(
          quality,
          "Zeitversatz zur Referenz|Difference to reference",
          n(a.reference_gap, 0) + " min",
        );
      if (a.reference_backup)
        quality.append(
          el("small", t("Ersatzsensor aktiv|Backup in use"), "warn"),
        );
      for (const msg of this.notices(a))
        quality.append(el("small", msg, "warn"));
      const seen = new Set();
      for (const [id, x] of Object.entries(reports)) {
        const line = el("div", null, "note");
        const source = a.measurement_alerts?.find((m) => m.id === id)?.name;
        const name = el(
          "b",
          (source ? source + " · " : "") + this.friendly(id),
        );
        this.bind(name, id);
        line.append(name, this.sensorButton(id));
        if (x.reported)
          pair(
            line,
            "Letzte Meldung|Last report",
            new Date(x.reported * 1000).toLocaleString() +
              " · " +
              n(x.age, 0) +
              " min",
          );
        if (x.interval != null)
          pair(
            line,
            "95 % der Abstände unter|Interval (95%)",
            n(x.interval, 0) + " min",
          );
        if (x.skew && !seen.has(x.skew)) {
          pair(line, "Zeitversatz|Report gap", n(x.skew, 0) + " min");
          seen.add(x.skew);
        }
        const problem =
          a.measurement_alerts?.find((m) => m.id === id)?.reason || x.issue;
        if (problem && problem !== "skew")
          line.append(el("small", t(problem), "warn"));
        if (x.warn_at)
          line.append(
            el(
              "small",
              t("Hinweis ab |Notice after ") + n(x.warn_at, 0) + " min",
            ),
          );
        quality.append(line);
      }
      if (a.limits)
        quality.append(
          el(
            "p",
            t("Raum · Zeitversatz bis |Room · gap up to ") +
              a.limits.skew +
              (a.limits.cross_skew && !passive(a)
                ? t(" min · zur Zuluft | min · supply ") + a.limits.cross_skew
                : "") +
              " min · " +
              t("Höchstalter |Max age ") +
              a.limits.age +
              " min",
          ),
        );
    }
    if (a.learning?.state) {
      const x = a.learning,
        st = group("Lüftung erkennen|Airing detection");
      const msg = (k) =>
        t(Object.hasOwn(learningText, k) ? learningText[k] : "—");
      pair(st, "Status|Status", msg(x.state));
      if (x.suspected_count != null) {
        pair(
          st,
          "Vermutete Lüftungen|Possible airings",
          String(x.suspected_count),
        );
        if (x.suspected)
          pair(
            st,
            "Zuletzt vermutet|Last suspected",
            this.since(x.suspected, false),
          );
      } else {
        if (x.total != null)
          pair(st, "Nutzbare Lüftungen|Usable openings", String(x.total));
        if (x.h != null) {
          pair(
            st,
            "Feuchte · vergleichbar|Humidity · comparable",
            x.h < 5 ? x.h + t(" von 5| of 5") : String(x.h),
          );
          pair(
            st,
            "Abkühlung · vergleichbar|Cooling · comparable",
            x.t < 5 ? x.t + t(" von 5| of 5") : String(x.t),
          );
        }
        if (x.last?.at) {
          pair(
            st,
            "Zuletzt ausgewertet|Last evaluated",
            this.since(x.last.at, false),
          );
          pair(
            st,
            "Ergebnis|Result",
            x.last.reason === "used"
              ? [
                  x.last.h ? t("Feuchte|Humidity") : "",
                  x.last.t ? t("Abkühlung|Cooling") : "",
                ]
                  .filter(Boolean)
                  .join(" + ")
              : msg(x.last.reason),
          );
        }
      }
    }
    if (a.stats?.count || a.share != null) {
      const st = group("Lüftungsstatistik|Ventilation statistics");
      if (a.share != null)
        pair(
          st,
          "Lüften empfohlen · beobachtete Zeit|Recommended · observed time",
          n(a.share) + " %",
        );
      const x = a.stats;
      if (x?.count) {
        pair(st, "Lüftungsvorgänge|Sessions", String(x.count));
        pair(
          st,
          "Gesamt / Durchschnitt|Total / average",
          n(x.seconds / 60, 0) + " / " + n(x.seconds / 60 / x.count) + " min",
        );
        const frequent = Object.entries(x.reasons).sort(
          (a, b) => b[1] - a[1],
        )[0];
        if (frequent)
          pair(
            st,
            "Häufigster Grund beim Öffnen|Most frequent initial reason",
            t(frequent[0]),
          );
        if (x.longest != null)
          pair(
            st,
            "Längste Lüftung|Longest session",
            n(x.longest / 60) + " min",
          );
        const last = group("Letzte Lüftung|Last session");
        last.append(el("b", new Date(x.last.at * 1000).toLocaleString()));
        if (x.last.end)
          pair(
            last,
            "Seit dem Schließen|Time since closing",
            n(Math.max(0, Date.now() / 1000 - x.last.end) / 60, 0) + " min",
          );
        if (x.last.before && x.last.after)
          pair(
            last,
            "Feuchteabbau|Humidity reduction",
            n(x.last.before[2] - x.last.after[2]) + " g/m³",
          );
        for (const [key, name] of [
          ["before", "Vorher|Before"],
          ["after", "Nachher|After"],
          ["later", "Nachmessung|Follow-up"],
        ]) {
          const v = x.last[key];
          if (v)
            pair(
              last,
              name,
              n(v[0]) + " °C · " + n(v[1]) + " % · " + n(v[2]) + " g/m³",
            );
        }
      }
    }
  }
}
class Editor extends HTMLElement {
  setConfig(c) {
    this.cfg = c;
    this.render();
  }
  set hass(h) {
    this.h = h;
    const available = JSON.stringify(
      Object.entries(h.states)
        .filter(
          ([, v]) => v.attributes.lueften || v.attributes.lueften_reference,
        )
        .map(([id, v]) => [
          id,
          v.attributes.room,
          v.attributes.lueften_labels,
          v.attributes.profile,
          v.attributes.lueften_reference,
          v.attributes.group,
          v.attributes.lueften_preferred,
          stationsOf(v.attributes).map((m) => [m.temp_id, m.tag, m.pair]),
          h.language,
        ]),
    );
    if (!this.firstChild || this.available !== available) this.render();
    this.available = available;
  }
  render() {
    if (!this.h || !this.cfg) return;
    const de = this.h.language.startsWith("de"),
      t = (d, e) => (de ? d : e),
      c = this.cfg;
    const update = (patch) => {
      const config = { ...c, ...patch };
      for (const k in config) if (config[k] === undefined) delete config[k];
      this.cfg = config;
      this.render();
      this.dispatchEvent(
        new CustomEvent("config-changed", {
          detail: { config },
          bubbles: true,
          composed: true,
        }),
      );
    };
    const root = el("div");
    let box = root;
    this.groups ??= new Map();
    const group = (de, en, open = false) => {
      const outer = el("details"),
        label = el("summary", t(de, en));
      outer.style.cssText =
        "border:1px solid var(--divider-color,#8886);border-radius:12px;margin:12px 0";
      label.style.cssText =
        "font-weight:600;cursor:pointer;padding:15px;background:#8881;border-radius:12px";
      box = el("div");
      box.style.cssText =
        "display:grid;gap:14px;padding:14px;grid-template-columns:minmax(0,1fr)";
      outer.open = this.groups.get(en) ?? open;
      outer.ontoggle = () => {
        if (outer.isConnected) this.groups.set(en, outer.open);
      };
      outer.append(label, box);
      root.append(outer);
    };
    const field = (title, input) => {
      const label = el("label", title);
      label.style.cssText =
        "display:grid;gap:6px;grid-template-columns:minmax(0,1fr)";
      input.style.cssText =
        "padding:10px;font:inherit;color:inherit;background:var(--card-background-color,#fff);border:1px solid #8886;border-radius:10px;width:100%;box-sizing:border-box";
      label.append(input);
      box.append(label);
    };
    const select = (title, opts, value, action) => {
      const s = el("select");
      for (const [id, name] of opts) s.add(new Option(name, id));
      s.value = value;
      s.onchange = () => action(s.value);
      field(title, s);
    };
    const check = (name, on, action) => {
      const label = el("label"),
        b = el("input");
      b.type = "checkbox";
      b.checked = on;
      b.onchange = () => action(b.checked);
      label.style.cssText =
        "display:flex;gap:10px;align-items:center;overflow-wrap:anywhere";
      label.append(b, document.createTextNode(name));
      box.append(label);
    };
    group("Darstellung", "Layout", true);
    const rooms = Object.entries(this.h.states)
      .filter(([, v]) => v.attributes.lueften)
      .map(([k, v]) => [k, v.attributes.room]);
    const view = c.view || (c.entity ? "compact" : "overview");
    select(
      t("Darstellung", "View"),
      [
        ["compact", t("A · Kompakt", "A · Compact")],
        ["detail", t("B · Raumdetails", "B · Details")],
        ["overview", t("C · Übersicht", "C · Overview")],
        ["outdoor", t("Nur Außenwerte", "Outdoor readings only")],
      ],
      view,
      (view) => {
        if (view === "outdoor") this.groups.set("Outdoor readings", true);
        update({
          view,
          ...(view === "outdoor" &&
          (!c.outdoor_display || ["auto", "off"].includes(c.outdoor_display))
            ? { outdoor_display: "both" }
            : {}),
        });
      },
    );
    const title = el("input");
    title.value = c.title || "";
    title.onchange = () => update({ title: title.value.trim() || undefined });
    field(t("Überschrift", "Title"), title);
    const selectedRooms = rooms.filter(
      ([id]) =>
        (c.entity
          ? c.entity === id
          : (!c.entities || c.entities.includes(id)) &&
            !c.exclude?.includes(id)) && matchesLabel(this.h, c, id),
    );
    const hasAdvice = selectedRooms.some(
      ([id]) => !passive(this.h.states[id].attributes),
    );
    if (view !== "outdoor" && !c.entity) {
      select(
        t("Räume nebeneinander", "Room columns"),
        [
          ["1", t("Einspaltig", "One column")],
          ["auto", t("Automatisch", "Automatic")],
          ["2", t("Bis zu zwei Spalten", "Up to two columns")],
          ["3", t("Bis zu drei Spalten", "Up to three columns")],
        ],
        columnMode(c),
        (v) => update({ columns: v === "auto" ? v : Number(v) }),
      );
      if (columnMode(c) !== "1")
        box.append(
          el(
            "small",
            t(
              "Die Kartenbreite entscheidet. Automatisch braucht 330 px je Spalte, die feste Auswahl 280 px.",
              "Card width determines the count. Automatic uses 330 px per column, manual limits use 280 px.",
            ),
          ),
        );
    }
    group("Außenwerte", "Outdoor readings", view === "outdoor");
    const weather = outdoorOptions(c, this.h);
    const {
      groups,
      preferred,
      group: source,
      stations,
      order,
      reference,
      fields,
    } = weather;
    const display = weather.mode;
    const choices = [
      ["reference", t("Nur Außenreferenz", "Reference only")],
      ["stations", t("Alle Messstellen", "All stations")],
      [
        "both",
        t("Außenreferenz und alle Messstellen", "Reference and all stations"),
      ],
      ["custom", t("Eigene Auswahl", "Custom selection")],
    ];
    if (view !== "outdoor")
      choices.unshift(["off", t("Keine Außenwerte", "Hide outdoor readings")]);
    if (display === "legacy" || view !== "outdoor")
      choices.push([
        "legacy",
        t("Bisherige Spaltenansicht", "Original columns"),
      ]);
    select(
      t("Was soll die Karte anzeigen?", "What should this card show?"),
      choices,
      display,
      (v) => {
        const patch = {
          outdoor_display: v,
          outdoor: weather.fixed ? c.outdoor : "auto",
        };
        if (v === "custom" && !c.outdoor_stations) {
          patch.outdoor_stations =
            display === "stations" || display === "both" ? order : [];
          patch.outdoor_reference = display !== "stations";
        }
        update(patch);
      },
    );
    if (display !== "off") {
      if (display === "legacy")
        box.append(
          el(
            "small",
            t(
              "Für einzelne Sensoren wähle „Eigene Auswahl“.",
              "Choose Custom selection for individual sensors.",
            ),
          ),
        );
      if (groups.length > 1 || (weather.fixed && !source)) {
        const opts = [
          [
            "auto",
            t("Standard", "Default") +
              (preferred ? " · " + preferred[1].attributes.group : ""),
          ],
          ...groups.map(([, s]) => [
            s.attributes.lueften_reference,
            s.attributes.group,
          ]),
        ];
        if (weather.fixed && !source)
          opts.push([c.outdoor, t("Nicht verfügbar", "Unavailable")]);
        select(
          t("Referenzgruppe", "Reference group"),
          opts,
          weather.fixed ? c.outdoor : "auto",
          (outdoor) => {
            const target =
              outdoor === "auto"
                ? preferred?.[1].attributes.lueften_reference
                : outdoor;
            if (target === source?.[1].attributes.lueften_reference)
              update({ outdoor });
            else
              update({
                outdoor,
                outdoor_stations: undefined,
                outdoor_reference: true,
                outdoor_order: undefined,
              });
          },
        );
      }
      if (!source)
        box.append(
          el(
            "small",
            t(
              "Keine Außenreferenz verfügbar. Richte eine in Stoßlüften ein.",
              "No outdoor reference available. Set one up in Stoßlüften.",
            ),
          ),
        );
      if (display !== "legacy") {
        if (display === "custom") {
          box.append(
            el(
              "small",
              t(
                "Die Auswahl gilt nur für diese Karte. Die Berechnung bleibt gleich.",
                "Only this card changes. The calculation stays the same.",
              ),
            ),
          );
          check(
            t("Berechnete Referenz", "Calculated reference") +
              (source ? " · " + source[1].attributes.group : ""),
            reference,
            (v) => update({ outdoor_reference: v }),
          );
        }
        if (
          ["both", "stations", "custom"].includes(display) &&
          stations.length
        ) {
          const selected = c.outdoor_stations || [];
          box.append(el("b", t("Messstellen", "Stations")));
          for (const [i, m] of stations.entries()) {
            const row = el("div");
            row.style.cssText =
              "display:flex;align-items:center;gap:6px;min-width:0";
            const caption = el("div");
            caption.style.cssText = "flex:1;min-width:0;overflow-wrap:anywhere";
            const name =
              m.tag +
              (m.pair ? "" : t(" · nur Temperatur", " · temperature only"));
            if (display === "custom") {
              check(name, selected.includes(m.temp_id), (on) =>
                update({
                  outdoor_stations: on
                    ? [...selected, m.temp_id]
                    : selected.filter((v) => v !== m.temp_id),
                }),
              );
              caption.append(box.lastChild);
            } else caption.append(el("span", name));
            const state = this.h.states[m.temp_id];
            const desc = el(
              "small",
              state?.attributes?.friendly_name || m.temp_id,
            );
            desc.style.cssText =
              "display:block;color:var(--secondary-text-color);font-size:12px";
            desc.title = m.temp_id;
            caption.append(desc);
            row.append(caption);
            for (const step of [-1, 1]) {
              const button = el("button", step === 1 ? "↓" : "↑");
              button.type = "button";
              button.disabled = !stations[i + step];
              button.style.cssText =
                "background:var(--secondary-background-color,#8881);border:1px solid #8884;border-radius:10px;font-size:18px;width:40px;height:40px;color:inherit;opacity:" +
                (button.disabled ? ".32" : "1");
              button.setAttribute(
                "aria-label",
                name +
                  " " +
                  (step === 1 ? t("nach unten", "down") : t("nach oben", "up")),
              );
              button.onclick = () => {
                const copy = order.slice();
                [copy[i], copy[i + step]] = [copy[i + step], copy[i]];
                update({ outdoor_order: copy });
              };
              row.append(button);
            }
            box.append(row);
          }
          if (
            display === "custom" &&
            selected.some((x) => !order.includes(x))
          ) {
            const button = el(
              "button",
              t("Veraltete Auswahl entfernen", "Remove unavailable selections"),
            );
            button.type = "button";
            button.onclick = () =>
              update({
                outdoor_stations: selected.filter((x) => order.includes(x)),
              });
            box.append(button);
          }
        }
        if (reference && weather.selected.length)
          check(
            t(
              "Messstellen unter der Referenz aufklappen",
              "Expand stations below reference",
            ),
            c.outdoor_expand !== false,
            (outdoor_expand) => update({ outdoor_expand }),
          );
        if (view !== "outdoor") {
          const title = el("input");
          title.value = c.outdoor_title || "";
          title.placeholder = t("Draußen", "Outside");
          title.onchange = () =>
            update({ outdoor_title: title.value.trim() || undefined });
          field(t("Überschrift der Außenwerte", "Outdoor title"), title);
        }
        box.append(el("b", t("Messgrößen", "Measurements")));
        const active = fields.map((f) => f[0]);
        for (const [key, label] of outdoorFields) {
          check(label.split("|")[de ? 0 : 1], active.includes(key), (on) =>
            update({
              outdoor_metrics: on
                ? [...active, key]
                : active.filter((x) => x !== key),
            }),
          );
          box.lastChild.querySelector("input").disabled =
            active.length === 1 && active[0] === key;
        }
      }
    }

    if (view !== "outdoor") {
      group("Raumauswahl", "Room selection", true);
      const mode = c.entity
        ? "one"
        : c.entities
          ? "include"
          : c.exclude
            ? "exclude"
            : "all";
      select(
        t("Räume", "Rooms"),
        [
          ["all", t("Alle automatisch", "All automatically")],
          ["one", t("Ein Raum", "One room")],
          ["include", t("Nur ausgewählte Räume", "Selected rooms only")],
          ["exclude", t("Alle außer …", "All except …")],
        ],
        mode,
        (m) =>
          update({
            entity: m === "one" ? rooms[0]?.[0] : undefined,
            entities:
              m === "include" ? (c.entity ? [c.entity] : []) : undefined,
            exclude: m === "exclude" ? [] : undefined,
          }),
      );
      if (mode === "one")
        select(t("Raum", "Room"), rooms, c.entity, (entity) =>
          update({ entity }),
        );
      if (mode === "include" || mode === "exclude") {
        const key = mode === "include" ? "entities" : "exclude",
          list = c[key];
        box.append(
          el(
            "b",
            mode === "exclude"
              ? t("Ausblenden", "Hide")
              : t("Anzeigen", "Show"),
          ),
        );
        for (const [id, name] of rooms)
          check(name, list.includes(id), (on) =>
            update({
              [key]: on ? [...list, id] : list.filter((x) => x !== id),
            }),
          );
      }
      const labels = Object.entries(
        Object.assign(
          {},
          ...Object.values(this.h.states)
            .filter((x) => x.attributes.lueften)
            .map((x) => x.attributes.lueften_labels || {}),
          Object.fromEntries(
            Object.values(this.h.labels || {}).map((l) => [l.label_id, l.name]),
          ),
        ),
      );
      if (labels.length || c.label)
        select(
          t("HA-Label", "HA label"),
          [["", t("Ohne Filter", "No filter")], ...labels],
          c.label || "",
          (label) => update({ label: label || undefined }),
        );
      if (mode !== "one") {
        group("Reihenfolge", "Order");
        if (view === "overview")
          check(
            t("Sortiermenü anzeigen", "Show sort menu"),
            c.show_sort !== false,
            (show_sort) => update({ show_sort }),
          );
        check(
          t("Eigene Reihenfolge als Standard", "Use custom order by default"),
          c.sort === "manual",
          (on) => update({ sort: on ? "manual" : "priority" }),
        );
        if (c.sort === "manual") {
          const base = (c.entities || rooms.map((x) => x[0])).filter(
            (x) => !c.exclude?.includes(x),
          );
          const order = [...new Set([...(c.order || []), ...base])];
          const visible = order.filter((x) => base.includes(x));
          box.append(
            el(
              "small",
              t(
                "Reihenfolge mit den Pfeilen ändern. Neue Räume folgen am Ende.",
                "Move with the arrows. New rooms appear at the end.",
              ),
            ),
          );
          for (const [i, id] of visible.entries()) {
            const row = el("div"),
              name = rooms.find((x) => x[0] === id)?.[1] || id;
            row.style.cssText =
              "display:flex;align-items:center;gap:6px;overflow-wrap:anywhere";
            const title = el("span", name);
            title.style.flex = 1;
            row.append(title);
            for (const delta of [-1, 1]) {
              const b = el("button", delta === 1 ? "↓" : "↑"),
                target = visible[i + delta];
              b.type = "button";
              b.disabled = !target;
              b.style.cssText =
                "padding:8px 14px;font-size:18px;border-radius:12px;background:var(--secondary-background-color,#8881);border:1px solid #8884;color:inherit";
              b.setAttribute(
                "aria-label",
                name +
                  " " +
                  (delta === 1
                    ? t("nach unten", "down")
                    : t("nach oben", "up")),
              );
              b.onclick = () => {
                const copy = [...order];
                copy[order.indexOf(target)] = id;
                copy[order.indexOf(id)] = target;
                update({ order: copy });
              };
              row.append(b);
            }
            box.append(row);
          }
        }
      }
      group("Anzeige und Messwerte", "Display and readings");
      box.append(el("b", t("Allgemein", "General")));
      check(
        t(
          "Raumsymbole mit farbigem Hintergrund",
          "Room icons on tinted circles",
        ),
        c.room_symbols !== false,
        (room_symbols) => update({ room_symbols }),
      );
      if (
        view !== "detail" ||
        selectedRooms.some(([id]) => passive(this.h.states[id].attributes))
      )
        check(
          t("Trendpfeile", "Trend arrows"),
          c.trend_arrows !== false,
          (trend_arrows) => update({ trend_arrows }),
        );
      if (view === "overview" && mode !== "one")
        check(t("Zusammenfassung", "Summary"), c.summary !== false, (summary) =>
          update({ summary }),
        );
      if (hasAdvice || c.action)
        check(
          t("Nur Räume mit Handlungsbedarf", "Only rooms needing action"),
          !!c.action,
          (action) => update({ action }),
        );
      if (view !== "detail")
        check(
          t("Details beim Antippen", "Tap for details"),
          c.popup !== false,
          (popup) => update({ popup }),
        );
      if (hasAdvice)
        select(
          t("Farbschema", "Color scheme"),
          [
            [
              "opportunity",
              t(
                "Lüftungsmöglichkeit · Grün für Lüften",
                "Opportunity · green for ventilate",
              ),
            ],
            [
              "action",
              t(
                "Handlungsbedarf · Rot für Lüften",
                "Action needed · red for ventilate",
              ),
            ],
          ],
          c.color_scheme || "opportunity",
          (color_scheme) => update({ color_scheme }),
        );

      if (view !== "detail") {
        const controls = (fields) => {
          for (const [key, d, e] of fields) {
            const values = new Set(
              selectedRooms.map(([id]) =>
                showReading(
                  { ...c, room_overrides: undefined },
                  this.h.states[id].attributes,
                  key,
                ),
              ),
            );
            const mixed = values.size > 1;
            check(t(d, e), values.has(true) && !mixed, (val) =>
              update({ [key]: val }),
            );
            if (mixed) {
              box.lastChild.querySelector("input").indeterminate = true;
              box.lastChild.append(
                el(
                  "small",
                  t(
                    "Nur Anzeige und Überwachung",
                    "Display and monitoring only",
                  ),
                ),
              );
            }
          }
        };
        box.append(el("b", t("Zusätzliche Raumwerte", "Extra room readings")));
        controls(extraReadings);
        if (hasAdvice) {
          box.append(
            el("b", t("Bei Räumen mit Zuluft", "Rooms with supply air")),
          );
          controls(supplyReadings);
        }
        group(
          "Abweichende Anzeige für einzelne Räume",
          "Individual room overrides",
        );
        const overrides = c.room_overrides || {};
        const names = new Map(rooms);
        const save = (id, settings) => {
          const copy = { ...overrides };
          if (Object.keys(settings).length) copy[id] = settings;
          else delete copy[id];
          update({
            room_overrides: Object.keys(copy).length ? copy : undefined,
          });
        };
        box.append(
          el(
            "small",
            t(
              "Gilt nur für diese Karte. „Wie Karte“ übernimmt auch spätere Änderungen.",
              "Only affects this card. Inherited settings follow future changes.",
            ),
          ),
        );
        const available = selectedRooms.filter(([id]) => !overrides[id]);
        if (available.length)
          select(
            t("Raum hinzufügen", "Add room"),
            [["", t("Raum auswählen", "Select room")], ...available],
            "",
            (id) => {
              this.editRoom = id;
              this.render();
            },
          );
        for (const id of new Set([...Object.keys(overrides), this.editRoom])) {
          if (
            !id ||
            (!overrides[id] && !selectedRooms.some(([key]) => key === id))
          )
            continue;
          const values = overrides[id] || {},
            count = Object.keys(values).length;
          const room = this.h.states[id]?.attributes;
          const pane = el("details"),
            outer = box;
          pane.append(
            el(
              "summary",
              (names.get(id) || id) +
                " · " +
                count +
                t(
                  count === 1 ? " Abweichung" : " Abweichungen",
                  count === 1 ? " override" : " overrides",
                ),
            ),
          );
          pane.style.cssText =
            "border-top:1px solid var(--divider-color,#8885);padding:10px 0;overflow-wrap:anywhere;cursor:pointer";
          pane.open = this.editRoom === id;
          pane.ontoggle = () => {
            if (!pane.isConnected) return;
            if (pane.open) this.editRoom = id;
            else if (this.editRoom === id) this.editRoom = null;
          };
          box = el("div");
          box.style.cssText =
            "display:grid;grid-template-columns:minmax(0,1fr);gap:10px;padding-top:12px";
          if (room)
            for (const [key, d, e] of [
              ...extraReadings,
              ...(passive(room) ? [] : supplyReadings),
            ]) {
              const inherited = showReading(
                { ...c, room_overrides: undefined },
                room,
                key,
              );
              select(
                t(d, e),
                [
                  [
                    "",
                    t("Wie Karte", "Inherit") +
                      " · " +
                      (inherited ? t("an", "on") : t("aus", "off")),
                  ],
                  ["on", t("Anzeigen", "Show")],
                  ["off", t("Ausblenden", "Hide")],
                ],
                values[key] == null ? "" : values[key] ? "on" : "off",
                (v) => {
                  const next = { ...values };
                  if (v) next[key] = v === "on";
                  else delete next[key];
                  this.editRoom = id;
                  save(id, next);
                },
              );
            }
          const reset = el(
            "button",
            t("Karteneinstellungen übernehmen", "Restore card defaults"),
          );
          reset.type = "button";
          reset.style.cssText =
            "color:var(--primary-color);background:none;border:0;padding:12px;cursor:pointer;font:inherit";
          reset.onclick = () => {
            this.editRoom = null;
            save(id, {});
          };
          box.append(reset);
          pane.append(box);
          outer.append(pane);
          box = outer;
        }
      }
    }
    group("Details und Verlauf", "Details and history");
    if (view !== "outdoor" && view !== "detail" && c.popup !== false)
      select(
        t("Raumnavigation", "Room navigation"),
        [
          ["top", t("Oben", "Top")],
          ["bottom", t("Unten", "Bottom")],
        ],
        c.navigation_position || "top",
        (v) => update({ navigation_position: v === "bottom" ? v : undefined }),
      );
    if (
      view !== "outdoor" &&
      hasAdvice &&
      (view === "detail" || c.popup !== false)
    ) {
      check(
        t(
          "Sollwerte und zulässige Bereiche anzeigen",
          "Show targets and allowed ranges",
        ),
        !!c.show_targets,
        (show_targets) => update({ show_targets }),
      );
      box.append(
        el(
          "small",
          t(
            "Zeigt in den Raumdetails die eingestellten Temperatur- und Feuchtegrenzen.",
            "Shows temperature and humidity limits in room details.",
          ),
        ),
      );
    }

    select(
      t("Verlauf beim Öffnen", "History on opening"),
      [
        ["auto", t("Automatisch je nach Raumtyp", "By room type")],
        ["open", t("Aufgeklappt", "Expanded")],
        ["closed", t("Eingeklappt", "Collapsed")],
        ["remember", t("Wie zuletzt · je Raum", "Remember for each room")],
        ["hidden", t("Ausblenden", "Hide")],
      ],
      c.history_mode ??
        (c.history_open == null ? "auto" : c.history_open ? "open" : "closed"),
      (v) => update({ history_mode: v, history_open: undefined }),
    );
    box.append(
      el(
        "small",
        t(
          "Messwert antippen für den HA-Verlauf. Gedrückt halten für das Gerät.",
          "Tap a reading for HA history. Hold to open its device.",
        ),
      ),
    );
    select(
      t("Zeitraum", "History duration"),
      [6, 12, 24, 48].map((n) => [String(n), n + " h"]),
      String(c.hours || 12),
      (n) => update({ hours: Number(n) }),
    );
    this.replaceChildren(root);
  }
}
if (!customElements.get(tag)) {
  customElements.define("lueften-editor", Editor);
  customElements.define(tag, Advisor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: tag,
    name: "Stoßlüften",
    description: "Lüftung · Ventilation",
    preview: true,
  });
}
