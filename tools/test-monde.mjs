// Checks that nobody walks through a house or a lake (monde.js): no place where a hero works or
// rests stands in one, no walk between two places of a region cuts through one, and no hero is
// drawn over the wall or the door it passes (a hero is some 70 px wide and tall around its feet).
// Run: node tools/test-monde.mjs
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const { Mobilite, OBSTACLES, REGIONS, BUILDINGS } = await import(pathToFileURL(join(here, "..", "mods", "middle-earth", "core", "monde.js")).href);

let failed = 0;
const check = (what, got, want) => {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  failed += ok ? 0 : 1;
  console.log(`${ok ? "ok  " : "FAIL"} ${what}: ${JSON.stringify(got)}${ok ? "" : ` (expected ${JSON.stringify(want)})`}`);
};

const KEPT = 12;      // what a walker keeps clear of an obstacle (PAD in monde.js): a place closer than that is not gone around
const DEEP = 10;      // the road ends 8 px into the foot of the last hall: a walk may graze a box, not go this deep into it
const names = BUILDINGS.filter((b) => b.k !== "panneau").map((b) => b.k);
const name = (o) => names[OBSTACLES.indexOf(o)] ?? "lake";
const inside = (p, o, grow) => p[0] > o[0] - grow && p[0] < o[2] + grow && p[1] > o[1] - grow && p[1] < o[3] + grow;
const cuts = (a, b, o) => Array.from({ length: 61 }, (_, k) => [a[0] + ((b[0] - a[0]) * k) / 60, a[1] + ((b[1] - a[1]) * k) / 60]).some((p) => inside(p, o, -DEEP));

// a hero's body by a house: its feet no closer than this to the side walls, nor to the foot of the front wall
const BODY = 30, STEP = 18;
const houses = OBSTACLES.slice(0, names.length);
const body = (p) => houses.find((o) => p[0] > o[0] - BODY && p[0] < o[2] + BODY && p[1] > o[1] - 8 && p[1] < o[3] + STEP);
const along = (l) => Array.from({ length: 41 }, (_, k) => [l.a[0] + ((l.b[0] - l.a[0]) * k) / 40, l.a[1] + ((l.b[1] - l.a[1]) * k) / 40]);

const stood = [], walked = new Set(), leaned = [], brushed = new Set();
let walks = 0;
for (const [r, R] of Object.entries(REGIONS)) {
  // every list of points of a region is a list of places (its `route` is a span of the road)
  const places = Object.entries(R).filter(([, v]) => Array.isArray(v[0])).flatMap(([k, v]) => v.map((p, i) => ({ n: `${r}:${k}${i}`, p })));
  for (const { n, p } of places) for (const o of OBSTACLES) if (inside(p, o, KEPT)) stood.push(`${n} in ${name(o)}`);
  for (const { n, p } of places) if (body(p)) leaned.push(`${n} against ${name(body(p))}`);
  for (const a of places) for (const b of places) {
    if (a === b) continue;
    const mob = new Mobilite();
    mob.go("x", a.p, "g", 40, 0, true, a.p);
    const legs = mob.go("x", b.p, "g", 40, 0, true, a.p).legs;
    walks++;
    for (const o of OBSTACLES) if (legs.some((l) => cuts(l.a, l.b, o))) walked.add(`${a.n} -> ${b.n} through ${name(o)}`);
    const hit = legs.flatMap(along).map(body).find(Boolean);
    if (hit) brushed.add(`${a.n} -> ${b.n} against ${name(hit)}`);
  }
}
check("walks tried, every place of a region to every other", walks > 2000, true);
check("places standing in a house or a lake", stood, []);
check("walks cutting through one", [...walked].slice(0, 5), []);
check("places where a hero stands against a wall", leaned, []);
check("walks that brush a wall or a door", [[...brushed].length, ...[...brushed].slice(0, 6)], [0]);

// a hero sent elsewhere while it walks leaves from where it is: on the road by the inn, or anywhere
{
  const R = REGIONS[1], cut = new Set();
  for (const from of [...R.foret, ...R.combat, ...R.champ]) for (const mid of [0.3, 0.5, 0.7, 0.9]) for (const to of [...R.mine, ...R.chasse, ...R.salle, ...R.palantir]) {
    const mob = new Mobilite();
    mob.go("x", from, "g", 40, 0, true, from);
    const first = mob.go("x", R.mine[0], "g", 40, 0, true).legs;
    const end = first[first.length - 1]?.t1 ?? 0;
    const legs = mob.go("x", to, "g", 40, end * mid, true).legs;
    for (const o of OBSTACLES) if (legs.some((l) => cuts(l.a, l.b, o))) cut.add(`${JSON.stringify(from)} -> mine, turned at ${mid} to ${JSON.stringify(to)}: through ${name(o)}`);
  }
  check("walks turned midway that cut through a house", [...cut].slice(0, 4), []);
}

console.log(`\n${failed ? `${failed} failed` : "all good"}`);
process.exit(failed ? 1 : 0);
