// Terre du Milieu: the shared kit. Palette, faces, the Fellowship's roster and each hero's look,
// and the small pieces every role draws: text, portraits, status gems, banners, buttons.
// Plain JavaScript checked against Herdr's types (tools/check.sh); the shapes below are JSDoc.

/** A colour as Herdr's API takes it. @typedef {`#${string}`} Couleur */
/** An agent's status. @typedef {"working" | "blocked" | "done" | "idle"} Statut */
/**
 * A hero: who an agent is on the map.
 * @typedef {object} Hero
 * @property {string} name        "Gandalf", "Frodon" (a 25th agent: "Gandalf II")
 * @property {string} epithet     "le Gris", "fils d'Arathorn"
 * @property {Classe} cls         its gesture class (decides its trade and its action loop)
 * @property {string} race        "humain" | "elfe" | "nain" | "istar" (wizards)
 * @property {boolean} small      a hobbit, drawn at 66 %
 * @property {1 | 2 | 3} region   1 the Shire and Bree, 2 Rivendell and Isengard, 3 Rohan, Erebor, Gondor
 * @property {string} prog        the program's name ("Claude Code")
 * @property {number} seed        a stable hash of the terminal's address
 * @property {string} key         sprite folder in art/heros ("elf-mage-gris")
 * @property {string} base        the sprite it was repainted from, or itself ("elf-mage")
 * @property {string} portrait    legacy pixel portrait path (unused since portraits are cut from sprites)
 */
/** @typedef {"mage" | "guerrier" | "rodeur" | "pretre" | "artificier" | "voleur"} Classe */

import { div, image, svg } from "gpui-kit";
import { h_flex } from "gpui-base";
import { agents, spaces, shared, setShared, run, settings } from "herdr";
import { isDemo, demoAgents, demoSpaces } from "./demo.js";
import { HEROES } from "./heros-data.js";
import { t, lang } from "./i18n.js";

export const ART = "mods/terre-du-milieu/art";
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
// The sprites are World of Codecraft's (MIT, Kevin Pardo): elves, dwarves and men, six classes.
// Every agent becomes a member of the Fellowship (then of its friends), in the order agents
// appear; a name stays with its terminal while it lives (shared "tdm.roster"). Hobbits are men
// drawn smaller.
const ROSTER = [
  { fr: "Gandalf", en: "Gandalf", efr: "le Gris", een: "the Grey", sprite: "elf-mage-gris" },
  { fr: "Aragorn", en: "Aragorn", efr: "fils d'Arathorn", een: "son of Arathorn", sprite: "human-ranger" },
  { fr: "Legolas", en: "Legolas", efr: "Vertefeuille", een: "Greenleaf", sprite: "elf-ranger" },
  { fr: "Gimli", en: "Gimli", efr: "fils de Glóin", een: "son of Glóin", sprite: "dwarf-warrior" },
  { fr: "Frodon", en: "Frodo", efr: "Sacquet", een: "Baggins", sprite: "human-ranger", small: true },
  { fr: "Sam", en: "Sam", efr: "Gamegie", een: "Gamgee", sprite: "human-artificer", small: true },
  { fr: "Boromir", en: "Boromir", efr: "fils de Denethor", een: "son of Denethor", sprite: "human-warrior" },
  { fr: "Merry", en: "Merry", efr: "Brandebouc", een: "Brandybuck", sprite: "human-warrior", small: true },
  { fr: "Pippin", en: "Pippin", efr: "Touque", een: "Took", sprite: "human-rogue", small: true },
  { fr: "Galadriel", en: "Galadriel", efr: "dame de la Lórien", een: "Lady of Lórien", sprite: "elf-priest" },
  { fr: "Elrond", en: "Elrond", efr: "seigneur de Fondcombe", een: "Lord of Rivendell", sprite: "elf-mage" },
  { fr: "Arwen", en: "Arwen", efr: "Undómiel", een: "Undómiel", sprite: "elf-priest" },
  { fr: "Bilbon", en: "Bilbo", efr: "Sacquet", een: "Baggins", sprite: "human-artificer", small: true },
  { fr: "Éowyn", en: "Éowyn", efr: "du Rohan", een: "of Rohan", sprite: "elf-warrior" },
  { fr: "Faramir", en: "Faramir", efr: "capitaine du Gondor", een: "Captain of Gondor", sprite: "human-ranger" },
  { fr: "Théoden", en: "Théoden", efr: "roi du Rohan", een: "King of Rohan", sprite: "human-warrior" },
  { fr: "Thorin", en: "Thorin", efr: "Écu-de-Chêne", een: "Oakenshield", sprite: "dwarf-warrior" },
  { fr: "Saroumane", en: "Saruman", efr: "le Blanc", een: "the White", sprite: "elf-mage-blanc" },
  { fr: "Radagast", en: "Radagast", efr: "le Brun", een: "the Brown", sprite: "elf-mage-brun" },
  { fr: "Éomer", en: "Éomer", efr: "maréchal du Rohan", een: "Marshal of Rohan", sprite: "human-warrior" },
  { fr: "Haldir", en: "Haldir", efr: "de la Lórien", een: "of Lórien", sprite: "elf-ranger" },
  { fr: "Balin", en: "Balin", efr: "fils de Fundin", een: "son of Fundin", sprite: "dwarf-priest" },
  { fr: "Glorfindel", en: "Glorfindel", efr: "de Fondcombe", een: "of Rivendell", sprite: "elf-warrior" },
  { fr: "Celeborn", en: "Celeborn", efr: "seigneur de la Lórien", een: "Lord of Lórien", sprite: "elf-priest" },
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

// a sprite key is "<race>-<class>[-<repaint>]" (World of Codecraft's names); repainted ones are wizards
const RACE_FR = { human: "humain", elf: "elfe", dwarf: "nain" };
const CLS_FR = { mage: "mage", warrior: "guerrier", ranger: "rodeur", priest: "pretre", artificer: "artificier", rogue: "voleur" };
const PORTRAIT_CLS = { mage: "mage", warrior: "guerrier", ranger: "rodeur", priest: "pretre", artificer: "artificier", rogue: "voleur" };

/** The hero who lives in a terminal. */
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
  const r = ROSTER[i % ROSTER.length];
  const en = lang() === "en";
  const lap = Math.floor(i / ROSTER.length);              // a 25th agent: "Gandalf II"
  const num = lap ? ` ${["", "II", "III", "IV", "V"][Math.min(lap, 4)]}` : "";
  const [raceEn, clsEn, paint] = r.sprite.split("-");
  const race = paint ? "istar" : RACE_FR[raceEn];
  return {
    name: (en ? r.en : r.fr) + num, epithet: en ? r.een : r.efr, cls: /** @type {Classe} */ (CLS_FR[clsEn]), race, small: Boolean(r.small),
    region: /** @type {1 | 2 | 3} */ (REGION[r.en] ?? 1 + ((h >>> 4) % 3)),
    prog: program?.name ?? app ?? "", seed: h,
    key: r.sprite, base: `${raceEn}-${clsEn}`,
    portrait: paint ? `${ART}/h-${r.sprite}` : `${ART}/h-${RACE_FR[raceEn]}-${PORTRAIT_CLS[clsEn]}`,
  };
}
/** "Gandalf le Gris". @param {Hero} h */
export const heroLine = (h) => `${h.name} ${h.epithet}`;

// ------------------------------------------------------------------ pieces
/** Text in Alegreya Sans. @param {unknown} s @param {number} [size] @param {Couleur} [color] @param {number} [weight] */
export const txt = (s, size = 14, color = /** @type {Couleur} */ (P.cream), weight = 700) =>
  div().font_family(TEXTE).font_weight(weight).text_size(size).text_color(color).child(String(s ?? ""));
/** A title in Cinzel. @param {unknown} s @param {number} [size] @param {Couleur} [color] @param {string} [face] */
export const title = (s, size = 16, color = /** @type {Couleur} */ (P.goldHi), face = TITRE) =>
  div().font_family(face).font_weight(700).text_size(size).text_color(color).child(String(s ?? ""));

/** A hero's portrait: a bust cut from its own map sprite (so it always matches), `size` tall. */
export function portrait(h, size = 27) {
  const S = (HEROES[h.key] ?? HEROES[h.base])?.stand ?? { w: 50, h: 85 };
  const bw = Math.round(size * 0.8);
  const k = (size * 1.75) / S.h;                       // the top ~57 % of the figure: head and chest
  const w = Math.round(S.w * k), hh = Math.round(S.h * k);
  return div().flex_none().relative().w(bw).h(size).overflow_hidden()
    .child(image(`${ART}/heros/${h.key}/stand.png`).absolute().left(Math.round((bw - w) / 2)).top(Math.round(size * 0.02)).w(w).h(hh));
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
