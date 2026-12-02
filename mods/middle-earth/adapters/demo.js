// The demo, a source of its own (core/ports.js): `"demo": true` in a block's props shows an invented
// Fellowship instead of the real agents, invented realms and quests, invented levels, and (role
// "terminal") an invented Claude Code session, so a screenshot shows every scene and none of anyone's
// work. It credits nothing, saves nothing and runs no command. Used for the preview and to check
// scenes. tools/Middle-earth-demo.json is the layout with every block in demo.

import { hash } from "../core/hash.js";
import { heroAt } from "../core/heros.js";
import { BRANCHES, CRAFT, STEP, niveau } from "../core/quete.js";
import { host } from "./herdr.js";

const lang = () => host.lang();

const PROG = { key: "claude", name: "Claude Code", icon: null, tint: false, tile: null, color: null, shell: false, agent: true };

// [roster index, status, activity, extras(t) → fields of the activity file]
/** @type {Array<[number, string, string?, ((t: number) => object)?]>} */
const CAST = [
  [0, "working", "web"],
  [1, "working", "commande"],
  [2, "working", "code", (t) => ({ subs: 2, agents: { a: t - 60_000, b: t - 30_000 } })],   // two companions help Legolas
  [3, "working", "commande", (t) => ({ commitT: t - (t % 25000) + 1000 })],
  [4, "working", "pense"],
  [5, "working", "pense", () => ({ tache: 2 })],          // Sam's second task in his fields: the harvest
  [6, "working", "code", (t) => ({ errTache: 3, err: 1, errT: t - (t % 12000) })],
  // a test run ends every 20 s, passing then failing: its verdict shows 5 s, then the hero strikes the dummy again
  [7, "working", "test", (t) => { const run = Math.floor((t - 15000) / 20000); return { essai: { ok: run % 2 === 0, t: run * 20000 + 15000 } }; }],
  [8, "idle"],
  [9, "working", "medite"],
  [10, "done"],
  [11, "blocked"],
  [12, "working", "eclaire"],
  [13, "working", "code", (t) => ({ pushT: t - (t % 30000) + 2000 })],
];
// what Legolas's companions do
const HELP = { a: "eclaire", b: "commande" };
// which realm and quest each one is on
const PLACE = [[1, 0], [0, 0], [1, 1], [2, 0], [0, 0], [0, 0], [2, 0], [0, 1], [0, 1], [1, 0], [1, 0], [1, 1], [2, 1], [2, 1]];

const REALMS = {
  fr: [["La Comté", ["Porter l'Anneau", "Fêter l'anniversaire"]], ["Fondcombe", ["Le Conseil d'Elrond", "Traverser la Moria"]], ["Gondor", ["Défendre Minas Tirith", "Chevaucher avec le Rohan"]]],
  en: [["The Shire", ["Bear the Ring", "The birthday party"]], ["Rivendell", ["The Council of Elrond", "Through Moria"]], ["Gondor", ["Defend Minas Tirith", "Ride with Rohan"]]],
};

function demoAgents() {
  const R = REALMS[lang()] ?? REALMS.fr;
  return CAST.map(([i, status], k) => {
    const [r, q] = PLACE[k];
    return {
      address: `demo-${i}`, pane: `demo-pane-${i}`, space: `demo-r${r}`, space_name: R[r][0], tab: `demo-r${r}-q${q}`, tab_index: q + 1,
      tab_name: R[r][1][q], status, app: "claude-code", program: PROG, title: R[r][1][q], pane_name: null, seq: k, pinned: false, focused: i === 0,
    };
  });
}

function demoSpaces() {
  const R = REALMS[lang()] ?? REALMS.fr;
  const list = demoAgents();
  const rank = { blocked: 4, done: 3, working: 2, idle: 1 };
  const worst = (xs) => xs.reduce((m, a) => (rank[a.status] > rank[m] ? a.status : m), "idle");
  return R.map(([name, quests], r) => ({
    id: `demo-r${r}`, index: r + 1, name, named: true, folder: "", machine: null, branch: null, active: r === 1,
    status: worst(list.filter((a) => a.space === `demo-r${r}`)),
    tabs: quests.map((qn, q) => ({
      id: `demo-r${r}-q${q}`, index: q + 1, name: qn, named: true, active: r === 1 && q === 0, panes: 1, zoomed: false,
      settled: false, settled_at: null, changed_at: null, working_since: null,
      status: worst(list.filter((a) => a.tab === `demo-r${r}-q${q}`)),
    })),
  }));
}

/** The invented activity file of a demo hero at time t. */
function demoActivity(addr, t) {
  const [, aide] = addr.split("~");
  if (aide) return { act: HELP[aide] ?? "pense", tache: 2, coups: Math.floor(t / 3100), err: 0, t };   // a companion (core/aides.js)
  const i = Number(addr.slice(5));
  const c = CAST.find((x) => x[0] === i);
  if (!c || c[1] !== "working") return null;
  const [, , act, extra] = c;
  return { act, tache: 1, coups: Math.floor((t + i * 700) / 2600), err: 0, errTache: 0, subs: 0, t, ...(extra ? extra(t) : {}) };
}

// the demo's Fellowship has been on the road for a while
const LEVEL = { gandalf: 21, aragorn: 14, legolas: 11, gimli: 10, frodon: 7, sam: 6, boromir: 8, merry: 3, pippin: 2, galadriel: 17, eowyn: 9 };

/** A character's invented sheet. @returns {import("../core/ports.js").Fiche} */
function sheet(id) {
  const n = LEVEL[id] ?? 1 + (hash(id) % 5), r = hash(`${id}:xp`) % 100;
  const xp = STEP * (n - 1) ** 2 + Math.round((STEP * (2 * n - 1) * r) / 100);
  const m = Object.fromEntries(BRANCHES.map((b) => [b, CRAFT * (Math.max(1, Math.round(n * (0.35 + (hash(`${id}:${b}`) % 50) / 100))) - 1) ** 2 + (hash(`${b}:${id}`) % 9)]));
  return { xp, coups: Math.round(xp * 0.55), essais: Math.round(xp / 70), commits: Math.round(xp / 90), pushs: Math.round(xp / 260), abattus: Math.round(xp / 45), taches: Math.round(xp / 60), m };
}

/** The invented Fellowship. @type {import("../core/ports.js").Source} */
export const demo = {
  demo: true,
  agents: () => /** @type {any} */ (demoAgents()),
  spaces: () => /** @type {any} */ (demoSpaces()),
  // demo addresses "demo-N" are roster entry N
  hero: (address, program = null, app = null) => heroAt(Number(String(address).slice(5)), { seed: hash(address), program, app, lang: lang() }),
  keep() {},
  choose() {},
  sheet,
  book: null,
  activity: async (address, now) => /** @type {any} */ (demoActivity(address, now)),
  ledger: async () => null,
  act: () => null,
  // Gimli rises in level now and then, to see its light
  showcase(address, t) {
    if (address !== "demo-3" || t % 25000 <= 1000 || t % 25000 >= 4200) return null;
    return { n: niveau(sheet(demo.hero(address).id).xp).n, at: t - (t % 25000) + 1000 };
  },
  blockedFor: 10 * 60_000,      // a hero blocked has been so long enough for a Black Rider
  journal: { load: () => [], save() {} },
};

/** The invented session shown in the demo's terminal. */
export const DEMO_SESSION = {
  fr: [
    ["user", "> Trouve un chemin sûr jusqu'à la Montagne du Destin, sans passer par le Gouffre de Helm."],
    ["dim", ""],
    ["text", "● Je lis d'abord les cartes de la Moria et les notes d'Elrond."],
    ["tool", "  Read(cartes/moria.md)  ·  Grep(\"porte de Durin\")"],
    ["dim", "  ⎿  3 passages trouvés, dont un fermé par une créature des profondeurs."],
    ["text", "● Le col de Caradhras est bloqué par la neige. Je propose la Moria, avec une escorte."],
    ["tool", "  Edit(itineraire.ts)  +42 −7"],
    ["ok", "  ⎿  Tests : 18 réussis"],
    ["text", "● Commit « chemin par la Moria, escorte de neuf » sur la branche quete/anneau."],
    ["dim", ""],
    ["warn", "  Attention : « Vous ne passerez pas ! » signalé au pont de Khazad-dûm."],
  ],
  en: [
    ["user", "> Find a safe road to Mount Doom, avoiding Helm's Deep."],
    ["dim", ""],
    ["text", "● Reading the maps of Moria and Elrond's notes first."],
    ["tool", "  Read(maps/moria.md)  ·  Grep(\"doors of Durin\")"],
    ["dim", "  ⎿  3 passages found, one held by a creature of the deep."],
    ["text", "● The pass of Caradhras is snowed in. I suggest Moria, with an escort."],
    ["tool", "  Edit(route.ts)  +42 −7"],
    ["ok", "  ⎿  Tests: 18 passed"],
    ["text", "● Committed “road through Moria, escort of nine” on quest/ring."],
    ["dim", ""],
    ["warn", "  Warning: “You shall not pass!” reported at the bridge of Khazad-dûm."],
  ],
};
