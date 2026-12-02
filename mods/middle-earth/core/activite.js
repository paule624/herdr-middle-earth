// What each hero is doing while its agent works, from what the Claude Code hook writes for its
// terminal (integrations/claude-code/middle-earth-activity.py → ~/.local/state/middle-earth/<terminal>.json),
// and the scene it plays once it has walked to the right place in its region (drawn by ui/):
//   champ     thinking            tends the fields
//   foret     reading, searching  scouts a forest edge
//   palantir  web search          gazes into a seeing-stone
//   combat    editing code        fights an orc, a goblin, a warg or a spectre; every successful
//                                 edit is a blow, 4 blows fell it and the next one comes;
//                                 3 failed tools in a task bring a troll (8 blows); a failed tool =
//                                 the hero is hit
//   mine      shell commands      swings at the rock face
//   medite    compacting          sits cross-legged (on the spot)
//   test      running tests       strikes a training dummy (on the spot); passed = it falls
// Anti-zapping: a scene changes only once asked for a while and held long enough, longer when it
// means walking somewhere else.
// The agents and what they do come from a source (core/ports.js): Herdr's terminals or the demo.
// Adapted from World of Codecraft's activite.js (MIT, Kevin Pardo).

import { GESTES } from "../data/gestes-data.js";
import { hash } from "./hash.js";
import { Quete, SKILL_EVERY, hasSkill, knows, niveau } from "./quete.js";
import { aptitude, gestureOf, tradeOf } from "./metiers.js";

/** @typedef {import("./ports.js").Activite} Activite */
/** @typedef {"champ" | "foret" | "palantir" | "combat" | "mine" | "chasse" | "medite" | "test"} Scene */
/** A hero on the map, as the rules see it. @typedef {{ a: import("./ports.js").Agent, h: import("./heros.js").Hero }} Unite */

/** How often the activity files are read while some agent works (ms). */
export const POLL = 1000;
const STABLE = 6000, HOLD = 15000;             // a scene on the spot
const STABLE_GO = 12000, HOLD_GO = 35000;      // a scene that sends the hero walking
const FRESH = 15 * 60_000;
const BLOWS = 4, BOSS_BLOWS = 8, BOSS_AFTER = 3;
/** How long the verdict of a test run stands over the hero (ms). */
export const RESULT = 5000;
const SCENE_OF = { pense: "metier", commande: "metier", eclaire: "foret", web: "palantir", code: "combat", medite: "medite", test: "test" };
export const TRAVEL = new Set(["champ", "foret", "palantir", "combat", "mine", "chasse"]);
// each region's foes: the Shire and Bree (wargs, goblins), Rivendell and Isengard (orcs, goblins,
// a spectre near the Moria), Rohan and Gondor (orcs, Uruk-hai, wargs)
const FOES = { 1: ["loup", "gobelin", "loup"], 2: ["orque", "gobelin", "spectre", "orque"], 3: ["orque", "uruk", "loup", "uruk"] };
// a hero's master stroke (core/quete.js) is owed on every few blows of a task (SKILL_EVERY) and plays
// as soon as the hero is at its work with a gesture to play (it may be walking there, or reading); it
// starts a moment after it is decided, the time for its view to be made
const SKILL_LEAD = 250, SKILL_REST = 4000, SKILL_KEPT = 120000;
// a foe felled while the hero is elsewhere (still at its trade, or walking to its fight) falls once
// it is there, if that is not too late; a few wait at most, and they fall one after the other
/** How long a felled foe takes to fall (ms). */
export const FALL = 1300;
const FALL_KEPT = 120000, FALLS_KEPT = 3;

/** The gesture a hero plays now (its master stroke while one runs). */
export const gestOf = (u, sc) => u.pose?.stroke ?? GESTES[u.h.id]?.[sc];
/** When the hero's master stroke began, or null. */
export const beganAt = (u) => u.pose?.at ?? null;
/** A troll: three failed tools in the task. */
export const boss = (s) => (s?.errTache ?? 0) >= BOSS_AFTER;
/** The blows that land on the foe: the edits (core/quete.js counts its foes on the same number); every blow with an older hook. */
export const strikes = (s) => s.frappes ?? s.coups ?? 0;

/** The foe a hero meets: by its terminal, its task and how many it felled, among its region's. */
export function foe(addr, tache, n, region) {
  const pool = FOES[region] ?? FOES[1];
  return pool[hash(`${addr}:${tache}:${n}`) % pool.length];
}

export class Activites {
  /**
   * @param {import("./ports.js").Source} src
   * @param {import("./ports.js").Reglages} prefs
   * @param {() => number} [clock]
   */
  constructor(src, prefs, clock = () => Date.now()) {
    this.src = src;
    this.prefs = prefs;
    this.clock = clock;
    this.files = new Map();
    this.scenes = new Map();
    this.hits = new Map();
    this.busy = false;
    this.quete = new Quete(src.book, clock);   // experience and levels, credited as the files are read
    this.late = new Set();            // terminals that were working at the last reading
    this.caught = false;              // the ledger was read once since the map came up
    this.specials = new Map();        // terminal -> when its hero's master stroke began
    this.owed = new Map();            // terminal -> since when a master stroke is owed to its hero
    this.due = new Map();             // terminal -> the foes felled whose fall is still to be seen
  }

  scene(addr) { return this.off ? null : this.scenes.get(addr)?.scene ?? null; }
  /** The gesture of the hero `h` of the terminal at `addr` in a scene, for the task it is on. */
  gesture(addr, h, scene) { return gestureOf(h, scene, this.files.get(addr)?.tache ?? 0, this.prefs.pinned(h.id)); }
  file(addr) { return this.files.get(addr) ?? null; }
  /** True for a time `t` less than `ms` ago. */
  recent(t, ms) { return Boolean(t) && this.clock() - t < ms; }
  /** The blows that fell this hero's foe (a hero with the second talent of combat fells it in one blow less). */
  blowsFor(s, h) { return boss(s) ? BOSS_BLOWS : BLOWS - (h && knows(this.src.sheet(h.id), "combat", 1, this.prefs.preview()) ? 1 : 0); }

  /**
   * Says whether the activity files must be read now (every POLL ms, poll): while some agent works,
   * and once when the map comes up. `off`: the animations are off, only the quest is credited.
   * @param {Unite[]} list @param {boolean} off
   */
  watch(list, off) {
    this.list = list;
    this.off = off;
    // the quest's ledger is read even with the animations off, and once when the map comes up
    return !this.caught || list.some((u) => u.a.status === "working" || this.late.has(u.a.address))
      || (!off && list.some((u) => this.scenes.has(u.a.address) || this.quete.up(u.a.address)));
  }

  /** Reads what the agents do; true when something visible changed. */
  async poll() {
    if (this.busy) return false;
    this.busy = true;
    let changed = false;
    try {
      const now = this.clock();
      const src = this.src;
      this.quete.begin();
      const book = await src.ledger();
      if (book && typeof book === "object") {
        const ids = new Map((this.list ?? []).map((u) => [u.a.address, u.h.id]));
        const us = new Map((this.list ?? []).map((u) => [u.a.address, u]));
        this.quete.ledger(book, (addr) => ids.get(addr) ?? null, (addr) => src.hero(addr).id, (addr) => {
          const u = us.get(addr);
          return u ? { trade: tradeOf(u.h, this.files.get(addr)?.tache ?? 0, this.prefs.pinned(u.h.id)), apt: (b) => aptitude(u.h, b) } : null;
        });
      }
      const booked = this.quete.booked;
      this.caught = true;
      for (const u of this.list ?? []) {
        const a = u.a;
        if (a.status !== "working") {
          // one last reading once the work stops: its final blows, its commit, its push
          if (this.late.delete(a.address) && !booked) this.quete.read(a.address, u.h.id, await src.activity(a.address, now));
          if (!this.off) changed = this.apply(u, null, now) || changed;
          continue;
        }
        if (src.book) this.late.add(a.address);
        if (this.off && booked) continue;                        // animations off: the ledger alone
        const s = await src.activity(a.address, now);
        if (!booked) this.quete.read(a.address, u.h.id, s);
        if (this.off) continue;
        if (JSON.stringify(this.files.get(a.address)) !== JSON.stringify(s)) { this.files.set(a.address, s); changed = true; }
        changed = this.apply(u, s, now) || changed;
      }
      for (const u of this.list ?? []) {
        const h = this.hits.get(u.a.address), s = this.files.get(u.a.address);
        const flash = `${h && now - h.at < 900}:${Boolean(s?.errT && s.err > 0 && now - s.errT < 1500)}:${this.recent(s?.essai?.t, RESULT)}:${this.recent(s?.commitT, 4000)}:${this.recent(s?.pushT, 7000)}`;
        if (h && h.flash !== flash) { h.flash = flash; changed = true; }
      }
      const alive = new Set((this.list ?? []).map((u) => u.a.address));
      for (const u of this.list ?? []) {                         // the foes that just fell
        const h = this.hits.get(u.a.address);
        for (const f of [...(this.due.get(u.a.address) ?? []), ...(h?.felled ?? [])]) if (!f.paid) { f.paid = true; if (!this.quete.booked) this.quete.gain(u.a.address, u.h.id, "abattu"); }   // (with a ledger, core/quete.js counts them)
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
    return changed;
  }

  /** The scene a hero is asked for now, or null. */
  wanted(u, s, now) {
    if (u.a.status !== "working" || !s || now - (s.t ?? 0) > FRESH) return null;
    const sc = SCENE_OF[s.act] ?? null;
    return sc === "metier" ? tradeOf(u.h, s.tache ?? 0, this.prefs.pinned(u.h.id)) : sc;
  }

  /** Anti-zapping decision for one hero; true when its scene changed. */
  apply(u, s, now) {
    const a = u.a;
    const want = this.wanted(u, s, now);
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
      const B = this.blowsFor(s, hero);
      const before = Math.floor(h.frappes / B), after = Math.floor(hits / B);
      // edits fell their foes wherever the hero is (core/quete.js counts them so): the fall waits for
      // it at its fight. An older hook counts every blow: away from the fight, those land on nothing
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
      const sheet = this.src.sheet(hero.id), every = SKILL_EVERY[niveau(sheet.xp).rang];
      if (Math.floor(coups / every) > Math.floor(h.coups / every) && now - (this.specials.get(addr) ?? 0) > SKILL_REST
        && hasSkill(sheet)) this.owed.set(addr, now);
      h.coups = coups;
      h.at = now;
    }
  }

  /** True while the verdict of a test run stands over the hero: the dummy is down, or stood firm, and it strikes no more. */
  verdict(addr) { return this.recent(this.file(addr)?.essai?.t, RESULT); }
}
