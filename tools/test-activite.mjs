// Checks that every foe an edit fells is seen to fall (activite.js), with Herdr, the clock and the
// hook's files stubbed: a fall decided while the hero is elsewhere plays once it is at its fight.
// Run: node tools/test-activite.mjs
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const mod = join(here, "..", "mods", "middle-earth");
const dir = mkdtempSync(join(tmpdir(), "middle-earth-activite-"));
const stub = (name, src) => writeFileSync(join(dir, name), `${src}\n`);
stub("herdr.mjs", `const v = {}; export const files = {};
export const shared = (k) => v[k] ?? null; export const setShared = (k, x) => { v[k] = JSON.parse(JSON.stringify(x)); };
export const home = () => "/home"; export const readTextFile = async (p) => files[p] ?? null;`);
stub("gpui-kit.mjs", "export const div = () => ({}); export const image = () => ({});");
stub("kit.js", `export const P = {}, TITRE = "", ART = "";
export const hash = (s) => [...String(s)].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);
export const heroOf = () => ({ id: "sam" });`);
stub("bestiaire-data.js", "export const CREATURES = {};");
stub("gestes-data.js", "export const GESTES = {};");
stub("i18n.js", "export const t = (k) => k;");
stub("demo.js", "export const demoActivity = () => null;");
const bare = (src) => src.replace('from "herdr"', 'from "./herdr.mjs"').replace('from "gpui-kit"', 'from "./gpui-kit.mjs"');
for (const f of ["quete.js", "activite.js"]) writeFileSync(join(dir, f), bare(readFileSync(join(mod, f), "utf8")));
const { files } = await import(pathToFileURL(join(dir, "herdr.mjs")).href);
const { Activites, foe } = await import(pathToFileURL(join(dir, "activite.js")).href);

let failed = 0;
const check = (what, got, want) => {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  failed += ok ? 0 : 1;
  console.log(`${ok ? "ok  " : "FAIL"} ${what}: ${JSON.stringify(got)}${ok ? "" : ` (expected ${JSON.stringify(want)})`}`);
};

let clock = 1_000_000;
Date.now = () => clock;
const cx = { notify() {} };
const frodon = { id: "frodon", region: 1, trade: "mine", race: "hobbit" };

/** A terminal and its hero on a map of their own, with what the hook wrote read every second. */
function terminal(addr) {
  const act = new Activites();
  act.list = [{ a: { address: addr, status: "working" }, h: frodon }];
  /** A second passes, the hook has written `s`, the map reads it. */
  const read = async (s) => {
    clock += 1000;
    files[`/home/.local/state/middle-earth/${addr}.json`] = JSON.stringify({ tache: 1, ...s, t: clock });
    await act.poll(cx);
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

console.log(`\n${failed ? `${failed} failed` : "all good"}`);
process.exit(failed ? 1 : 0);
