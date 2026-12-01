// Checks that nobody walks through a house or a lake (monde.js): no place where a hero works or
// rests stands in one, and no walk between two places of a region cuts through one.
// Run: node tools/test-monde.mjs
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const { Mobilite, OBSTACLES, REGIONS, BUILDINGS } = await import(pathToFileURL(join(here, "..", "mods", "middle-earth", "monde.js")).href);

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

const stood = [], walked = new Set();
let walks = 0;
for (const [r, R] of Object.entries(REGIONS)) {
  // every list of points of a region is a list of places (its `route` is a span of the road)
  const places = Object.entries(R).filter(([, v]) => Array.isArray(v[0])).flatMap(([k, v]) => v.map((p, i) => ({ n: `${r}:${k}${i}`, p })));
  for (const { n, p } of places) for (const o of OBSTACLES) if (inside(p, o, KEPT)) stood.push(`${n} in ${name(o)}`);
  for (const a of places) for (const b of places) {
    if (a === b) continue;
    const mob = new Mobilite();
    mob.go("x", a.p, "g", 40, 0, true, a.p);
    const legs = mob.go("x", b.p, "g", 40, 0, true, a.p).legs;
    walks++;
    for (const o of OBSTACLES) if (legs.some((l) => cuts(l.a, l.b, o))) walked.add(`${a.n} -> ${b.n} through ${name(o)}`);
  }
}
check("walks tried, every place of a region to every other", walks > 2000, true);
check("places standing in a house or a lake", stood, []);
check("walks cutting through one", [...walked].slice(0, 5), []);

console.log(`\n${failed ? `${failed} failed` : "all good"}`);
process.exit(failed ? 1 : 0);
