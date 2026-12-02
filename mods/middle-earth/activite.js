// What each hero is doing while Herdr says "working", from the Claude Code hook
// (integrations/claude-code/middle-earth-activity.py → ~/.local/state/middle-earth/<terminal>.json),
// and the scenes it plays once it has walked to the right place in its region:
//   champ     thinking            tends the fields, clods of earth flying
//   foret     reading, searching  scouts a forest edge, ravens circling
//   palantir  web search          gazes into a seeing-stone, violet glow
//   combat    editing code        fights an orc, a goblin, a warg or a spectre; every successful
//                                 edit or command is a blow, 4 blows fell it and the next one comes;
//                                 3 failed tools in a task bring a troll (8 blows); a failed tool =
//                                 the hero is hit ("Ouch!")
//   mine      shell commands      swings at the rock face, sparks and chips
//   medite    compacting          sits cross-legged, runes orbiting, a crystal pulsing (on the spot)
//   test      running tests       strikes a training dummy (on the spot); passed = it falls
// plus, wherever the hero is: a will-o'-the-wisp per running subagent, a wax seal on a git commit,
// a messenger bird flying east on a git push, "· · ·" while it thinks.
// Anti-zapping: a scene changes only once asked for a while and held long enough, longer when it
// means walking somewhere else.
// Adapted from World of Codecraft's activite.js (MIT, Kevin Pardo).

import { div, image } from "gpui-kit";
import { home, readTextFile, setShared, shared } from "herdr";
import { P, TITRE, ART, hash, heroOf } from "./kit.js";
import { CREATURES } from "./data/bestiaire-data.js";
import { GESTES } from "./data/gestes-data.js";
import { t as tr } from "./i18n.js";
import { demoActivity } from "./demo.js";
import { Quete, SKILL_EVERY, fiche, hasSkill, knows, niveau, talent } from "./quete.js";

/**
 * What the hook writes for a terminal (~/.local/state/middle-earth/<terminal>.json).
 * @typedef {object} Activite
 * @property {"pense" | "eclaire" | "code" | "commande" | "test" | "web" | "medite" | "fini"} act  what it does now
 * @property {number} [coups]     successful edits and commands this task (blows of the gesture)
 * @property {number} [frappes]   successful edits since the terminal first worked (blows on the foe); an older hook has none
 * @property {number} [err]       consecutive failed tools; errT the last one (ms)
 * @property {number} [errT]
 * @property {number} [errTache]  failed tools this task (3+: a troll)
 * @property {number} [subs]      running subagents (wisps)
 * @property {number} [tache]     prompt counter (seeds the foes)
 * @property {{ ok: boolean, t: number }} [essai]  the last test run
 * @property {number} [commitT]   last git commit (ms)
 * @property {number} [pushT]     last git push (ms)
 * @property {number} [t]         last event (ms)
 */
/** @typedef {"champ" | "foret" | "palantir" | "combat" | "mine" | "chasse" | "medite" | "test"} Scene */

const CRE = `${ART}/bestiaire`;
const FX = `${ART}/effets`;
const POLL = 1000;
const STABLE = 6000, HOLD = 15000;             // a scene on the spot
const STABLE_GO = 12000, HOLD_GO = 35000;      // a scene that sends the hero walking
const FRESH = 15 * 60_000;
const BLOWS = 4, BOSS_BLOWS = 8, BOSS_AFTER = 3;
const RESULT = 5000;
const SCENE_OF = { pense: "metier", commande: "metier", eclaire: "foret", web: "palantir", code: "combat", medite: "medite", test: "test" };
export const TRAVEL = new Set(["champ", "foret", "palantir", "combat", "mine", "chasse"]);
// each hero's own trade (for commands and thinking) comes with its character (compagnie-data.js),
// chosen so its gear fits: axes mine, swords and bows drill at a target, staves and elven light
// gaze into the palantír, spades work the fields. But it plies the others too, one task after the
// other: every trade whose gesture is drawn for it (tools/gestes.py gives any hero a pick and a
// spade). A trade pinned to a character (shared, by the card) is kept for every task.
export const TRADES = ["chasse", "mine", "champ", "palantir"];
const PINS = "tdm.metiers";
/** The trades a hero may ply. */
export const tradesOf = (h) => TRADES.filter((t) => GESTES[h.id]?.[t]);
/** The trade pinned to a character, or null: it changes with each task. */
export const pinned = (id) => /** @type {Record<string, string> | null} */ (shared(PINS))?.[id] ?? null;
export function pin(id, trade) {
  const cur = { .../** @type {Record<string, string>} */ (shared(PINS) ?? {}) };
  if (trade) cur[id] = trade; else delete cur[id];
  setShared(PINS, cur);
}
export function tradeOf(h, tache = 0) {
  const own = h.trade ?? "chasse", list = tradesOf(h), kept = pinned(h.id);
  if (kept && list.includes(kept)) return kept;
  if (list.length < 2) return own;
  return list[(Math.max(0, list.indexOf(own)) + tache) % list.length];     // its own first, then round
}
/** The gesture a hero plays in a scene, or null where none is drawn for it. A scene may have a second
 *  one (the fields: digging, then the harvest; the forest's edge: scouting, then splitting logs): it
 *  changes each time the hero's work brings it back there, which is every task when it is kept to
 *  that trade or when the scene is no trade. */
export function gestureOf(h, scene, tache = 0) {
  const g = GESTES[h.id], second = g?.[`${scene}2`];
  if (!second) return g?.[scene] ?? null;
  const list = tradesOf(h), kept = pinned(h.id);
  const round = !TRADES.includes(scene) || (kept && list.includes(kept)) || list.length < 2 ? 1 : list.length;
  return Math.floor(tache / round) % 2 ? second : g[scene];
}
// what a hero is made for: its people's trade goes faster under its hands, another slower (the
// pace of the gesture)
const APT = { nain: { mine: 1.3, champ: 0.8 }, hobbit: { champ: 1.3, mine: 0.8 }, elfe: { chasse: 1.3, mine: 0.8 },
  istar: { palantir: 1.3, mine: 0.8 }, humain: { chasse: 1.15 } };
export const aptitude = (h, trade) => APT[h.race]?.[trade] ?? 1;
/** The branch of a hero's work a scene belongs to (quete.js): its masteries. */
export const branchOf = (scene) => (scene === "combat" || scene === "test" ? "combat" : TRADES.includes(scene) ? scene : null);
/** The pace of a hero's gesture in a scene: what its people are made for, and its talents there. */
export function paceOf(h, scene, demo = false) {
  const b = branchOf(scene);
  if (!b) return 1;
  return aptitude(h, scene) * (knows(h.id, b, 2, demo) ? 1.25 : knows(h.id, b, 0, demo) ? 1.1 : 1);
}
// each region's foes: the Shire and Bree (wargs, goblins), Rivendell and Isengard (orcs, goblins,
// a spectre near the Moria), Rohan and Gondor (orcs, Uruk-hai, wargs)
const FOES = { 1: ["loup", "gobelin", "loup"], 2: ["orque", "gobelin", "spectre", "orque"], 3: ["orque", "uruk", "loup", "uruk"] };
// every gesture of the cast strikes to the right (the figures face the viewer, weapons out right)
export const faceOf = (_h) => 1;
// how a foe answers each frame of a hero's gesture (tools/gestes.py): P stands ready, A attacks,
// T is hit; the blows land on the frames the gesture draws them, the parry meets the attack
const REPLY = {
  tranche: "PPPPPPPPPTTTTPPPPPPP", salve: "PPPPPPPPTTPTTPTTPPPP", fracas: "PPPPPPPPTTTTPPPPPPPP", foudre: "PPPPPPPTTTTTPPPPPPPP",
  etoiles: "PPPPPPPPPPTTTTTPPPPP", moisson: "PPPPPPPPPPPPPPPPPPPP", anneau: "PPPPPPPPPAAAAPPPPPPP",
  epee: "PPPPPTTTPAAAAPPPPTTTPPPP", hache: "APPPPPTTTPPA", pelle: "APPPPPTTTPPA", tir: "PPPPPPPPPPPTTTPPPAAAAPPP",
  baton: "PPPPPPAAAAPPPPPPPPPPPPPPPTTTPPPP", lumiere: "PPPPPPAAAAPPPPPPPPPPPPPPPTTTPPPP",
};
// a hero's master stroke (quete.js) is owed on every few blows of a task (SKILL_EVERY) and plays as
// soon as the hero is at its work with a gesture to play (it may be walking there, or reading); it starts a moment
// after it is decided, the time for its view to be made
const SKILL_LEAD = 250, SKILL_REST = 4000, SKILL_KEPT = 120000;
// a foe felled while the hero is elsewhere (still at its trade, or walking to its fight) falls once
// it is there, if that is not too late; a few wait at most, and they fall one after the other
const FALL = 1300, FALL_KEPT = 120000, FALLS_KEPT = 3;
// the gesture a hero plays now (its master stroke while one runs) and when that one began
const gestOf = (u, sc) => u.pose?.stroke ?? GESTES[u.h.id]?.[sc];
const beganAt = (u) => u.pose?.at ?? null;
// a master stroke plays once: its last frame is held until the map takes the gesture back
const held = (seq, u) => (beganAt(u) === null ? seq : [...seq, ...Array(10).fill(seq[seq.length - 1])]);
const boss = (s) => (s?.errTache ?? 0) >= BOSS_AFTER;
/** The blows that land on the foe: the edits (quete.js counts its foes on the same number); every blow with an older hook. */
const strikes = (s) => s.frappes ?? s.coups ?? 0;
// (a hero with the second talent of combat fells a foe in one blow less)
const blowsFor = (s, addr, h) => (boss(s) ? BOSS_BLOWS : BLOWS - (h && knows(h.id, "combat", 1, addr.startsWith("demo-")) ? 1 : 0));
const recent = (t, ms) => Boolean(t) && Date.now() - t < ms;

function wanted(u, s, now) {
  if (u.a.status !== "working" || !s || now - (s.t ?? 0) > FRESH) return null;
  const sc = SCENE_OF[s.act] ?? null;
  return sc === "metier" ? tradeOf(u.h, s.tache ?? 0) : sc;
}

export function foe(addr, tache, n, region) {
  const pool = FOES[region] ?? FOES[1];
  return pool[hash(`${addr}:${tache}:${n}`) % pool.length];
}

export class Activites {
  constructor() {
    this.files = new Map();
    this.scenes = new Map();
    this.hits = new Map();
    this.timer = null;
    this.busy = false;
    this.quete = new Quete();         // experience and levels, credited as the files are read
    this.late = new Set();            // terminals that were working at the last reading
    this.caught = false;              // the ledger was read once since the map came up
    this.specials = new Map();        // terminal -> when its hero's master stroke began
    this.owed = new Map();            // terminal -> since when a master stroke is owed to its hero
    this.due = new Map();             // terminal -> the foes felled whose fall is still to be seen
  }

  scene(addr) { return this.off ? null : this.scenes.get(addr)?.scene ?? null; }
  /** The gesture of the hero `h` of the terminal at `addr` in a scene, for the task it is on. */
  gesture(addr, h, scene) { return gestureOf(h, scene, this.files.get(addr)?.tache ?? 0); }
  file(addr) { return this.files.get(addr) ?? null; }

  /** Polls the activity files while some agent works; notifies only when something visible changes. */
  watch(cx, list, off) {
    this.list = list;
    this.off = off;
    // the quest's ledger is read even with the animations off, and once when the map comes up
    const need = !this.caught || list.some((u) => u.a.status === "working" || this.late.has(u.a.address))
      || (!off && list.some((u) => this.scenes.has(u.a.address) || this.quete.up(u.a.address)));
    if (need && !this.timer) this.timer = cx.timer.every(POLL, (cx) => this.poll(cx));
    else if (!need && this.timer) { this.timer.cancel(); this.timer = null; }
  }

  async poll(cx) {
    if (this.busy) return;
    this.busy = true;
    let changed = false;
    try {
      const now = Date.now();
      const dir = `${home()}/.local/state/middle-earth`;
      const read = async (a) => { try { return JSON.parse((await readTextFile(`${dir}/${a.address}.json`)) ?? "null"); } catch { return null; } };
      this.quete.begin();
      let book = null;
      try { book = JSON.parse((await readTextFile(`${dir}/quete.json`)) ?? "null"); } catch { book = null; }
      if (book && typeof book === "object") {
        const ids = new Map((this.list ?? []).map((u) => [u.a.address, u.h.id]));
        const us = new Map((this.list ?? []).map((u) => [u.a.address, u]));
        this.quete.ledger(book, (addr) => ids.get(addr) ?? null, (addr) => heroOf(addr).id, (addr) => {
          const u = us.get(addr);
          return u ? { trade: tradeOf(u.h, this.files.get(addr)?.tache ?? 0), apt: (b) => aptitude(u.h, b) } : null;
        });
      }
      const booked = this.quete.booked;
      this.caught = true;
      for (const u of this.list ?? []) {
        const a = u.a;
        if (a.status !== "working") {
          // one last reading once the work stops: its final blows, its commit, its push
          if (this.late.delete(a.address) && !booked) this.quete.read(a.address, u.h.id, await read(a));
          if (!this.off) changed = this.apply(u, null, now) || changed;
          continue;
        }
        if (!a.address.startsWith("demo-")) this.late.add(a.address);
        if (this.off && booked) continue;                        // animations off: the ledger alone
        let s = null;
        if (a.address.startsWith("demo-")) s = demoActivity(a.address, now);
        else { s = await read(a); if (!booked) this.quete.read(a.address, u.h.id, s); }
        if (this.off) continue;
        if (JSON.stringify(this.files.get(a.address)) !== JSON.stringify(s)) { this.files.set(a.address, s); changed = true; }
        changed = this.apply(u, s, now) || changed;
      }
      for (const u of this.list ?? []) {
        const h = this.hits.get(u.a.address), s = this.files.get(u.a.address);
        const flash = `${h && now - h.at < 900}:${Boolean(s?.errT && s.err > 0 && now - s.errT < 1500)}:${recent(s?.essai?.t, RESULT)}:${recent(s?.commitT, 4000)}:${recent(s?.pushT, 7000)}`;
        if (h && h.flash !== flash) { h.flash = flash; changed = true; }
      }
      const alive = new Set((this.list ?? []).map((u) => u.a.address));
      for (const u of this.list ?? []) {                         // the foes that just fell
        const h = this.hits.get(u.a.address);
        for (const f of [...(this.due.get(u.a.address) ?? []), ...(h?.felled ?? [])]) if (!f.paid) { f.paid = true; if (!this.quete.booked) this.quete.gain(u.a.address, u.h.id, "abattu"); }   // (with a ledger, quete.js counts them)
      }
      changed = this.quete.end(alive) || changed;
      for (const k of [...this.late]) if (!alive.has(k)) this.late.delete(k);
      for (const k of [...this.scenes.keys()]) if (!alive.has(k)) { this.scenes.delete(k); changed = true; }
      for (const h of this.hits.values()) {
        const n = h.felled.length;
        h.felled = h.felled.filter((f) => now - f.at < FALL);
        if (h.felled.length !== n) changed = true;
      }
    } finally { this.busy = false; }
    if (changed) cx.notify();
  }

  /** Anti-zapping decision for one hero; true when its scene changed. */
  apply(u, s, now) {
    const a = u.a;
    const want = wanted(u, s, now);
    if (s) this.blows(a.address, s, now, u.h);
    const st = this.scenes.get(a.address);
    if (!st) {
      if (!want) return false;
      this.scenes.set(a.address, { scene: want, since: now, cand: want, candSince: now });
      return true;
    }
    if (want === st.scene) { st.cand = want; st.candSince = now; return false; }
    if (st.cand !== want) { st.cand = want; st.candSince = now; }
    const atOnce = want === null || want === "medite" || want === "test" || st.scene === "medite" || st.scene === "test";
    const go = TRAVEL.has(want) && TRAVEL.has(st.scene);
    if (atOnce || (now - st.candSince >= (go ? STABLE_GO : STABLE) && now - st.since >= (go ? HOLD_GO : HOLD))) {
      if (!want) this.scenes.delete(a.address);
      else { st.scene = want; st.since = now; }
      return true;
    }
    return false;
  }

  /** When the master stroke of the hero at `addr` began, while it plays (`strip`: its frames). The map
   *  asks for a hero at its work with a gesture playing: a stroke owed to it begins then. */
  special(addr, t, strip) {
    const due = this.owed.get(addr);
    if (due !== undefined && strip) {
      this.owed.delete(addr);
      if (t - due < SKILL_KEPT) this.specials.set(addr, t + SKILL_LEAD);
    }
    const at = this.specials.get(addr);
    return at !== undefined && strip && t - at < (strip.n / strip.fps) * 1000 ? at : null;
  }

  /** The foes falling beside the hero at `addr`. The map asks for a hero at its fight, before it tells
   *  the chronicle and draws the foe: a fall owed to it begins then, when none is playing. */
  falls(addr, now) {
    const h = this.hits.get(addr);
    if (!h) return [];
    const due = (this.due.get(addr) ?? []).filter((f) => now - f.since < FALL_KEPT);
    if (!h.felled.length && due.length) h.felled.push(Object.assign(due.shift(), { at: now }));
    this.due.set(addr, due);
    return h.felled;
  }

  blows(addr, s, now, hero) {
    const region = hero.region;
    let h = this.hits.get(addr);
    const coups = s.coups ?? 0, hits = strikes(s);
    if (!h || coups < h.coups || hits < h.frappes || h.tache !== s.tache) { h = { coups, frappes: hits, at: 0, hit: 0, felled: [], tache: s.tache }; this.hits.set(addr, h); return; }
    if (hits > h.frappes) {
      const B = blowsFor(s, addr, hero);
      const before = Math.floor(h.frappes / B), after = Math.floor(hits / B);
      // edits fell their foes wherever the hero is (quete.js counts them so): the fall waits for it at
      // its fight. An older hook counts every blow: away from the fight, those land on nothing
      if (after > before && (s.frappes !== undefined || this.scenes.get(addr)?.scene === "combat")) {
        const due = (this.due.get(addr) ?? []).filter((f) => now - f.since < FALL_KEPT);
        for (let n = before; n < after; n++) due.push({ species: boss(s) ? "troll" : foe(addr, s.tache, n, region), since: now });
        this.due.set(addr, due.slice(-FALLS_KEPT));
      }
      h.frappes = hits;
      h.hit = now;
    }
    if (coups > h.coups) {
      // not on top of one still playing: blows can come in a burst
      const demo = addr.startsWith("demo-"), every = SKILL_EVERY[niveau(fiche(hero.id, demo).xp).rang];
      if (Math.floor(coups / every) > Math.floor(h.coups / every) && now - (this.specials.get(addr) ?? 0) > SKILL_REST
        && hasSkill(hero.id, demo)) this.owed.set(addr, now);
      h.coups = coups;
      h.at = now;
    }
  }

  /** The anim a scene plays once arrived (null = the status default). */
  anim(addr, h) {
    const sc = this.scene(addr);
    if (!sc) return null;
    if (sc === "foret") return "idle";
    if (sc === "medite") return "rest";
    if (sc === "palantir") return h?.cls === "mage" || h?.cls === "pretre" ? "work" : "idle";
    return "work";
  }

  /** True while the verdict of a test run stands over the hero: the dummy is down, or stood firm, and it strikes no more. */
  verdict(addr) { return recent(this.file(addr)?.essai?.t, RESULT); }

  /** Effects hung from a hero's feet point. `here` = arrived at its scene's place. */
  layers(u, head, night, here) {
    const addr = u.a.address;
    const sc = this.scene(addr);
    const s = this.file(addr);
    const out = [];
    const sfx = night ? "-n" : "";
    const k0 = hash(addr) % 400;

    if (s?.act === "pense" && u.a.status === "working") {
      out.push(div().absolute().left(16).top(head - 8).h(20).px(6).rounded(10).bg(P.parchHi).border(1).border_color(P.leatherHi)
        .flex().items_center().font_family(TITRE).font_weight(700).text_size(13).text_color(P.ink).whitespace_nowrap()
        .frames(["·", "· ·", "· · ·", "· · ·"], 420));
    }
    const drawn = Boolean(GESTES[u.h.id]?.[sc]);      // a hero with the gesture has its effects drawn in its frames
    if (here && sc === "champ") {
      // clods of earth and bits of straw thrown up by the hoe
      for (let k = 0; k < (drawn ? 0 : 4); k++) {
        const per = 900 + k * 170 + k0, side = k % 2 ? -1 : 1;
        out.push(div().id(`motte-${addr}-${k}`).absolute().w(k === 3 ? 2 : 4).h(k === 3 ? 5 : 3).bg(k === 3 ? "#e3c46a" : k === 1 ? "#5e3e22" : "#7a5430")
          .loop("left", { from: side * 6, to: side * (18 + k * 6), period: per, easing: "linear" })
          .loop("top", { from: -2, to: -18 - k * 4, period: per / 2, easing: "ease-out" })
          .loop("opacity", { from: 1, to: 0, period: per, easing: "linear" }));
      }
    }
    if (here && sc === "mine") {
      // sparks off the rock face, and grey chips
      for (let k = 0; k < (drawn ? 0 : 5); k++) {
        const per = 520 + k * 110 + k0 / 2, side = k % 2 ? -1 : 1, spark = k < 3;
        out.push(div().id(`etincelle-${addr}-${k}`).absolute().w(spark ? 3 : 4).h(spark ? 3 : 3).bg(spark ? (k === 1 ? "#ffd66b" : "#ff9a3c") : "#9a958c")
          .loop("left", { from: side * 8, to: side * (20 + k * 7), period: per, easing: "ease-out" })
          .loop("top", { from: head + 30, to: head + 10 - k * 5, period: per / 2, easing: "ease-out" })
          .loop("opacity", { from: 1, to: 0, period: per, easing: "linear" }));
      }
      if (night) out.push(div().absolute().left(-36).top(head + 6).w(72).h(60).rounded(36).bg("#ffb04a").opacity(0.16));
    }
    if (here && sc === "chasse" && u.h.item === "bow" && !drawn) {
      // arrows flying to the target, 76 px to the right
      const knife = false;
      const f = faceOf(u.h);
      for (let k = 0; k < 2; k++) {
        const per = 1250 + k * 160 + k0 / 3;
        out.push(div().id(`trait-${addr}-${k}`).absolute().top(head + 30 + k * 6).w(knife ? 7 : 14).h(2).bg(knife ? "#c9d3dc" : "#7a5430")
          .child(div().absolute().left(f > 0 ? (knife ? 5 : 11) : -1).top(-1).w(3).h(4).bg(knife ? "#e6eef5" : "#b8c4cc"))
          .loop("left", { from: f > 0 ? 12 : -26, to: f > 0 ? 62 : -76, period: per, easing: "linear" })
          .loop("opacity", { from: 1.6, to: -0.4, period: per, easing: "linear" }));
      }
    }
    // the second talent of a trade shows where the hero plies it (quete.js)
    const gifted = here && TRADES.includes(sc) && knows(u.h.id, sc, 1, addr.startsWith("demo-"));
    const beside = this.gesture(addr, u.h, sc)?.foot;  // the span of the rock, the heap or the basket its gesture draws
    const bx = beside ? Math.round((beside[0] + beside[1]) / 2) : 26;
    if (gifted && sc === "mine") {
      // gold in the rock: nuggets leap from it
      for (let k = 0; k < 3; k++) {
        const per = 1300 + k * 260 + k0, side = k === 1 ? 1 : -1;
        out.push(div().id(`pepite-${addr}-${k}`).absolute().w(5).h(4).rounded(1).bg(k === 2 ? "#fff0a8" : "#ffcf3a").border(1).border_color("#a8741a")
          .loop("left", { from: bx - 2, to: bx + side * (10 + k * 7), period: per, easing: "ease-out" })
          .loop("top", { from: -24, to: -44 - k * 6, period: per / 2, easing: "ease-out" })
          .loop("opacity", { from: 1.4, to: 0, period: per, easing: "linear" }));
      }
    }
    if (gifted && sc === "champ") {
      // flowers come up where it digs
      const cols = /** @type {const} */ (["#e0524a", "#f2c84a", "#ffffff", "#e88ab8", "#6aa8e8"]);
      for (let k = 0; k < 5; k++) {
        const x = [-30, -18, 14, bx + 16, bx + 28][k], per = 2600 + k * 420;
        out.push(div().id(`fleur-${addr}-${k}`).absolute().left(x).top(-11).w(8).h(13)
          .loop("opacity", { from: 0.2, to: 1.8, period: per })
          .child(div().absolute().left(3).top(5).w(2).h(8).bg("#3c7a2c"))
          .child(div().absolute().left(0).top(0).w(8).h(7).rounded(4).bg(cols[k]).border(1).border_color("#00000055"))
          .child(div().absolute().left(3).top(2).w(2).h(2).bg(k === 1 ? "#c8742a" : "#f6e27a")));
      }
    }
    if (gifted && sc === "chasse") {
      // a bull's-eye: gold flashes on the target
      const tx = u.h.item === "bow" ? 84 : 51, S = CREATURES._effets["enchant-3"], per = 1500 + k0;
      // a gold ring closes on the bull's-eye, then it flashes
      out.push(div().id(`cerne-${addr}`).absolute().left(tx - 9).top(-45).size(18).rounded(9).border(2).border_color("#ffcf3a")
        .loop("opacity", { from: 0.1, to: 1.3, period: per, easing: "ease-in" }));
      if (S) out.push(image(`${FX}/enchant-3.png`).id(`mille-${addr}`).absolute().left(tx - S.w / 2).top(-36 - S.h / 2).w(S.w).h(S.h)
        .loop("opacity", { from: -0.5, to: 1.5, period: per, easing: "ease-in" }));
    }
    if (gifted && sc === "palantir") {
      // the stone answers: a second, wider halo
      out.push(div().id(`vision-${addr}`).absolute().left(-2).top(-58).w(74).h(64).rounded(37).border(2).border_color("#d8c2ff")
        .loop("opacity", { from: 0, to: 0.7, period: 2300 }));
    }
    if (here && sc === "foret") {
      for (let k = 0; k < 2; k++) {
        const per = 5200 + k * 1700, cx0 = -40 + k * 30, cy0 = head - 34 - k * 14;
        const R = CREATURES.corbeau;
        if (!R) break;
        const f0 = R.vol0, f2 = R.vol2;
        out.push(div().id(`corbeau-${addr}-${k}`).absolute().left(cx0).top(cy0).w(0).h(0)
          .loop("left", { from: cx0 - 30, to: cx0 + 60, period: per })
          .loop("top", { from: cy0 - 8, to: cy0 + 8, period: per / 2.3 })
          .child(image(`${CRE}/corbeau/vol2${sfx}.png`).id(`cb2-${addr}-${k}`).absolute().left(-f2.w / 2).top(-f2.h / 2).w(f2.w).h(f2.h).loop("opacity", { from: 7, to: -6, period: 260 + k * 40, easing: "linear" }))
          .child(image(`${CRE}/corbeau/vol0${sfx}.png`).id(`cb0-${addr}-${k}`).absolute().left(-f0.w / 2).top(-f0.h / 2).w(f0.w).h(f0.h).loop("opacity", { from: -6, to: 7, period: 260 + k * 40, easing: "linear" })));
      }
    }
    if (here && sc === "palantir") {
      // the seeing-stone on its pedestal, at the hero's side: a dark globe with a violet fire inside
      out.push(div().absolute().left(22).top(-26).w(26).h(30)
        .child(div().absolute().left(6).top(16).w(14).h(14).bg("#4a4250").border(1).border_color("#1d1820"))
        .child(div().absolute().left(2).top(26).w(22).h(4).bg("#3a3340"))
        .child(div().id(`halo-pal-${addr}`).absolute().left(-10).top(-12).w(46).h(40).rounded(23).bg("#8a5cff")
          .loop("opacity", { from: 0.05, to: 0.35, period: 1800 }))
        .child(div().absolute().left(3).top(-2).w(20).h(20).rounded(10).bg("#1a0f24").border(1).border_color("#000000"))
        .child(div().id(`feu-pal-${addr}`).absolute().left(8).top(3).w(10).h(10).rounded(5).bg("#b48cff")
          .loop("opacity", { from: 0.3, to: 1, period: 1100 }))
        .child(div().absolute().left(7).top(1).w(3).h(3).bg("#ffffffaa")));
    }
    if (sc === "medite") {
      out.push(image(`${FX}/halo.png`).id(`halo-${addr}`).absolute().left(-33).top(-30).w(66).h(36).opacity(0.7)
        .loop("opacity", { from: 0.25, to: 0.8, period: 2400 }));
      for (let k = 0; k < 3; k++) {
        const per = 3600, y0 = -40;
        out.push(image(`${FX}/etincelle.png`).id(`rune-${addr}-${k}`).absolute().left(-30).top(y0).w(15).h(15)
          .loop("left", { from: -38 + k * 8, to: 30 - k * 8, period: per + k * 500 })
          .loop("top", { from: y0 - 18 + k * 6, to: y0 + 8 - k * 4, period: (per + k * 500) / 2 })
          .loop("opacity", { from: 0.3, to: 1, period: 900 + k * 200 }));
      }
      out.push(div().id(`cristal-${addr}`).absolute().left(-4).top(head - 14).w(8).h(12).rounded(2).bg("#c9a7ff").border(1).border_color("#5b2ca8")
        .loop("top", { from: head - 12, to: head - 18, period: 1800 }).loop("opacity", { from: 0.55, to: 1, period: 1200 }));
    }
    // will-o'-the-wisps: one per running subagent
    const subs = Math.min(4, s?.subs ?? 0);
    for (let k = 0; k < subs; k++) {
      const per = 4200 + k * 900, far = (k % 2 ? -1 : 1) * (70 + k * 30), y0 = head + 10 - k * 9;
      out.push(div().id(`feu-follet-${addr}-${k}`).absolute().left(0).top(y0).size(14).rounded(7).bg("#9ff3ff33")
        .loop("left", { from: -7, to: far, period: per })
        .loop("top", { from: y0, to: y0 - 22, period: per / 3 })
        .child(div().id(`ff-coeur-${addr}-${k}`).absolute().left(4).top(4).size(6).rounded(3).bg("#e6fdff").loop("opacity", { from: 0.6, to: 1, period: 500 + k * 90 })));
    }
    const says = [];
    if (recent(s?.commitT, 4000)) {
      out.push(image(`${FX}/sceau.png`).id(`sceau-${addr}`).absolute().left(-12).top(head - 30).w(24).h(24)
        .loop("top", { from: head - 24, to: head - 34, period: 1400 }));
      says.push([tr("sealed"), "#f6e3a8", P.ink]);
    }
    // git push: a great eagle carries the message away east
    if (recent(s?.pushT, 7000)) {
      out.push(div().id(`aigle-${addr}`).absolute().left(0).top(head - 10).w(0).h(0)
        .loop("left", { from: 0, to: 1100, period: 7000, easing: "ease-in" })
        .loop("top", { from: head - 10, to: head - 170, period: 7000, easing: "linear" })
        .child(image(`${FX}/aigle-0${sfx}.png`).id(`ai0-${addr}`).absolute().left(-25).top(-13).w(50).h(26).loop("opacity", { from: 7, to: -6, period: 420, easing: "linear" }))
        .child(image(`${FX}/aigle-1${sfx}.png`).id(`ai1-${addr}`).absolute().left(-25).top(-13).w(50).h(26).loop("opacity", { from: -6, to: 7, period: 420, easing: "linear" })));
      if (Date.now() - s.pushT < 3500) says.push([tr("sent"), P.parchHi, P.ink]);
    }
    if (recent(s?.essai?.t, RESULT)) says.push(s.essai.ok ? [tr("testsOk"), "#d9f2c4", "#2f5a1c"] : [tr("testsKo"), P.parchHi, P.red]);
    says.forEach(([text, bg, fg], i) => out.push(bubble(text, bg, fg, head - 8 - i * 24)));
    if (s?.errT && (s.err ?? 0) > 0 && Date.now() - s.errT < 1500) {
      out.push(div().id(`coup-recu-${addr}`).absolute().left(-26).top(-14).w(52).h(28).rounded(14).bg("#ff3b3044").loop("opacity", { from: 0.2, to: 1, period: 180 }));
      out.push(div().absolute().left(-36).top(head - 8).h(20).px(5).rounded(3).bg(P.parchHi).border(1).border_color(P.red)
        .flex().items_center().font_family(TITRE).font_weight(700).text_size(12).text_color(P.red).whitespace_nowrap().child(tr("ouch")));
    }
    return out;
  }

  /** The foe or the dummy beside a hero, as its own depth-sorted element: { z, el } or null. */
  creature(u, night, here, t, vue) {
    const addr = u.a.address;
    if (!here || this.off) return null;
    const s = this.file(addr);
    if (!s) return null;
    const sc = this.scene(addr);
    const dummy = sc === "test" || sc === "chasse" || (recent(s.essai?.t, RESULT) && sc !== "combat");
    if (sc !== "combat" && !dummy) return null;
    const side = faceOf(u.h);
    const big = !dummy && boss(s);
    const drawn = Boolean(gestOf(u, sc));
    // an archer shoots from afar (always, once its shot is drawn frame by frame: its arrow flies 84 px)
    const reach = u.h.item === "bow" && (drawn || sc === "chasse") ? 84 : sc === "chasse" ? 46 : big ? 84 : 52;
    const x = Math.round(u.x + side * reach), y = Math.round(u.y + (sc === "chasse" ? 2 : 10));
    const kids = dummy ? this.dummy(u, s, night ? "-n" : "", side, vue, sc) : this.fight(u, s, night ? "-n" : "", side, t, vue);
    // under a gesture's frames, so that the blade, the arrow and the sparks show over what they strike
    return { z: drawn ? u.y - 1 : y + 3, el: div().absolute().left(x).top(y).w(0).h(0).children(kids) };
  }

  dummy(u, s, sfx, side, vue, sc) {
    const D = CREATURES.mannequin;
    if (!D) return [];
    const g = side > 0 ? "" : "-g";
    const at = (pose) => { const p = D[pose]; return image(`${CRE}/mannequin/${pose}${g}${sfx}.png`).absolute().left(-p.ax).top(-p.ay + 4).w(p.w).h(p.h); };
    if (recent(s.essai?.t, RESULT)) return [at(s.essai.ok ? "abattu" : "pret")];
    // a hero whose blows are drawn frame by frame: the dummy takes them on the frames they land
    const gest = gestOf(u, sc), reply = gest && REPLY[gest.name];
    if (reply) {
      const view = vue(`cible-${u.a.address}`, `mannequin:${sfx}`, {
        frames: ["pret", "touche"].map((pose) => ({ src: `${CRE}/mannequin/${pose}${g}${sfx}.png`, x: -D[pose].ax, y: -D[pose].ay + 4, w: D[pose].w, h: D[pose].h })),
        seq: held([...reply].map((c) => (c === "T" ? 1 : 0)), u), fps: gest.fps * (beganAt(u) === null ? u.pose?.pace ?? 1 : 1), w: 0, h: 0,
        phase: beganAt(u) === null ? u.h.seed % 997 : -beganAt(u) },
      `${gest.name}:${beganAt(u) ?? ""}:${u.pose?.pace ?? 1}`);
      return [view ? div().absolute().left(0).top(0).w(0).h(0).child(view) : at("pret")];
    }
    const per = 900 + (hash(u.a.address) % 300);
    return [at("pret").id(`mq0-${u.a.address}`).loop("opacity", { from: 7, to: -6, period: per, easing: "linear" }),
      at("touche").id(`mq1-${u.a.address}`).loop("opacity", { from: -6, to: 7, period: per, easing: "linear" })];
  }

  fight(u, s, sfx, side, t, vue) {
    const addr = u.a.address;
    const h = this.hits.get(addr) ?? { coups: s.coups ?? 0, at: 0, hit: 0, felled: [] };
    const B = blowsFor(s, addr, u.h);
    const sp = boss(s) ? "troll" : foe(addr, s.tache ?? 0, Math.floor(strikes(s) / B), u.h.region);
    const now = Date.now();
    const hit = now - h.hit < 900;
    const out = [];
    let top = 60;
    {
      const D = CREATURES[sp];
      if (!D) return [];
      const g = side > 0 ? "" : "-g";
      top = D.pret.h;
      const sprite = (pose) => { const p = D[pose]; return image(`${CRE}/${sp}/${pose}${g}${sfx}.png`).absolute().left(-p.ax).top(-p.ay + 4).w(p.w).h(p.h); };
      // the foe answers the hero's drawn gesture frame for frame: it attacks, is parried, is hit
      // (asked for even during a real blow, so the view is kept)
      const gest = gestOf(u, "combat"), reply = gest && REPLY[gest.name];
      const view = reply ? vue(`foe-${addr}`, `${sp}:${sfx}`, {
        frames: ["pret", "attaque", "touche"].map((pose) => ({ src: `${CRE}/${sp}/${pose}${g}${sfx}.png`, x: -D[pose].ax, y: -D[pose].ay + 4, w: D[pose].w, h: D[pose].h })),
        seq: held([...reply].map((c) => "PAT".indexOf(c)), u), fps: gest.fps * (beganAt(u) === null ? u.pose?.pace ?? 1 : 1), w: 0, h: 0,
        phase: beganAt(u) === null ? u.h.seed % 997 : -beganAt(u) },
      `${gest.name}:${beganAt(u) ?? ""}:${u.pose?.pace ?? 1}`) : null;
      if (hit) {
        out.push(sprite("touche"));
        out.push(div().id(`impact-${addr}`).absolute().left(-6).top(-D.pret.h / 2 - 4).size(12).rounded(6).bg("#fff6d8").loop("opacity", { from: 1, to: 0, period: 450 }));
      } else if (reply) {
        out.push(view ? div().absolute().left(0).top(0).w(0).h(0).child(view) : sprite("pret"));
      } else {
        const per = 1700 + (hash(addr) % 400);
        out.push(sprite("pret").id(`cr0-${addr}`).loop("opacity", { from: 7, to: -6, period: per, easing: "linear" }));
        out.push(sprite("attaque").id(`cr1-${addr}`).loop("opacity", { from: -6, to: 7, period: per, easing: "linear" }));
      }
    }
    // blows left: pips over the foe, and its name
    const left = B - (strikes(s) % B);
    out.push(div().absolute().left(-2.5 * B).top(-top - 8).flex().gap(1)
      .children(Array.from({ length: B }, (_, i) => div().w(4).h(3).bg(i < left ? "#e5685a" : "#3a2a2a").border(1).border_color("#000000"))));
    out.push(div().absolute().left(-40).top(-top - 24).w(80).flex().justify_center()
      .child(div().px(4).rounded(2).bg("#3a0f0ccc").font_family(TITRE).font_weight(700).text_size(10).text_color("#f2b8a8").child(tr("foes")[sp] ?? sp)));
    for (const f of h.felled) {
      {
        const F = CREATURES[f.species];
        if (!F) continue;
        const p = F.touche;
        out.push(image(`${CRE}/${f.species}/touche${side > 0 ? "" : "-g"}${sfx}.png`).id(`chute-${addr}-${f.at}`).absolute().left(side * 14 - p.ax).top(-p.ay).w(p.w).h(p.h)
          .loop("opacity", { from: 0.9, to: 0, period: FALL }).loop("top", { from: -p.ay, to: -p.ay - 16, period: FALL }));
      }
      out.push(div().id(`poussiere-${addr}-${f.at}`).absolute().left(side * 14 - 14).top(-22).size(28).rounded(14).bg("#e8e2d0aa")
        .loop("opacity", { from: 0.8, to: 0, period: FALL }));
    }
    return out;
  }
}

function bubble(text, bg, fg, top) {
  return div().absolute().left(16).top(top).h(20).px(6).rounded(3).bg(bg).border(1).border_color(P.leatherHi)
    .flex().items_center().font_family(TITRE).font_weight(700).text_size(12).text_color(fg).whitespace_nowrap().child(text);
}
