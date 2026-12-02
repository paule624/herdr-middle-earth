// A hero's trades and gestures. Each hero's own trade (for commands and thinking) comes with its
// character (data/compagnie-data.js), chosen so its gear fits: axes mine, swords and bows drill at
// a target, staves and elven light gaze into the palantír, spades work the fields. But it plies the
// others too, one task after the other: every trade whose gesture is drawn for it (tools/gestes.py
// gives any hero a pick and a spade). A trade pinned to a character (a setting, from the card) is
// kept for every task.

import { GESTES } from "../data/gestes-data.js";
import { knows } from "./quete.js";

/** @typedef {import("./heros.js").Hero} Hero */

export const TRADES = ["chasse", "mine", "champ", "palantir"];

/** The trades a hero may ply. @param {{ id: string }} h */
export const tradesOf = (h) => TRADES.filter((t) => GESTES[h.id]?.[t]);

/** The trade a hero plies on its task number `tache`; `kept`: the trade pinned to its character, if any. */
export function tradeOf(h, tache = 0, kept = null) {
  const own = h.trade ?? "chasse", list = tradesOf(h);
  if (kept && list.includes(kept)) return kept;
  if (list.length < 2) return own;
  return list[(Math.max(0, list.indexOf(own)) + tache) % list.length];     // its own first, then round
}

/** The gesture a hero plays in a scene, or null where none is drawn for it. A scene may have a second
 *  one (the fields: digging, then the harvest; the forest's edge: scouting, then splitting logs): it
 *  changes each time the hero's work brings it back there, which is every task when it is kept to
 *  that trade or when the scene is no trade. */
export function gestureOf(h, scene, tache = 0, kept = null) {
  const g = GESTES[h.id], second = g?.[`${scene}2`];
  if (!second) return g?.[scene] ?? null;
  const list = tradesOf(h);
  const round = !TRADES.includes(scene) || (kept && list.includes(kept)) || list.length < 2 ? 1 : list.length;
  return Math.floor(tache / round) % 2 ? second : g[scene];
}

// what a hero is made for: its people's trade goes faster under its hands, another slower (the
// pace of the gesture)
const APT = { nain: { mine: 1.3, champ: 0.8 }, hobbit: { champ: 1.3, mine: 0.8 }, elfe: { chasse: 1.3, mine: 0.8 },
  istar: { palantir: 1.3, mine: 0.8 }, humain: { chasse: 1.15 } };
export const aptitude = (h, trade) => APT[h.race]?.[trade] ?? 1;

/** The branch of a hero's work a scene belongs to (core/quete.js): its masteries. */
export const branchOf = (scene) => (scene === "combat" || scene === "test" ? "combat" : TRADES.includes(scene) ? scene : null);

/** The pace of a hero's gesture in a scene: what its people are made for, and its talents there
 *  (`sheet`: its character's; `all`: every talent shown). */
export function paceOf(h, scene, sheet, all = false) {
  const b = branchOf(scene);
  if (!b) return 1;
  return aptitude(h, scene) * (knows(sheet, b, 2, all) ? 1.25 : knows(sheet, b, 0, all) ? 1.1 : 1);
}

// every gesture of the cast strikes to the right (the figures face the viewer, weapons out right)
export const faceOf = (_h) => 1;
