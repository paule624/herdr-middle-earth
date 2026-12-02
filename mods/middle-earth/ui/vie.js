// Middle-earth lives on its own: hens peck by the Shire's barn, a farmer walks the lane beside the
// fields, a peasant the one between them, a merchant waits at his stall, a cat dozes on the Prancing Pony's
// step, a stag grazes by the Old Forest, fish leap in the Brandywine, sparrows cross the Shire, a
// crow keeps watch on Isengard, guards walk before Edoras and Minas Tirith (with a lantern at night),
// and chimneys smoke. Positions follow the clock (redrawn by the map's frame timer).
// Sprites: this project's bestiary (tools/bestiaire.py); files face left, "-g" right, "-n" night.

import { div, image } from "gpui-kit";
import { ART } from "./kit.js";
import { CREATURES } from "../data/bestiaire-data.js";

const CRE = `${ART}/bestiaire`;

/** A creature pose drawn with its feet at (x, y). */
function pose(sp, p, x, y, right, night, id) {
  const D = CREATURES[sp]?.[p];
  if (!D) return null;
  let el = image(`${CRE}/${sp}/${p}${right ? "-g" : ""}${night ? "-n" : ""}.png`).absolute().left(Math.round(x - D.ax)).top(Math.round(y - D.ay)).w(D.w).h(D.h);
  if (id) el = el.id(id);
  return el;
}

/** Two poses swapping in place (clamped opacity loops), e.g. a hen standing and pecking. */
function swap(sp, a, b, x, y, right, night, period, id) {
  const A = pose(sp, a, x, y, right, night, `${id}-a`), B = pose(sp, b, x, y, right, night, `${id}-b`);
  if (!A || !B) return [];
  return [A.loop("opacity", { from: 7, to: -6, period, easing: "linear" }), B.loop("opacity", { from: -6, to: 7, period, easing: "linear" })];
}

const PAUSE = 2500;   // a walker stops this long at each end of its round, looking around

/** A walker's round between (x0, y0) and (x1, y1) at v px/s, with a pause at each end: where its
 *  feet go now (the end of the current stretch), how long until it gets there, where it is now
 *  (for the depth sort), its facing, whether it moves, and the stretch's number. */
function patrol(t, x0, x1, y0, y1, v, seed) {
  const L = Math.hypot(x1 - x0, y1 - y0) || 1;
  const go = (L / v) * 1000;
  const cycle = 2 * (go + PAUSE);
  const ph = (t + seed * 3779) % cycle;
  const n = Math.floor((t + seed * 3779) / cycle);
  const at = (k) => ({ x: x0 + (x1 - x0) * k, y: y0 + (y1 - y0) * k });
  if (ph < go) { const k = ph / go; return { ...at(k), to: at(1), left: go - ph, right: x1 > x0, moving: true, seg: `${n}a` }; }
  if (ph < go + PAUSE) return { ...at(1), to: at(1), left: 16, right: x1 > x0, moving: false, seg: `${n}b` };
  if (ph < 2 * go + PAUSE) { const k = 1 - (ph - go - PAUSE) / go; return { ...at(k), to: at(0), left: 2 * go + PAUSE - ph, right: x0 > x1, moving: true, seg: `${n}c` }; }
  return { ...at(0), to: at(0), left: 16, right: x0 > x1, moving: false, seg: `${n}d` };
}

/** Villagers' rounds: [sprite, x0, x1, y0, y1, speed px/s, seed, id]. @type {Array<[string, number, number, number, number, number, number, string]>} */
const WALKERS = [
  // the Shire's two along the lanes beside the fields, not across them: a hero works in every row
  ["fermier", 30, 30, 440, 604, 18, 3, "fermier"],
  ["paysanne", 345, 345, 432, 604, 22, 7, "paysanne"],
  ["garde", 2690, 2900, 446, 446, 16, 11, "garde-0"],
  ["garde", 2030, 2210, 616, 616, 19, 16, "garde-1"],
];

/** What changes in the villagers' drawing at time t (their stretch and step). */
export function vieSig(t) {
  return WALKERS.map(([, x0, x1, y0, y1, v, seed]) => {
    const p = patrol(t, x0, x1, y0, y1, v, seed);
    return `${p.seg}${p.moving ? Math.floor((t + seed * 13) / 300) % 2 : ""}`;
  }).join(",");
}

/** Everything alive in the world at time t, as { z, el } for the depth sort. */
export function vie(t, night) {
  const out = [];
  const add = (y, el) => { if (el) out.push({ z: y, el: Array.isArray(el) ? div().absolute().left(0).top(0).children(el) : el }); };

  if (!night) {
    // hens by the barn
    [[150, 332, false], [196, 318, true], [246, 336, false], [282, 326, true]].forEach(([x, y, r], i) =>
      add(y, swap("poule", "debout", "picore", x, y, r, false, 1300 + i * 270, `poule-${i}`)));
    // sparrows crossing the Shire
    for (let k = 0; k < 3; k++) {
      const per = 14000 + k * 2600;
      const R = CREATURES.moineau;
      if (!R) break;
      add(0, div().id(`moineau-${k}`).absolute().w(0).h(0)
        .loop("left", { from: 40 + k * 40, to: 900 - k * 60, period: per })
        .loop("top", { from: 60 + k * 30, to: 120 + k * 18, period: per / 3.1 })
        .child(image(`${CRE}/moineau/vol0.png`).id(`moi0-${k}`).absolute().left(-R.vol0.w / 2).top(-R.vol0.h / 2).w(R.vol0.w).h(R.vol0.h).loop("opacity", { from: 7, to: -6, period: 220, easing: "linear" }))
        .child(image(`${CRE}/moineau/vol1.png`).id(`moi1-${k}`).absolute().left(-R.vol1.w / 2).top(-R.vol1.h / 2).w(R.vol1.w).h(R.vol1.h).loop("opacity", { from: -6, to: 7, period: 220, easing: "linear" })));
    }
    // the stag by the Old Forest: grazes, raises its head now and then
    add(292, swap("cerf", "broute", "alerte", 905, 292, false, false, 6200, "cerf"));
  }

  // walkers: the feet go natively to the end of the current stretch
  for (const [sp, x0, x1, y0, y1, v, seed, id] of WALKERS) {
    const p = patrol(t, x0, x1, y0, y1, v, seed);
    const step = p.moving && Math.floor((t + seed * 13) / 300) % 2 === 0 ? "pas" : "debout";
    const D = CREATURES[sp]?.[step];
    if (!D) continue;
    const el = div().id(`marcheur-${id}`).absolute().left(Math.round(p.to.x)).top(Math.round(p.to.y)).w(0).h(0)
      .transition("left", { duration: Math.max(16, p.left), easing: "linear" })
      .transition("top", { duration: Math.max(16, p.left), easing: "linear" })
      .child(image(`${CRE}/${sp}/${step}${p.right ? "-g" : ""}${night ? "-n" : ""}.png`).absolute().left(-D.ax).top(-D.ay).w(D.w).h(D.h));
    add(p.y, el);
    if (sp === "garde" && night) {
      add(p.y + 1, div().id(`lanterne-${id}`).absolute().left(Math.round(p.to.x - 30)).top(Math.round(p.to.y - 70)).w(60).h(60).rounded(30).bg("#ffcf6a").opacity(0.22)
        .transition("left", { duration: Math.max(16, p.left), easing: "linear" }).transition("top", { duration: Math.max(16, p.left), easing: "linear" }));
    }
  }
  add(430, pose("marchand", "debout", 232, 430, false, night, "marchand"));

  // the cat on the Prancing Pony's step
  add(322, pose("chat", "assis", 618, 322, false, night, "chat"));
  // the crow on Isengard
  add(402, swap("corbeau", "perche", "croasse", 1604, 404, true, night, 4200, "corbeau-tour"));

  // fish leaping in the Brandywine
  [[1004, 140, 0], [996, 470, 1], [1006, 590, 2]].forEach(([x, y, k]) => {
    const F = CREATURES.poisson?.saut;
    if (!F) return;
    const per = 3600 + k * 1300;
    add(y, image(`${CRE}/poisson/saut${night ? "-n" : ""}.png`).id(`poisson-${k}`).absolute().left(x - F.ax).w(F.w).h(F.h)
      .loop("top", { from: y - F.ay + 6, to: y - F.ay - 16, period: per / 2 })
      .loop("opacity", { from: -3, to: 1.2, period: per }));
  });

  // chimney smoke: the Prancing Pony, the forge (darker), Minas Tirith
  /** @type {Array<[number, number, `#${string}`, number]>} */
  const CHIMNEYS = [[528, 150, "#e8e2d4", 0], [2420, 132, "#8a8580", 1], [2744, 70, "#e8e2d4", 2]];
  CHIMNEYS.forEach(([x, y, c, j]) => {
    for (let k = 0; k < 3; k++) {
      const per = 3000 + k * 600 + j * 300;
      add(0, div().id(`fumee-${j}-${k}`).absolute().left(x + k * 4).w(7 + k * 2).h(7 + k * 2).bg(c)
        .loop("top", { from: y - k * 8, to: y - 50 - k * 8, period: per, easing: "linear" })
        .loop("opacity", { from: 0.7, to: 0, period: per, easing: "linear" }));
    }
  });
  // the forge's glow
  add(0, div().id("forge-lueur").absolute().left(2340).top(200).w(90).h(60).rounded(30).bg("#ff8a3c")
    .loop("opacity", { from: night ? 0.18 : 0.06, to: night ? 0.38 : 0.14, period: 900 }));
  return out;
}

