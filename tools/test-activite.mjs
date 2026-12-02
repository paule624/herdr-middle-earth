// Checks what the map plays of a terminal's activity (core/activite.js), with a source of its own
// (the hook's files in memory), its own clock and the gestures drawn stood in for: a foe felled while the hero is elsewhere falls once it is at its fight, and
// the fields' two gestures take turns.
// Run: node tools/test-activite.mjs
import { registerHooks } from "node:module";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const core = join(here, "..", "mods", "middle-earth", "core");
// the gestures drawn: Frodo has none, he keeps to his own trade; Sam has three trades, the fields with two gestures
const GESTES = { sam: { champ: { name: "beche" }, champ2: { name: "cueille" }, mine: { name: "mine" }, chasse: { name: "epee" }, foret: { name: "guet" }, foret2: { name: "bois" } } };
const data = `data:text/javascript,${encodeURIComponent(`export const GESTES = ${JSON.stringify(GESTES)};`)}`;
registerHooks({ resolve: (s, c, next) => (s.endsWith("/data/gestes-data.js") ? { url: data, shortCircuit: true } : next(s, c)) });
const { Activites, foe } = await import(pathToFileURL(join(core, "activite.js")).href);
const { gestureOf, tradeOf } = await import(pathToFileURL(join(core, "metiers.js")).href);
const { blank } = await import(pathToFileURL(join(core, "quete.js")).href);

let failed = 0;
const check = (what, got, want) => {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  failed += ok ? 0 : 1;
  console.log(`${ok ? "ok  " : "FAIL"} ${what}: ${JSON.stringify(got)}${ok ? "" : ` (expected ${JSON.stringify(want)})`}`);
};

let clock = 1_000_000;
const files = {};
const pins = {};
let saved = null;
/** The real terminals, as Herdr and the hook give them (adapters/herdr.js): files written by the hook, no ledger. */
const src = {
  demo: false, agents: () => [], spaces: () => [], hero: () => ({ id: "frodon" }), keep() {}, choose() {},
  sheet: (id) => ({ ...blank(), ...(saved?.heros?.[id] ?? {}) }),
  book: { load: () => saved, save: (v) => { saved = JSON.parse(JSON.stringify(v)); } },
  activity: async (addr) => JSON.parse(files[addr] ?? "null"), ledger: async () => null,
  act() {}, showcase: () => null, blockedFor: 0, journal: { load: () => [], save() {} },
};
const prefs = { preview: () => false, pinned: (id) => pins[id] ?? null };
const frodon = { id: "frodon", region: 1, trade: "mine", race: "hobbit" };

/** A terminal and its hero on a map of their own, with what the hook wrote read every second. */
function terminal(addr) {
  const act = new Activites(src, prefs, () => clock);
  act.watch([{ a: { address: addr, status: "working" }, h: frodon }], false);
  /** A second passes, the hook has written `s`, the map reads it. */
  const read = async (s) => {
    clock += 1000;
    files[addr] = JSON.stringify({ tache: 1, ...s, t: clock });
    await act.poll();
  };
  /** The same activity until the hero's scene is `scene` (it does not leave one at once). */
  const until = async (scene, s) => { for (let i = 0; i < 90 && act.scene(addr) !== scene; i++) await read(s); return act.scene(addr); };
  /** The foes the map shows falling beside the hero, once it is at its fight. */
  const falling = () => act.falls(addr, clock).map((f) => f.species);
  return { act, read, until, falling };
}
const nth = (addr, n) => foe(addr, 1, n, frodon.region);

// the decisive edit comes while the hero is still at its trade: the foe falls once it is at its fight
{
  const { act, read, until, falling } = terminal("tA");
  await read({ act: "commande", coups: 1, frappes: 0 });
  check("a hero at its commands plies its trade", act.scene("tA"), "mine");
  await read({ act: "code", coups: 5, frappes: 4 });
  check("its fourth edit finds it still at its trade", act.scene("tA"), "mine");
  check("then it goes to fight", await until("combat", { act: "code", coups: 5, frappes: 4 }), "combat");
  check("and the foe felled on the way falls before it", falling(), [nth("tA", 0)]);
  clock += 500;
  check("once: it is the same fall half a second later", falling(), [nth("tA", 0)]);
  await read({ act: "code", coups: 5, frappes: 4 });
  await read({ act: "code", coups: 5, frappes: 4 });
  check("and nothing falls after it", falling(), []);
}

// two foes felled on the way fall one after the other
{
  const { read, until, falling } = terminal("tB");
  await read({ act: "commande", coups: 1, frappes: 0 });
  await read({ act: "code", coups: 5, frappes: 4 });
  await read({ act: "code", coups: 9, frappes: 8 });
  await until("combat", { act: "code", coups: 9, frappes: 8 });
  check("the first of two foes felled on the way", falling(), [nth("tB", 0)]);
  await read({ act: "code", coups: 9, frappes: 8 });
  await read({ act: "code", coups: 9, frappes: 8 });
  check("then the second", falling(), [nth("tB", 1)]);
  await read({ act: "code", coups: 9, frappes: 8 });
  await read({ act: "code", coups: 9, frappes: 8 });
  check("then none", falling(), []);
}

// a hero already fighting sees its foe fall at once
{
  const { read, until, falling } = terminal("tC");
  await read({ act: "code", coups: 1, frappes: 1 });
  await until("combat", { act: "code", coups: 1, frappes: 1 });
  await read({ act: "code", coups: 4, frappes: 4 });
  check("a hero at its fight sees its foe fall at once", falling(), [nth("tC", 0)]);
}

// a fall owed for too long is forgotten: the hero went back to its trade and fights much later
{
  const { read, until, falling } = terminal("tD");
  await read({ act: "commande", coups: 1, frappes: 0 });
  await read({ act: "code", coups: 5, frappes: 4 });
  for (let i = 0; i < 130; i++) await read({ act: "commande", coups: 6, frappes: 4 });
  await until("combat", { act: "code", coups: 7, frappes: 5 });
  check("a fall owed for two minutes is forgotten", falling(), []);
}

// an older hook counts commands among its blows: those land on nothing away from the fight
{
  const { read, until, falling } = terminal("tE");
  await read({ act: "commande", coups: 1 });
  await read({ act: "commande", coups: 5 });
  await until("combat", { act: "code", coups: 5 });
  check("an older hook's blows at the trade fell nothing", falling(), []);
}

// the fields have two gestures, digging and the harvest: one each time the hero's work brings it back there
{
  const sam = { id: "sam", region: 1, trade: "champ", race: "hobbit" };
  const tasks = Array.from({ length: 12 }, (_, t) => t);
  const fields = tasks.filter((t) => tradeOf(sam, t, pins.sam) === "champ");
  check("Sam's trades take turns: the fields every third task", fields, [0, 3, 6, 9]);
  check("there he digs, then harvests, then digs", fields.map((t) => gestureOf(sam, "champ", t, pins.sam).name), ["beche", "cueille", "beche", "cueille"]);
  check("a trade with one gesture keeps it", [1, 4].map((t) => gestureOf(sam, "mine", t, pins.sam).name), ["mine", "mine"]);
  pins.sam = "champ";
  check("kept in the fields, he changes with every task", [0, 1, 2, 3].map((t) => gestureOf(sam, "champ", t, pins.sam).name), ["beche", "cueille", "beche", "cueille"]);
  delete pins.sam;
  check("at the forest's edge, which is no trade, he scouts one task and splits logs the next", [0, 1, 2, 3].map((t) => gestureOf(sam, "foret", t, pins.sam).name), ["guet", "bois", "guet", "bois"]);
  check("a hero with no gesture drawn has none", gestureOf(frodon, "champ", 1), null);
}

console.log(`\n${failed ? `${failed} failed` : "all good"}`);
process.exit(failed ? 1 : 0);
