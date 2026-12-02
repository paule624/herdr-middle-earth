// Middle-earth: the shared kit. Palette, faces, the Fellowship's roster and each hero's look,
// and the small pieces every role draws: text, portraits, status gems, banners, buttons.
// Plain JavaScript checked against Herdr's types (tools/check.sh); the shapes below are JSDoc.

/** A colour as Herdr's API takes it. @typedef {`#${string}`} Couleur */
/** An agent's status. @typedef {"working" | "blocked" | "done" | "idle"} Statut */
/**
 * A hero: who an agent is on the map.
 * @typedef {object} Hero
 * @property {string} name        "Gandalf", "Frodon" (a 25th agent: "Gandalf II")
 * @property {string} epithet     "le Gris", "fils d'Arathorn"
 * @property {string} id          sprite folder in art/compagnie ("gandalf")
 * @property {string} race        "istar" | "humain" | "elfe" | "nain" | "hobbit"
 * @property {string} item        what it holds: staff, sword, bow, axe, light, spade, book
 * @property {"palantir" | "mine" | "chasse" | "champ"} trade  where it works for commands and thinking
 * @property {boolean} small      a hobbit
 * @property {1 | 2 | 3} region   1 the Shire and Bree, 2 Rivendell and Isengard, 3 Rohan, Erebor, Gondor
 * @property {string} prog        the program's name ("Claude Code")
 * @property {number} seed        a stable hash of the terminal's address
 */

import { div, image, svg } from "gpui-kit";
import { h_flex } from "gpui-base";
import { agents, spaces, shared, setShared, run, settings } from "herdr";
import { isDemo, demoAgents, demoSpaces } from "./demo.js";
import { COMPAGNIE } from "./data/compagnie-data.js";
import { t, lang } from "./i18n.js";

export const ART = "mods/middle-earth/art";
export const art = (n) => `${ART}/${n}.svg`;

// fonts (SIL OFL, in fonts/)
export const DECO = "Cinzel Decorative";
export const TITRE = "Cinzel";
export const TEXTE = "Alegreya Sans";

/** The interface palette. */
export const P = /** @type {const} */ ({
  ink: "#3a2716", inkSoft: "#6b4c2c", inkFaint: "#8f7352",
  parch: "#ecdcb4", parchHi: "#f6ebcd", parchLo: "#dcc493", parchEdge: "#b8955f",
  leather: "#22170f", leatherHi: "#33241a", leatherLo: "#150e09", well: "#1a120c",
  gold: "#d9a441", goldHi: "#f2c25a", goldLo: "#8a6334",
  cream: "#f3e6c4", muted: "#cbb68c", dim: "#927d5e",
  red: "#b8312a",
  working: "#5fa84a", blocked: "#c8412f", done: "#d9a441", idle: "#8d89a8",
});
/** @type {Record<string, Couleur>} */
export const TONE = { working: P.working, blocked: P.blocked, done: P.done, idle: P.idle };

export function hash(s) {
  let h = 2166136261;
  for (const c of String(s ?? "")) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); }
  return h >>> 0;
}

/** The agents and spaces to draw: the real ones, or the demo's invented ones. */
export const lesAgents = () => (isDemo() ? demoAgents() : agents());
export const lesEspaces = () => (isDemo() ? demoSpaces() : spaces());
/** The window's zoom (event positions and sizes are window px; layout values are not). */
export const zoom = () => Number(settings()?.zoom) || 1;

/** Runs an app command for a click, except in the demo (its heroes have no terminal). */
export const agir = (cmd, args) => (isDemo() ? null : run(cmd, args));

// ------------------------------------------------------------------ heroes
// The sprites are drawn by tools/compagnie.py.
// Every agent becomes a member of the Fellowship (then of its friends), in the order agents
// appear; a name stays with its terminal while it lives (shared "tdm.roster"). Hobbits are men
// drawn smaller.
const ROSTER = [
  { fr: "Gandalf", en: "Gandalf", efr: "le Gris", een: "the Grey", id: "gandalf" },
  { fr: "Aragorn", en: "Aragorn", efr: "fils d'Arathorn", een: "son of Arathorn", id: "aragorn" },
  { fr: "Legolas", en: "Legolas", efr: "Vertefeuille", een: "Greenleaf", id: "legolas" },
  { fr: "Gimli", en: "Gimli", efr: "fils de Glóin", een: "son of Glóin", id: "gimli" },
  { fr: "Frodon", en: "Frodo", efr: "Sacquet", een: "Baggins", id: "frodon" },
  { fr: "Sam", en: "Sam", efr: "Gamegie", een: "Gamgee", id: "sam" },
  { fr: "Boromir", en: "Boromir", efr: "fils de Denethor", een: "son of Denethor", id: "boromir" },
  { fr: "Merry", en: "Merry", efr: "Brandebouc", een: "Brandybuck", id: "merry" },
  { fr: "Pippin", en: "Pippin", efr: "Touque", een: "Took", id: "pippin" },
  { fr: "Galadriel", en: "Galadriel", efr: "dame de la Lórien", een: "Lady of Lórien", id: "galadriel" },
  { fr: "Elrond", en: "Elrond", efr: "seigneur de Fondcombe", een: "Lord of Rivendell", id: "elrond" },
  { fr: "Arwen", en: "Arwen", efr: "Undómiel", een: "Undómiel", id: "arwen" },
  { fr: "Bilbon", en: "Bilbo", efr: "Sacquet", een: "Baggins", id: "bilbon" },
  { fr: "Éowyn", en: "Éowyn", efr: "du Rohan", een: "of Rohan", id: "eowyn" },
  { fr: "Faramir", en: "Faramir", efr: "capitaine du Gondor", een: "Captain of Gondor", id: "faramir" },
  { fr: "Théoden", en: "Théoden", efr: "roi du Rohan", een: "King of Rohan", id: "theoden" },
  { fr: "Thorin", en: "Thorin", efr: "Écu-de-Chêne", een: "Oakenshield", id: "thorin" },
  { fr: "Saroumane", en: "Saruman", efr: "le Blanc", een: "the White", id: "saroumane" },
  { fr: "Radagast", en: "Radagast", efr: "le Brun", een: "the Brown", id: "radagast" },
  { fr: "Éomer", en: "Éomer", efr: "maréchal du Rohan", een: "Marshal of Rohan", id: "eomer" },
  { fr: "Haldir", en: "Haldir", efr: "de la Lórien", een: "of Lórien", id: "haldir" },
  { fr: "Balin", en: "Balin", efr: "fils de Fundin", een: "son of Fundin", id: "balin" },
  { fr: "Glorfindel", en: "Glorfindel", efr: "de Fondcombe", een: "of Rivendell", id: "glorfindel" },
  { fr: "Celeborn", en: "Celeborn", efr: "seigneur de la Lórien", een: "Lord of Lórien", id: "celeborn" },
];
// each hero's home region on the map (1 the Shire and Bree, 2 Rivendell and Isengard, 3 Rohan, Erebor, Gondor)
const REGION = {
  Gandalf: 2, Aragorn: 1, Legolas: 2, Gimli: 3, Frodo: 1, Sam: 1, Boromir: 3, Merry: 1, Pippin: 1, Galadriel: 2,
  Elrond: 2, Arwen: 2, Bilbo: 1, "Éowyn": 3, Faramir: 3, "Théoden": 3, Thorin: 3, Saruman: 2, Radagast: 1,
  "Éomer": 3, Haldir: 2, Balin: 3, Glorfindel: 2, Celeborn: 2,
};
const KEY = "tdm.roster";

/** Each living agent's place in the roster: kept, new agents take the first free one. */
export function roster() {
  const kept = shared(KEY) ?? {};
  const live = agents().map((a) => a.address);
  const next = {};
  const used = new Set();
  for (const a of live) if (kept[a] !== undefined && !used.has(kept[a])) { next[a] = kept[a]; used.add(kept[a]); }
  const fresh = live.filter((a) => next[a] === undefined).sort((x, y) => x.localeCompare(y, "en", { numeric: true }));
  let i = 0;
  for (const a of fresh) {
    while (used.has(i)) i++;
    next[a] = i; used.add(i);
  }
  return next;
}

/** Saves the roster when it changed (call from a timer or an event, never from render). */
export function keepRoster() {
  const next = roster();
  if (JSON.stringify(next) !== JSON.stringify(shared(KEY) ?? {})) setShared(KEY, next);
}

// each character's people (for the card); the look, trade and gear come from compagnie-data.js
const RACE = {
  gandalf: "istar", saroumane: "istar", radagast: "istar",
  aragorn: "humain", boromir: "humain", faramir: "humain", theoden: "humain", eomer: "humain", eowyn: "humain",
  legolas: "elfe", galadriel: "elfe", elrond: "elfe", arwen: "elfe", haldir: "elfe", glorfindel: "elfe", celeborn: "elfe",
  gimli: "nain", thorin: "nain", balin: "nain",
  frodon: "hobbit", sam: "hobbit", merry: "hobbit", pippin: "hobbit", bilbon: "hobbit",
};

/**
 * The hero who lives in a terminal (demo addresses "demo-N" are roster entry N).
 * @param {string} address
 * @param {{ key?: string, name?: string, shell?: boolean } | null} [program]
 * @param {string | null} [app]
 * @returns {Hero}
 */
export function heroOf(address, program, app) {
  const h = hash(address);
  const i = String(address).startsWith("demo-") ? Number(String(address).slice(5)) : roster()[address] ?? (h % ROSTER.length);
  return heroAt(i, h, program, app);
}

/** How many characters there are to choose from. */
export const CAST_SIZE = ROSTER.length;

/** Gives the terminal at `address` the character at place `i` of the roster; whoever had it takes the other's. */
export function setHero(address, i) {
  const cur = { ...roster() };
  const other = Object.keys(cur).find((a) => a !== address && cur[a] === i);
  if (other) cur[other] = cur[address];
  cur[address] = i;
  setShared(KEY, cur);
}

/**
 * The character at place `i` of the roster.
 * @param {number} i
 * @param {number} [h]  the seed of whoever plays it
 * @param {{ key?: string, name?: string, shell?: boolean } | null} [program]
 * @param {string | null} [app]
 * @returns {Hero}
 */
export function heroAt(i, h = i, program = null, app = null) {
  const r = ROSTER[i % ROSTER.length];
  const en = lang() === "en";
  const lap = Math.floor(i / ROSTER.length);              // a 25th agent: "Gandalf II"
  const num = lap ? ` ${["", "II", "III", "IV", "V"][Math.min(lap, 4)]}` : "";
  const c = COMPAGNIE[r.id] ?? { small: false, item: "sword", trade: "chasse" };
  return {
    name: (en ? r.en : r.fr) + num, epithet: en ? r.een : r.efr, id: r.id, race: RACE[r.id] ?? "humain",
    item: c.item, trade: c.trade, small: c.small,
    region: /** @type {1 | 2 | 3} */ (REGION[r.en] ?? 1 + ((h >>> 4) % 3)),
    prog: program?.name ?? app ?? "", seed: h,
  };
}
/** "Gandalf le Gris". @param {Hero} h */
export const heroLine = (h) => `${h.name} ${h.epithet}`;
/** "magicien · mage", "hobbit · jardinier". @param {Hero} h */
export const heroKind = (h) => `${t("race")[h.race] ?? h.race} · ${t("gear")[h.item] ?? ""}`;

// ------------------------------------------------------------------ pieces
/** Text in Alegreya Sans. @param {unknown} s @param {number} [size] @param {Couleur} [color] @param {number} [weight] */
export const txt = (s, size = 14, color = /** @type {Couleur} */ (P.cream), weight = 700) =>
  div().font_family(TEXTE).font_weight(weight).text_size(size).text_color(color).child(String(s ?? ""));
/** A title in Cinzel. @param {unknown} s @param {number} [size] @param {Couleur} [color] @param {string} [face] */
export const title = (s, size = 16, color = /** @type {Couleur} */ (P.goldHi), face = TITRE) =>
  div().font_family(face).font_weight(700).text_size(size).text_color(color).child(String(s ?? ""));

/** A hero's portrait: the head and shoulders of its own map sprite, `size` tall. */
export function portrait(h, size = 27) {
  const bw = Math.round(size * 0.9);
  const k = Math.round(size * 1.7);                    // the 24-px figure, cropped to its top ~60 %
  return div().flex_none().relative().w(bw).h(size).overflow_hidden()
    .child(image(`${ART}/compagnie/${h.id}/still.png`).absolute().left(Math.round((bw - k) / 2)).top(-Math.round(size * 0.06)).w(k).h(k));
}

/** A small status jewel; "blocked" pulses. */
export function gem(st, key, size = 10) {
  const c = TONE[st] ?? P.dim;
  let el = div().flex_none().w(size).h(size).rounded(size).bg(c).border(1).border_color("#00000066");
  if (st === "blocked") el = el.id(`gem-${key}`).loop("opacity", { from: 0.35, to: 1, period: 900 });
  return el;
}

/** A realm's banner: a cloth pennant in its colour with a gold charge. */
/** @type {Couleur[]} */
const CLOTH = ["#7c2a24", "#2c4a7a", "#3c6436", "#5b3a6e", "#8a5a1e", "#25595c", "#6e2a46", "#4a4f5a"];
const CHARGES = ["etoile", "tour", "epee", "lune", "chene", "couronne", "cle", "coupe"];
export function banner(key, h = 36) {
  const x = hash(key);
  const w = Math.round(h * 0.7);
  return div().relative().flex_none().w(w).h(h)
    .child(svg(art("banniere")).absolute().left(0).top(0).w(w).h(h).text_color(CLOTH[x % CLOTH.length]))
    .child(svg(art("banniere-bord")).absolute().left(0).top(0).w(w).h(h).text_color(P.gold))
    .child(svg(art(`charge-${CHARGES[(x >>> 4) % CHARGES.length]}`)).absolute().left(Math.round(w * 0.22)).top(Math.round(h * 0.16)).w(Math.round(w * 0.56)).h(Math.round(w * 0.56)).text_color(P.goldHi));
}

/** A heading flourish. */
/** A heading flourish. @param {Couleur} [color] @param {number} [w] */
export const fleuron = (color = /** @type {Couleur} */ (P.goldLo), w = 80) => svg(art("fleuron")).w(w).h(Math.round(w * 12 / 80)).text_color(color).flex_none();

/** A flat embossed button (parchment or leather face). */
export function button(id, label, onClick, { tip = null, dark = false } = {}) {
  const bg = dark ? P.leatherHi : P.parchHi;
  const fg = dark ? P.cream : P.ink;
  let el = h_flex().id(id).flex_none().h(26).px(10).gap(5).items_center().justify_center().cursor_pointer()
    .rounded(3).bg(bg).border(1).border_color(dark ? P.goldLo : P.parchEdge)
    .hover((s) => s.bg(dark ? "#3e2c1f" : "#fff6dc").border_color(P.gold))
    .active((s) => s.bg(dark ? P.leatherLo : P.parchLo))
    .on_mouse_down("left", (_e, cx) => cx.stop_propagation())
    .child(div().font_family(TITRE).font_weight(700).text_size(12).text_color(fg).child(label));
  if (tip) el = el.tooltip(tip);
  return el.on_click(onClick);
}

export const clip = (s, n) => { s = String(s ?? ""); return s.length > n ? s.slice(0, n - 1) + "…" : s; };
export const folder = (p) => String(p ?? "").replace(/^\/Users\/[^/]+|^\/home\/[^/]+/, "~");
export const hhmm = (d = new Date()) => `${String(d.getHours()).padStart(2, "0")}:${String(d.getMinutes()).padStart(2, "0")}`;
export const isNight = (d = new Date()) => d.getHours() >= 20 || d.getHours() < 7;
