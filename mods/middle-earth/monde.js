// Middle-earth's geography for the heroes: the three regions, their places (where each kind of
// work is done), and walking: routes along the road, legs timed at each hero's own pace.
// Movement logic adapted from World of Codecraft's place.js (MIT, Kevin Pardo).

import { ROAD } from "./terre-data.js";
import { VILLAGE } from "./village-data.js";

// Each region has a place for every kind of work, close together, so a hero switching tasks walks
// a short way; the long walks are home to the fire and back.
//   champ    thinking          fields
//   foret    reading, search   a forest edge, ravens circling
//   palantir web search        a seeing-stone / a notice board
//   combat   editing           a battlefield: orcs, goblins, wargs, a troll
//   mine     shell commands    a mine
//   feu      idle              the camp fire
//   salle    done              the hall where the quest is handed in
//   route    working, nothing known (another agent than Claude Code): walks the road
/**
 * A region's places, each a list of spots [x, y] (world px); `route` is the stretch of road
 * [x0, x1] its heroes walk when nothing more is known.
 * @typedef {{ champ: number[][], foret: number[][], chasse: number[][], palantir: number[][], combat: number[][],
 *   mine: number[][], feu: number[][], salle: number[][], route: number[] }} Region
 */
/** A stretch walked from a to b between times t0 and t1 (ms). @typedef {{ a: number[], b: number[], t0: number, t1: number }} Leg */
/** A hero's body: where it stands (x, y), where it goes (goal), why (group), the legs left. @typedef {{ x: number, y: number, goal: number[], group: string | null, legs: Leg[] }} Corps */

/** @type {Record<1 | 2 | 3, Region>} */
export const REGIONS = {
  1: { // the Shire and Bree
    champ: [[110, 470], [250, 474], [140, 560], [300, 556], [400, 500], [200, 516]],
    foret: [[700, 262], [780, 262], [860, 256], [925, 266]],      // (none behind the inn: a walker cannot go around a place it stands in)
    chasse: [[690, 318], [800, 306], [880, 300]],
    palantir: [[470, 352], [500, 360]],
    combat: [[540, 560], [680, 610], [760, 540]],
    mine: [[480, 132], [452, 140], [510, 140]],
    feu: [[610, 462], [708, 464], [636, 432], [690, 430], [584, 440], [736, 442], [652, 496], [608, 496], [712, 498]],
    salle: [[560, 338], [600, 340], [520, 338], [640, 342]],
    route: [250, 820],
  },
  2: { // Rivendell, Moria, Fangorn, Isengard
    champ: [[1075, 198], [1125, 200], [1100, 226], [1140, 222]],
    foret: [[1470, 450], [1470, 512], [1455, 560]],
    chasse: [[1520, 440], [1500, 484]],
    palantir: [[1668, 592], [1700, 602]],
    combat: [[1780, 470], [1880, 560], [1720, 600]],
    mine: [[1700, 226], [1668, 232], [1732, 232]],
    feu: [[1090, 462], [1188, 464], [1116, 432], [1170, 430], [1064, 440], [1216, 442], [1132, 496], [1088, 496], [1192, 498]],
    salle: [[1280, 292], [1240, 294], [1320, 294], [1200, 296]],
    route: [1050, 1950],
  },
  3: { // Rohan, Erebor, Minas Tirith
    champ: [[2370, 520], [2440, 556], [2500, 520], [2390, 580], [2470, 590]],
    foret: [[2600, 288], [2550, 280], [2630, 310]],
    chasse: [[2380, 432], [2460, 440], [2300, 440]],
    palantir: [[2228, 592], [2258, 602]],
    combat: [[2560, 470], [2720, 560], [2400, 600], [2620, 620]],
    mine: [[2596, 190], [2516, 250], [2410, 350]],      // apart: a miner's swing and its ore take 165 px
    feu: [[2470, 322], [2568, 324], [2496, 292], [2550, 290], [2444, 300], [2596, 302], [2512, 356], [2468, 356], [2572, 358]],
    salle: [[2800, 404], [2760, 412], [2840, 412], [2720, 414]],
    route: [1950, 2800],
  },
};
export const FIRES = [[660, 470], [1140, 470], [2520, 330]];

const dist = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1]);
const ROAD_S = ROAD.reduce((acc, p, i) => (acc.push(i ? acc[i - 1] + dist(ROAD[i - 1], p) : 0), acc), []);

/** The closest point of the road to p: { p, s (arc length), i (segment) }. */
function onRoad(p) {
  let best = null;
  for (let i = 0; i < ROAD.length - 1; i++) {
    const a = ROAD[i], b = ROAD[i + 1];
    const dx = b[0] - a[0], dy = b[1] - a[1], L2 = dx * dx + dy * dy || 1;
    const t = Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2));
    const q = [a[0] + t * dx, a[1] + t * dy];
    const d = dist(p, q);
    if (!best || d < best.d) best = { d, p: q, s: ROAD_S[i] + t * Math.sqrt(L2), i };
  }
  return best;
}

/** The road point at a given x (for patrols). */
export function roadAt(x) {
  for (let i = 0; i < ROAD.length - 1; i++) {
    const a = ROAD[i], b = ROAD[i + 1];
    if (x >= a[0] && x <= b[0]) { const k = (x - a[0]) / (b[0] - a[0] || 1); return [x, a[1] + (b[1] - a[1]) * k + 8]; }
  }
  return [x, ROAD[ROAD.length - 1][1] + 8];
}

/** The places on the map (tools/village.py): left edge and ground line, in world px. */
export const BUILDINGS = [
  { k: "grange", x: 6, y: 182 },
  { k: "smial", x: 66, y: 304 },
  { k: "puits", x: 295, y: 296 },
  { k: "etal1", x: 252, y: 420 },
  { k: "etal2", x: 122, y: 420 },
  { k: "panneau", x: 408, y: 330 },
  { k: "taverne", x: 487, y: 312 },
  { k: "temple", x: 1176, y: 272 },
  { k: "tour", x: 1544, y: 600 },
  { k: "caserne", x: 2012, y: 600 },
  { k: "atelier", x: 2288, y: 272 },
  { k: "hotel", x: 2649, y: 352 },
];

// what a walker goes around off the road: each place's ground (the lower part of its sprite, as
// drawn by tools/village.py) and the lakes, as boxes [x0, y0, x1, y1] in world px
export const OBSTACLES = [
  ...BUILDINGS.filter((b) => b.k !== "panneau").map((b) => {
    const [w, h] = VILLAGE[b.k];
    return [b.x + 3, Math.round(b.y - h * 0.45), b.x + w - 3, b.y];
  }),
  [168, 70, 420, 160], [1300, 545, 1410, 585],                                               // Lake Evendim, the pond
];
const PAD = 12;

/** Does segment a-b cross box o (grown by PAD)? Liang-Barsky. */
function crosses(a, b, o) {
  const x0 = o[0] - PAD, y0 = o[1] - PAD, x1 = o[2] + PAD, y1 = o[3] + PAD;
  let t0 = 0, t1 = 1;
  const dx = b[0] - a[0], dy = b[1] - a[1];
  for (const [p, q] of [[-dx, a[0] - x0], [dx, x1 - a[0]], [-dy, a[1] - y0], [dy, y1 - a[1]]]) {
    if (p === 0) { if (q < 0) return false; continue; }
    const r = q / p;
    if (p < 0) { if (r > t1) return false; if (r > t0) t0 = r; }
    else { if (r < t0) return false; if (r < t1) t1 = r; }
  }
  return t0 < t1 && t1 > 0.001 && t0 < 0.999;
}

const length = (pts) => pts.reduce((s, p, i) => (i ? s + dist(pts[i - 1], p) : 0), 0);

/** a-b, going around the obstacles in the way (by the shortest side of each), as points. */
function around(a, b, depth = 4) {
  const o = OBSTACLES.find((x) => crosses(a, b, x));
  if (!o || depth === 0) return [a, b];
  const m = PAD + 2;
  const c = { tl: [o[0] - m, o[1] - m], tr: [o[2] + m, o[1] - m], bl: [o[0] - m, o[3] + m], br: [o[2] + m, o[3] + m] };
  const sides = [[c.tl, c.tr], [c.bl, c.br], [c.tl, c.bl], [c.tr, c.br], [c.tl], [c.tr], [c.bl], [c.br]];
  let best = null;
  for (const side of sides) {
    const via = side.length === 2 && dist(a, side[1]) < dist(a, side[0]) ? [side[1], side[0]] : side;
    const pts = [a, ...via, b];
    if (pts.slice(1).some((p, i) => crosses(pts[i], p, o))) continue;
    const L = length(pts);
    if (!best || L < best.L) best = { L, pts };
  }
  if (!best) return [a, b];
  const out = [a];
  for (let i = 1; i < best.pts.length; i++) out.push(...around(best.pts[i - 1], best.pts[i], depth - 1).slice(1));
  return out;
}

/** Points from a to b: straight when close, else onto the road, along it, and off it; around
 *  buildings and lakes off the road. */
function route(a, b) {
  if (dist(a, b) < 180) return around(a, b);
  const ra = onRoad(a), rb = onRoad(b);
  const pts = around(a, ra.p);
  if (ra.s < rb.s) for (let i = ra.i + 1; i <= rb.i; i++) pts.push(ROAD[i]);
  else for (let i = ra.i; i > rb.i; i--) pts.push(ROAD[i]);
  pts.push(...around(rb.p, b));
  return pts.filter((p, i) => i === 0 || dist(p, pts[i - 1]) > 2);
}

/** Walk anim for a step: towards the viewer = walk_d*, away = walk_u*. */
export const walkAnim = (dx, dy) => (dy > 0 || (dy === 0 && dx < 0) ? (dx <= 0 ? "walk_dl" : "walk_dr") : (dx >= 0 ? "walk_ur" : "walk_ul"));

/** Every hero's body: where it stands, where it goes, the legs it walks. Lives in the map's view. */
export class Mobilite {
  constructor() {
    /** @type {Map<string, Corps>} */
    this.mob = new Map();
  }

  /** Where a body is at time t, and the leg it walks (null when standing). */
  pos(m, t) {
    for (const l of m.legs) {
      if (t < l.t0) return { x: l.a[0], y: l.a[1], leg: l };
      if (t < l.t1) {
        const k = (t - l.t0) / (l.t1 - l.t0);
        return { x: l.a[0] + (l.b[0] - l.a[0]) * k, y: l.a[1] + (l.b[1] - l.a[1]) * k, leg: l };
      }
    }
    return { x: m.x, y: m.y, leg: null };
  }

  /** Sends a body towards goal (walking at speed px/s), or snaps it there (live = false). */
  go(addr, goal, group, speed, t, live, start) {
    let m = this.mob.get(addr);
    if (!m) { const s = start ?? goal; m = { x: s[0], y: s[1], goal: s, group: null, legs: [] }; this.mob.set(addr, m); }
    if (m.goal[0] === goal[0] && m.goal[1] === goal[1]) { m.group = group; return m; }
    if (!live) { m.x = goal[0]; m.y = goal[1]; m.goal = goal; m.group = group; m.legs = []; return m; }
    const here = this.pos(m, t);
    const pts = route([here.x, here.y], goal);
    m.legs = [];
    let t0 = t;
    for (let i = 1; i < pts.length; i++) {
      const t1 = t0 + (dist(pts[i - 1], pts[i]) / speed) * 1000;
      m.legs.push({ a: pts[i - 1], b: pts[i], t0, t1 });
      t0 = t1;
    }
    m.x = goal[0]; m.y = goal[1]; m.goal = goal; m.group = group;
    return m;
  }

  /** Stops a body where it is now (blocked heroes halt on the spot). */
  halt(addr, t) {
    const m = this.mob.get(addr);
    if (!m) return null;
    if (m.legs.length) { const p = this.pos(m, t); m.x = Math.round(p.x); m.y = Math.round(p.y); m.goal = [m.x, m.y]; m.legs = []; }
    m.group = "halte";
    return m;
  }

  /** Drops bodies whose agent is gone. */
  keep(alive) { for (const k of [...this.mob.keys()]) if (!alive.has(k)) this.mob.delete(k); }
}
