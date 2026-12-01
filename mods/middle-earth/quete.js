// The quest: each member of the Fellowship gains experience from the real work of the agent that
// plays it, and rises in level. Nothing is clicked and nothing is ever lost: the map reads the
// activity files the Claude Code hook writes (activite.js) and credits what is new in them.
//
//   a successful edit or command   1      a task taken up        5
//   a test run that passes         8      one that fails         2
//   a commit                      15      a push                25
//   a foe felled                   5      a cave troll          20
//
// Level n starts at 30 (n - 1)² experience. The rank rises at levels 5, 10 and 20.
// At level 3 a hero learns its master stroke, one per kind of gear (tools/gestes.py): it then plays
// by itself now and then in place of the hero's gesture (activite.js). A rank shows on the hero's
// gear, which takes a light that rides its point through every gesture (carte.js, geste.js), and
// brings the master stroke round more often.
//
// The Claude Code hook counts the deeds of every terminal in a ledger, whatever layout Herdr shows
// (integrations/claude-code/middle-earth-activity.py: counts that only grow); the map credits what
// is new in it whenever it is on screen, so nothing done elsewhere is lost. A foe is felled every
// four edits, counted from the ledger too; the map draws the fight on the same count of edits, so
// its foe falls when the number on the card rises.
// With a hook from before the ledger, the map counts from the activity files instead, foes
// included, and only what happens while it is shown.
//
// Saved in the shared value "tdm.quete" (Herdr persists it and every block of the layout reads it):
//   heros  character id -> { xp, coups, essais, commits, pushs, abattus, taches, m: branch -> mastery }
//   lu     terminal -> the ledger's counts already credited, and the character they went to
//   vu     terminal -> what was last credited from its activity file (hook without a ledger)
//   livre  true once a ledger was read: the activity files are never counted from again
// so that restarting Herdr, or a second map, never credits the same work twice.
// The demo credits nothing and shows invented levels.
//
// Beside its level a hero has a mastery in each branch of its work: combat (fed by its edits) and
// its trades, the hunt, the mine, the fields, the palantír (fed by its commands, to the trade it
// plies at the time, activite.js). What its people are made for rises faster. Mastery n starts at
// 10 (n - 1)²; at 3, 6 and 10 a branch gives a talent: a quicker gesture, something that shows
// (foes felled in three blows, gold in the rock, flowers, a bull's-eye, a second halo), then a
// quicker gesture still.

import { shared, setShared } from "herdr";
import { hash } from "./kit.js";

const KEY = "tdm.quete";
export const GAIN = { coup: 1, tache: 5, essai: 8, echec: 2, commit: 15, push: 25, abattu: 5 };
const RANKS = [1, 5, 10, 20];
const STEP = 30;
export const SKILL_LEVEL = 3;
const UP_SHOWN = 3200;       // ms a rise in level stays on the map: its light lasts 3 s (tools/gestes.py)
// the ledger's counts and what each one earns
const COUNTS = /** @type {const} */ ([["coups", "coup"], ["taches", "tache"], ["essais", "essai"], ["echecs", "echec"], ["commits", "commit"], ["pushs", "push"]]);

/** @typedef {{ xp: number, coups: number, essais: number, commits: number, pushs: number, abattus: number, taches: number, m: Record<string, number> }} Fiche */

/** @returns {Fiche} */
const blank = () => ({ xp: 0, coups: 0, essais: 0, commits: 0, pushs: 0, abattus: 0, taches: 0, m: {} });

export const BRANCHES = ["combat", "chasse", "mine", "champ", "palantir"];
/** The edits that fell a foe (one less with the second talent of combat). */
export const FOE_BLOWS = 4;
/** The masteries that give a branch's three talents. */
export const NODES = [3, 6, 10];
const CRAFT = 10;
// `herdr-app do middle-earth.talents` shows every talent, on the map and in the hero's card, to see
// them (a shared value: the map and the card are two blocks)
const PREVIEW = "tdm.apercu";
export const previewing = () => Boolean(/** @type {any} */ (shared(PREVIEW))?.on);
export const setPreview = (on) => { if (previewing() !== on) setShared(PREVIEW, { on, at: Date.now() }); };
/** Turns the preview on or off, once: every map that is alive hears the same command. */
export function togglePreview() {
  const at = /** @type {any} */ (shared(PREVIEW))?.at ?? 0;
  if (Date.now() - at > 1000) setPreview(!previewing());
}

/** The mastery an amount of practice makes: n, how far into it, how much it takes, the talents it gave (0 to 3). */
export function maitrise(xp) {
  const n = Math.floor(Math.sqrt(Math.max(0, xp) / CRAFT)) + 1;
  const from = CRAFT * (n - 1) ** 2;
  return { n, into: Math.floor(xp - from), need: CRAFT * n ** 2 - from, noeuds: NODES.filter((l) => n >= l).length };
}

/** The level an amount of experience makes: n, how far into it, how much it takes, the rank (0 to 3). */
export function niveau(xp) {
  const n = Math.floor(Math.sqrt(Math.max(0, xp) / STEP)) + 1;
  const from = STEP * (n - 1) ** 2;
  return { n, into: xp - from, need: STEP * n ** 2 - from, rang: RANKS.filter((l) => n >= l).length - 1 };
}

// the demo's Fellowship has been on the road for a while
const DEMO_LEVEL = { gandalf: 21, aragorn: 14, legolas: 11, gimli: 10, frodon: 7, sam: 6, boromir: 8, merry: 3, pippin: 2, galadriel: 17, eowyn: 9 };

/** A character's sheet. @param {string} id @param {boolean} demo @returns {Fiche} */
export function fiche(id, demo = false) {
  if (demo) {
    const n = DEMO_LEVEL[id] ?? 1 + (hash(id) % 5), r = hash(`${id}:xp`) % 100;
    const xp = STEP * (n - 1) ** 2 + Math.round((STEP * (2 * n - 1) * r) / 100);
    const m = Object.fromEntries(BRANCHES.map((b) => [b, CRAFT * (Math.max(1, Math.round(n * (0.35 + (hash(`${id}:${b}`) % 50) / 100))) - 1) ** 2 + (hash(`${b}:${id}`) % 9)]));
    return { xp, coups: Math.round(xp * 0.55), essais: Math.round(xp / 70), commits: Math.round(xp / 90), pushs: Math.round(xp / 260), abattus: Math.round(xp / 45), taches: Math.round(xp / 60), m };
  }
  const s = /** @type {{ heros?: Record<string, Fiche> } | null} */ (shared(KEY));
  return { ...blank(), ...(s?.heros?.[id] ?? {}) };
}

/** A character's mastery of a branch. */
export const talent = (id, branch, demo = false) => maitrise(fiche(id, demo).m?.[branch] ?? 0);
/** Whether it has the branch's talent number `node` (0 to 2). */
export const knows = (id, branch, node, demo = false) => previewing() || talent(id, branch, demo).noeuds > node;

/** Whether a character has the level for its master stroke. */
export const hasSkill = (id, demo = false) => niveau(fiche(id, demo).xp).n >= SKILL_LEVEL;
/** Every how many blows of a task the master stroke plays, by rank. */
export const SKILL_EVERY = [6, 5, 4, 3];
/** The light on a ranked hero's gear: how many fading copies trail behind it, by rank. */
export const GEAR_TRAIL = [0, 0, 2, 4];

/** Credits the heroes during one reading of the activity files, then saves once. */
export class Quete {
  constructor() {
    this.ups = new Map();        // terminal -> { n, rang, at }: the level its hero just reached
    this.news = [];              // the talents just gained ({ addr, id, branch, node }), for the chronicle
    this.draft = null;
  }

  begin() {
    const s = /** @type {any} */ (shared(KEY)) ?? {};
    this.draft = JSON.parse(JSON.stringify({ heros: s.heros ?? {}, vu: s.vu ?? {}, lu: s.lu ?? {}, livre: Boolean(s.livre) }));
    this.dirty = false;
  }

  /** True once the hook's ledger was read: the activity files are not counted from. */
  get booked() { return Boolean(this.draft?.livre); }

  /**
   * Credits what is new in the hook's ledger (terminal -> counts).
   * @param {Record<string, Record<string, number>>} book
   * @param {(addr: string) => string | null} living  the character in a terminal that is open
   * @param {(addr: string) => string} guess          the one a closed terminal would have had
   * @param {(addr: string) => { trade: string, apt: (branch: string) => number } | null} [work]
   *   the trade the hero of an open terminal plies now, and what its people are made for
   */
  ledger(book, living, guess, work) {
    const d = this.draft;
    if (!d) return;
    if (!d.livre) { d.livre = true; d.vu = {}; this.dirty = true; }
    for (const [addr, now] of Object.entries(book)) {
      const seen = d.lu[addr];
      const id = living(addr) ?? seen?.id ?? guess(addr);
      const next = { id };
      for (const [k, what] of COUNTS) {
        const n = now[k] ?? 0, was = seen?.[k] ?? 0;
        this.gain(addr, id, what, n >= was ? n - was : n);       // a count that fell is a new terminal under an old name
        next[k] = n;
      }
      // every few edits fell a foe, counted on the edits since the terminal first worked: the map,
      // which is given the same number (activity file, `frappes`), fells its foe on the same edit
      {
        const n = now.edits ?? 0, was = seen?.edits ?? 0, per = FOE_BLOWS - (talent(id, "combat").noeuds > 1 ? 1 : 0);
        this.gain(addr, id, "abattu", Math.floor(n / per) - (n >= was ? Math.floor(was / per) : 0));
      }
      // its blows by kind feed its masteries: the edits its combat, the commands its trade of the moment
      const w = work?.(addr) ?? null;
      for (const k of ["edits", "cmds"]) {
        const n = now[k] ?? 0, was = seen?.[k] ?? 0, branch = k === "edits" ? "combat" : w?.trade;
        if (w && branch) this.craft(addr, id, branch, (n >= was ? n - was : n) * w.apt(branch));
        next[k] = n;                                             // (a closed terminal's are dropped: nobody plies a trade there)
      }
      if (JSON.stringify(seen) !== JSON.stringify(next)) { d.lu[addr] = next; this.dirty = true; }
    }
    for (const addr of Object.keys(d.lu)) if (!book[addr]) { delete d.lu[addr]; this.dirty = true; }
  }

  /** Adds experience and deeds to the hero living at `addr`. */
  gain(addr, id, what, n = 1) {
    if (!this.draft || n <= 0 || addr.startsWith("demo-")) return;
    const f = this.draft.heros[id] = { ...blank(), ...(this.draft.heros[id] ?? {}) };
    const before = niveau(f.xp);
    f.xp += GAIN[what] * n;
    const deed = { coup: "coups", tache: "taches", essai: "essais", echec: "essais", commit: "commits", push: "pushs", abattu: "abattus" }[what];
    f[deed] += n;
    const after = niveau(f.xp);
    if (after.n > before.n) this.ups.set(addr, { n: after.n, rang: after.rang, rose: after.rang > before.rang, learned: before.n < SKILL_LEVEL && after.n >= SKILL_LEVEL, at: Date.now(), told: false, preview: false });
    this.dirty = true;
  }

  /** Adds practice to a branch of the hero's work. */
  craft(addr, id, branch, n) {
    if (!this.draft || !(n > 0) || addr.startsWith("demo-")) return;
    const f = this.draft.heros[id] = { ...blank(), ...(this.draft.heros[id] ?? {}) };
    f.m = { ...(f.m ?? {}) };
    const before = maitrise(f.m[branch] ?? 0);
    f.m[branch] = Math.round(((f.m[branch] ?? 0) + n) * 10) / 10;
    const after = maitrise(f.m[branch]);
    for (let k = before.noeuds; k < after.noeuds; k++) this.news.push({ addr, id, branch, node: k });
    this.dirty = true;
  }

  /** Credits what the activity file `s` of `addr` shows since it was last read. */
  read(addr, id, s) {
    if (!this.draft || !s || addr.startsWith("demo-")) return;
    const now = { tache: s.tache ?? 0, coups: s.coups ?? 0, essaiT: s.essai?.t ?? 0, commitT: s.commitT ?? 0, pushT: s.pushT ?? 0 };
    const seen = this.draft.vu[addr];
    if (seen) {
      // a new task starts its count of blows again
      if (now.tache !== seen.tache) { this.gain(addr, id, "tache"); this.gain(addr, id, "coup", now.coups); }
      else this.gain(addr, id, "coup", now.coups - seen.coups);
      if (now.essaiT > seen.essaiT) this.gain(addr, id, s.essai.ok ? "essai" : "echec");
      if (now.commitT > seen.commitT) this.gain(addr, id, "commit");
      if (now.pushT > seen.pushT) this.gain(addr, id, "push");
    }
    if (!seen || JSON.stringify(seen) !== JSON.stringify(now)) { this.draft.vu[addr] = now; this.dirty = true; }
  }

  /** Saves what changed; forgets the terminals that are gone. Returns true when a level shown on the map changed. */
  end(alive) {
    const d = this.draft;
    this.draft = null;
    if (!d) return false;
    for (const addr of Object.keys(d.vu)) if (!alive.has(addr)) { delete d.vu[addr]; this.dirty = true; }
    if (this.dirty) setShared(KEY, d);
    let changed = false;
    for (const [addr, up] of this.ups) {
      if (!up.told) { up.told = true; changed = true; }
      if (Date.now() - up.at > UP_SHOWN || !alive.has(addr)) { this.ups.delete(addr); changed = true; }
    }
    return changed;
  }

  /** The rise in level to show over the hero at `addr`, if one just happened. */
  up(addr) { return this.ups.get(addr) ?? null; }
}
