// Middle-earth: the shared kit of the views. Palette, faces, and the small pieces every role draws:
// text, portraits, status gems, banners, buttons. Who each hero is: core/heros.js.
// Plain JavaScript checked against Herdr's types (tools/check.sh); the shapes below are JSDoc.

/** A colour as Herdr's API takes it. @typedef {`#${string}`} Couleur */

import { div, image, svg } from "gpui-kit";
import { h_flex } from "gpui-base";
import { host } from "../adapters/herdr.js";
import { hash } from "../core/hash.js";
import { t } from "./i18n.js";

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

/** The window's zoom (event positions and sizes are window px; layout values are not). */
export const zoom = () => host.zoom();

/** "Gandalf le Gris". @param {import("../core/heros.js").Hero} h */
export const heroLine = (h) => `${h.name} ${h.epithet}`;
/** "magicien · mage", "hobbit · jardinier". @param {import("../core/heros.js").Hero} h */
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
