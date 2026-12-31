/* Air Advisor 0.6.0 • no external scripts or services */
const tag = "air-advisor-card";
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
.delta{display:flex;flex-wrap:wrap;column-gap:5px;font-variant-numeric:tabular-nums}.delta span{white-space:nowrap}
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
.pair{font-variant-numeric:tabular-nums;flex-wrap:wrap;gap:4px 10px}
@container(max-width:570px){.panels{grid-template-columns:minmax(0,1fr)}.panel{padding:12px}}
@media(max-width:470px){dialog{padding:0 12px 12px}.row{padding:12px}}

`;
class Advisor extends HTMLElement {
  static getStubConfig() {
    return { sort: "priority" };
  }
  static getConfigElement() {
    return document.createElement("air-advisor-editor");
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
      ids = c.entity
        ? [c.entity]
        : c.entities ||
          Object.keys(h.states).filter(
            (k) => h.states[k].attributes.air_advisor,
          );
    const matches = (id) => {
      if (!c.label) return true;
      const ent = h.entities?.[id],
        device = h.devices?.[ent?.device_id],
        a = h.states[id]?.attributes;
      if (a?.aa_labels?.[c.label]) return true;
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
    };
    const rows = ids
      .filter(matches)
      .filter((id) => !c.exclude?.includes(id))
      .map((id) => {
        const s = h.states[id];
        return s?.attributes.air_advisor &&
          labels[s.attributes.status || s.state]
          ? {
              ...s.attributes,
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
    const groups = Object.entries(h.states).filter(
      ([, s]) => s.attributes.aa_reference,
    );
    const outside =
      c.outdoor === "auto" ||
      (!c.outdoor &&
        !c.entity &&
        !c.entities &&
        !c.label &&
        (!c.view || c.view === "overview"))
        ? groups.find(([, s]) => s.attributes.aa_preferred) || groups[0]
        : groups.find(([, s]) => s.attributes.aa_reference === c.outdoor);
    const sig = JSON.stringify([
      h.language,
      rows,
      this.sort,
      outside?.[1].attributes,
      outside &&
        Object.keys(h.states).filter(
          (k) =>
            h.states[k].attributes.aa_group_id ===
            outside[1].attributes.aa_reference,
        ),
    ]);
    if (this.signature === sig) return;
    this.signature = sig;
    this.languageIndex = h.language?.startsWith("de") ? 0 : 1;
    this.txt = (s) => (labels[s] || s).split("|")[this.languageIndex] || s;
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
    this.card.replaceChildren();
    if (outside) this.drawOutdoor(...outside);
    else if (c.outdoor && !["auto", "off"].includes(c.outdoor))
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
              el("span", null, "dot " + v),
              document.createTextNode(count + " " + t(v)),
            );
        }
        this.card.append(info);
      }
    }
    const refs = new Map();
    for (const a of rows)
      if (
        a.reference_id &&
        a.reference_quality !== "ok" &&
        a.reference_id !== outside?.[1].attributes.aa_reference
      )
        refs.set(a.reference_id, a);
    for (const a of refs.values())
      this.card.append(
        el(
          "div",
          a.name +
            " · " +
            t(
              "Referenz eingeschränkt – Details im Raum|Reference limited – see room details",
            ),
          "warn report",
        ),
      );
    if (!rows.length && !outside)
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
    const wrap = c.columns ? el("div", null, "matrix") : this.card;
    if (c.columns) this.card.append(wrap);
    for (const a of rows) {
      if (
        (c.action && passive(a)) ||
        (c.action &&
          !a.close &&
          !a.fault &&
          !["air", "extract", "short", "error"].includes(a.status))
      )
        continue;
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
        const bits = [];
        if (c.show_dew !== false && a.dew != null)
          bits.push(t("Taupunkt |Dew point ") + n(a.dew) + " °C");
        if (c.show_co2 && a.co2 != null) bits.push(n(a.co2, 0) + " ppm");
        if (c.show_trend) {
          if (a.temp_rate != null) bits.push(n(a.temp_rate) + " °C/h");
          if (a.rh_rate != null) bits.push(n(a.rh_rate) + t(" %-Pkt./h| pp/h"));
        }
        if (c.show_day !== false && a.today)
          bits.push(
            t("Heute |Today ") + a.today.map((v) => n(v)).join(" – ") + " °C",
          );
        for (const bit of bits) left.append(el("small", bit));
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
                  : t(a.status),
          ),
        );
      if (c.potential !== false && a.name && a.status !== "error")
        left.append(
          el(
            "small",
            a.name +
              " · " +
              this.pot(a.potential) +
              t(" bei Raumtemperatur| at room temperature") +
              (a.partial ? " *" : ""),
          ),
        );
      if (
        (c.difference ?? c.view === "compact") &&
        !passive(a) &&
        a.status !== "error" &&
        Number.isFinite(a.difference)
      ) {
        const diff = el("small", null, "delta");
        const [abs, rel] = this.deltas(a, a);
        diff.title = t(
          "Feuchteunterschied · Raum minus Zuluft|Humidity difference · room minus supply",
        );
        diff.append(el("span", "Δ " + abs));
        if (rel) diff.append(el("span", "· " + rel));
        diff.setAttribute(
          "aria-label",
          diff.title + " " + abs + " " + (rel || ""),
        );
        left.append(diff);
      }
      if (
        a.close ||
        a.status === "error" ||
        a.cooling_now ||
        a.co2_high ||
        a.spike_now
      )
        left.append(el("small", t(a.close_reason || a.reason)));
      const notices = this.notices(a);
      if (notices.length) left.append(el("small", notices[0], "warn"));
      right.append(
        el("b", n(a.temperature) + " °C"),
        el("small", n(a.relative) + " %"),
        el("small", n(a.absolute) + " g/m³", "absolute"),
      );
      right.lastChild.title = t(
        "Absolute Luftfeuchtigkeit im Raum|Room absolute humidity",
      );
      btn.append(this.symbol(a));
      Array.from(right.children).forEach((node, i) =>
        this.addTrend(node, a, i),
      );
      btn.append(left, right);
      if (c.popup === false) {
        btn.disabled = true;
        btn.style.cursor = "default";
      } else
        btn.onclick = () => {
          this.outdoorKey = null;
          this.active = a.id;
          this.detail(a);
          this.dialog.showModal();
        };
      wrap.append(btn);
    }
    if (c.action && rows.length && !wrap.querySelector(".full,button.row"))
      wrap.append(el("p", t("Kein Handlungsbedarf|Nothing to do"), "total"));
    if (this.dialog.open && this.outdoorKey) {
      if (outside) this.openOutdoor(...outside, this.outdoorKey);
      else this.dialog.close();
    } else if (this.dialog.open) {
      const row = rows.find((a) => a.id === this.active);
      if (row) this.detail(row);
      else this.dialog.close();
    }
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
  drawOutdoor(id, s) {
    const t = this.txt,
      n = this.num,
      a = s.attributes;
    const heading = el("header");
    heading.append(el("b", t("Draußen|Outside")), el("small", a.group));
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
        this.dialog.showModal();
      };
      wrap.append(btn);
    }
    this.card.append(wrap);
    if (a.quality !== "ok")
      this.card.append(
        el(
          "small",
          t(
            "Außenwerte prüfen · Details antippen|Check outdoor readings · tap for details",
          ),
          "warn report",
        ),
      );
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
    const a = s.attributes,
      d = this.dialog,
      t = this.txt,
      n = this.num,
      [, title, , unit] = this.metrics().find((x) => x[0] === key);
    const all = Object.entries(this.h.states).filter(
      ([, v]) => v.attributes.aa_group_id === a.aa_reference,
    );
    const header = el("header"),
      x = el("button", "×");
    x.onclick = () => d.close();
    x.setAttribute("aria-label", t("Schließen|Close"));
    const heading = t("Draußen · |Outside · ") + t(title);
    header.append(el("b", heading), x);
    d.setAttribute("aria-label", heading);
    const content = el("div", null, "detail"),
      entities = [];
    const row = (name, value, eid) => {
      const line = el("div", null, "pair");
      line.append(el("span", name), el("b", n(value) + " " + unit));
      content.append(line);
      if (eid && this.h.states[eid]) entities.push({ entity: eid, name });
    };
    for (const m of this.stations(a)) {
      if (key !== "temperature" && !m.pair) continue;
      const eid =
        key === "temperature"
          ? m.temp_id
          : key === "relative"
            ? m.rh_id
            : m.abs_id ||
              all.find(([, v]) => v.attributes.aa_station === m.temp_id)?.[0];
      row(m.tag, m[key], eid);
    }
    row(
      a.group,
      a[key],
      key === "temperature"
        ? id
        : all.find(([, v]) => v.attributes.aa_metric === key)?.[0],
    );
    for (const msg of a.issues || [])
      content.append(
        el(
          "small",
          msg
            .split(" · ")
            .map((s) => t(s))
            .join(" · "),
          "warn",
        ),
      );
    const hours = Number(this.config.hours) || 12,
      chartBox = el("div");
    content.append(
      el("h4", t("Letzte |Last ") + hours + t(" Stunden| hours")),
      chartBox,
    );
    const scroll = d.scrollTop;
    d.replaceChildren(header, content);
    d.scrollTop = scroll;
    if (!entities.length) return;
    try {
      const helpers = await window.loadCardHelpers();
      const chart = helpers.createCardElement({
        type: "history-graph",
        entities,
        hours_to_show: hours,
      });
      chart.hass = this.h;
      chartBox.append(chart);
    } catch {
      const link = el("button", t("Messwert öffnen|Open reading"));
      link.onclick = () =>
        this.dispatchEvent(
          new CustomEvent("hass-more-info", {
            detail: { entityId: entities[0].entity },
            bubbles: true,
            composed: true,
          }),
        );
      chartBox.append(link);
    }
  }
  symbol(a) {
    const classic = this.config.room_symbols === false;
    if (classic && !passive(a))
      return el("span", null, "dot " + this.display(a));
    const badge = el("span", null, classic ? "badge plain" : "badge");
    badge.dataset.state = a.vent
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
  notices(a, full = false) {
    const t = this.txt,
      alerts = a.measurement_alerts || [];
    const keys = {
      temperature: "Temperatur|Temperature",
      humidity: "Luftfeuchte|Humidity",
      absolute: "Absolute Feuchte|Absolute humidity",
      second_t: "Zweiter Temperaturfühler|Second temperature sensor",
      second_h: "Zweiter Feuchtesensor|Second humidity sensor",
    };
    const messages = alerts.map((x) =>
      [
        x.name,
        keys[x.key] ? t(keys[x.key]) : "",
        t(x.reason),
        full ? x.id : "",
        x.partial ? t("Ein Messpaar in Verwendung|Using one sensor pair") : "",
      ]
        .filter(Boolean)
        .join(" · "),
    );
    for (const raw of a.issues || []) {
      const parts = raw.split(" · "),
        key = parts.at(-1),
        origin = parts.slice(0, -1).join(" · ");
      if (
        alerts.some(
          (x) =>
            x.id === origin ||
            (x.name === origin && (x.reason === key || key === "missing")),
        )
      )
        continue;
      messages.push(
        labels[key]
          ? [origin, t(key)].filter(Boolean).join(" · ")
          : [
              this.h.states[raw]?.attributes?.friendly_name || raw,
              t("Messquelle prüfen|Check sensor"),
            ].join(" · "),
      );
    }
    return [...new Set(messages)];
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
  detail(a) {
    const d = this.dialog,
      t = this.txt,
      n = this.num,
      scroll = d.scrollTop;
    const header = el("header"),
      close = el("button", "×");
    close.onclick = () => d.close();
    close.setAttribute("aria-label", t("Schließen|Close"));
    d.setAttribute("aria-label", a.room);
    header.append(el("b", a.room), close);
    d.replaceChildren(header);
    this.content(a, d);
    d.scrollTop = scroll;
  }
  content(a, parent) {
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
    summary.append(this.symbol(a), text);
    if (!passive(a)) d.append(summary);
    else if (a.status === "error") d.append(el("p", t(a.reason), "warn"));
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
    const climate = (box, temp, rh, ah, room) => {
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
      pair(box, "Absolute Feuchte|Absolute humidity", n(ah) + " g/m³");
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
    if (a.co2 != null) pair(room, "CO₂|CO₂", n(a.co2, 0) + " ppm");
    if (a.minutes != null)
      pair(
        room,
        a.partial_session
          ? "Beobachtet seit|Observed for"
          : "Fenster offen seit|Window open for",
        n(a.minutes) + " min",
      );
    for (const notice of this.notices(a, true))
      d.append(el("p", notice, "warn"));
    (a.sources || []).forEach((src, i) => {
      const box = panel(
        (i !== (a.active_idx ?? 0)
          ? t("Vergleich · |Comparison · ")
          : i === 0
            ? t("Hauptzuluft · |Main supply · ")
            : t("Aktive Zuluft · |Active supply · ")) + src.name,
      );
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
      );
      pair(box, "Taupunkt|Dew point", n(src.source_dew) + " °C");
      pair(
        box,
        "Bei Raumtemperatur|At room temperature",
        this.pot(src.potential),
      );
      const [abs, rel] = this.deltas(a, src);
      pair(box, "Differenz absolut|Absolute difference", abs);
      if (rel) pair(box, "Differenz relativ|Relative difference", rel);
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
    this.opened ??= new Map();
    const section = (key, title) => {
      const box = el("details"),
        id = a.id + key + (parent === this.dialog ? "popup" : "inline");
      box.append(el("summary", t(title)));
      d.append(box);
      box.open =
        this.opened.get(id) ??
        (key === "history" && (this.config.history_open ?? passive(a)));
      box.ontoggle = () => {
        if (box.isConnected) this.opened.set(id, box.open);
      };
      return box;
    };
    if (a.history?.length) {
      const graph = section("history", "Verlauf|History");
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
          holder.append(chart);
        } catch {
          const b = el("button", t("Messwert öffnen|Open reading"));
          b.onclick = () =>
            this.dispatchEvent(
              new CustomEvent("hass-more-info", {
                detail: { entityId: a.history[0] },
                bubbles: true,
                composed: true,
              }),
            );
          holder.append(b);
        }
      };
      graph.addEventListener("toggle", draw);
      if (graph.open) draw();
    }
    if (!passive(a)) {
      const why = section("why", "Warum diese Empfehlung?|Why this advice?");
      pair(why, "Aktuell|Current", t(a.status));
      pair(why, "Grund|Reason", t(a.reason));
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
      if (a.co2 != null)
        pair(why, "CO₂-Schwelle|CO₂ threshold", a.limits.ppm + " ppm");
      if (a.cooling_now)
        pair(why, "Grenze bei Kühlung|Cooling limit", a.limits.cool_cap + " %");
      if (a.spike_now) why.append(el("small", t("spike")));
      if (a.sources?.length) {
        const active = a.sources[a.active_idx ?? 0];
        if (active?.readings?.length)
          pair(why, "Messquelle|Reading source", active.readings.join(" · "));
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
              "Δ bedeutet Raum minus Zuluft. Plus steht für trockenere Zuluft, Minus für feuchtere. Für die Differenz in Prozentpunkten rechnet AA die Zuluft auf Raumtemperatur um. Wie stark die Raumfeuchte sinkt, hängt vom Luftaustausch ab.|Δ means room minus supply. Positive means drier supply, negative means wetter. Percentage points compare both at room temperature. The actual change depends on air exchange.",
            ),
            "note",
          ),
        );
    }
    const external = {
      fan: "Lüfter|Fan",
      automation: "Automatik|Automation",
      dryer: "Entfeuchter|Dehumidifier",
      wait_reason: "Wartegrund|Waiting for",
      locked: "Sperre|Lock",
      location: "Standort|Location",
      need: "Bedarf|Demand",
      priority_until: "Vorrang bis|Priority until",
    };
    if (Object.keys(a.external || {}).length) {
      const ext = section("ext", "Gerätestatus|Devices");
      for (const [k, v] of Object.entries(a.external))
        pair(
          ext,
          external[k] || k,
          v === "on" ? t("An|On") : v === "off" ? t("Aus|Off") : v,
        );
    }
    const reports = { ...a.details, ...a.reference_details };
    let facts;
    const group = (title) => {
      if (!facts) {
        const more = section(
          "stats",
          "Messqualität, Statistiken und Zahlen, nach denen keiner gefragt hat|Sensor quality, statistics and numbers nobody asked for",
        );
        facts = el("div", null, "facts");
        more.append(facts);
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
            "AA bewertet die Feuchteentwicklung. Ein Lüfterdefekt lässt sich daraus allein nicht ableiten.|Humidity trends alone cannot establish fan failure.",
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
      for (const [name, rate, unit] of [
        ["Temperatur|Temperature", a.temp_rate, " °C/h"],
        ["Relative Feuchte|Relative humidity", a.rh_rate, t(" %-Pkt./h| pp/h")],
        ["Absolute Feuchte|Absolute humidity", a.ah_rate, " g/m³/h"],
      ]) {
        if (Number.isFinite(rate))
          pair(rates, name, (rate >= 0.05 ? "+" : "") + n(rate) + unit);
      }
    }
    if (Object.keys(reports).length) {
      const quality = group(
        "Messqualität · Sensoren und letzte Meldungen|Sensor quality · latest reports",
      );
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
      for (const [id, x] of Object.entries(reports)) {
        const state = this.h.states[id];
        const line = el("div", null, "note");
        line.append(el("b", state?.attributes?.friendly_name || id));
        if (state?.attributes?.friendly_name) line.append(el("small", id));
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
        if (x.skew) pair(line, "Zeitversatz|Report gap", n(x.skew, 0) + " min");
        if (x.issue) line.append(el("small", t(x.issue), "warn"));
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
          ([, v]) => v.attributes.air_advisor || v.attributes.aa_reference,
        )
        .map(([id, v]) => [
          id,
          v.attributes.room,
          v.attributes.aa_labels,
          v.attributes.aa_reference,
          v.attributes.group,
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
    const box = el("div");
    box.style.cssText = "display:grid;gap:12px;padding:10px 0";
    const field = (title, input) => {
      const label = el("label", title);
      label.style.cssText = "display:grid;gap:6px";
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
    const rooms = Object.entries(this.h.states)
      .filter(([, v]) => v.attributes.air_advisor)
      .map(([k, v]) => [k, v.attributes.room]);
    const view = c.view || (c.entity ? "compact" : "overview");
    select(
      t("Darstellung", "View"),
      [
        ["compact", t("A · Kompakt", "A · Compact")],
        ["detail", t("B · Raumdetails", "B · Details")],
        ["overview", t("C · Übersicht", "C · Overview")],
      ],
      view,
      (view) => update({ view }),
    );
    const groups = Object.values(this.h.states).filter(
      (s) => s.attributes.aa_reference,
    );
    select(
      t("Außenwerte anzeigen · Außenreferenz", "Outside · reference"),
      [
        [
          "",
          t(
            "Automatisch · nur in C ohne Raumauswahl",
            "Automatic · unfiltered overview C",
          ),
        ],
        ["off", t("Ausblenden", "Hide")],
        ["auto", t("Standardreferenz anzeigen", "Show default reference")],
        ...groups.map((s) => [s.attributes.aa_reference, s.attributes.group]),
      ],
      c.outdoor || "",
      (v) => update({ outdoor: v || undefined }),
    );
    const title = el("input");
    title.value = c.title || "";
    title.onchange = () => update({ title: title.value.trim() || undefined });
    field(t("Überschrift", "Title"), title);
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
          entities: m === "include" ? (c.entity ? [c.entity] : []) : undefined,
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
          mode === "exclude" ? t("Ausblenden", "Hide") : t("Anzeigen", "Show"),
        ),
      );
      for (const [id, name] of rooms)
        check(name, list.includes(id), (on) =>
          update({ [key]: on ? [...list, id] : list.filter((x) => x !== id) }),
        );
    }
    if (view !== "detail") {
      check(
        t("Zuluft bei Raumtemperatur", "Supply at room temperature"),
        c.potential !== false,
        (potential) => update({ potential }),
      );
      check(
        t(
          "Feuchteunterschied · Raum minus Zuluft",
          "Humidity difference · room minus supply",
        ),
        c.difference ?? view === "compact",
        (difference) => update({ difference }),
      );
      check(
        t("Details beim Antippen", "Tap for details"),
        c.popup !== false,
        (popup) => update({ popup }),
      );
    }
    check(t("Nur Handlungsbedarf", "Action only"), !!c.action, (action) =>
      update({ action }),
    );
    check(
      t("Mehrspaltig bei genügend Platz", "Responsive columns"),
      !!c.columns,
      (columns) => update({ columns }),
    );
    check(t("Zusammenfassung", "Summary"), c.summary !== false, (summary) =>
      update({ summary }),
    );
    if (mode !== "one") {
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
                (delta === 1 ? t("nach unten", "down") : t("nach oben", "up")),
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
    if (
      view !== "detail" &&
      rooms.some(([id]) => passive(this.h.states[id].attributes))
    ) {
      box.append(
        el(
          "b",
          t("Nur Raumklima · Zusatzwerte", "Climate only · extra readings"),
        ),
      );
      for (const [key, de, en] of [
        ["show_dew", "Taupunkt", "Dew point"],
        ["show_co2", "CO₂", "CO₂"],
        ["show_trend", "Änderung pro Stunde", "Hourly change"],
        ["show_day", "Tagesminimum und -maximum", "Daily minimum and maximum"],
      ])
        check(
          t(de, en),
          c[key] ?? ["show_day", "show_dew"].includes(key),
          (v) => update({ [key]: v }),
        );
    }
    check(
      t("Raumsymbole mit farbigem Hintergrund", "Room icons on tinted circles"),
      c.room_symbols !== false,
      (v) => update({ room_symbols: v }),
    );
    check(t("Trendpfeile", "Trend arrows"), c.trend_arrows !== false, (v) =>
      update({ trend_arrows: v }),
    );
    check(
      t(
        "Grenzen und Zielwerte unter den Balken",
        "Show limits and targets below scales",
      ),
      !!c.show_targets,
      (v) => update({ show_targets: v }),
    );
    select(
      t("Verlauf beim Öffnen", "History on opening"),
      [
        [
          "auto",
          t(
            "Nur bei reiner Raumklimaanzeige öffnen",
            "Open for climate-only rooms",
          ),
        ],
        ["yes", t("Immer öffnen", "Always expand")],
        ["no", t("Eingeklappt lassen", "Keep collapsed")],
      ],
      c.history_open == null ? "auto" : c.history_open ? "yes" : "no",
      (v) => update({ history_open: v === "auto" ? undefined : v === "yes" }),
    );
    select(
      t("Zeitraum", "History duration"),
      [6, 12, 24, 48].map((n) => [String(n), n + " h"]),
      String(c.hours || 12),
      (n) => update({ hours: Number(n) }),
    );
    const labels = Object.entries(
      Object.assign(
        {},
        ...Object.values(this.h.states)
          .filter((x) => x.attributes.air_advisor)
          .map((x) => x.attributes.aa_labels || {}),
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
    this.replaceChildren(box);
  }
}
if (!customElements.get(tag)) {
  customElements.define("air-advisor-editor", Editor);
  customElements.define(tag, Advisor);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: tag,
    name: "Air Advisor",
    description: "Lüftung · Ventilation",
    preview: true,
  });
}
