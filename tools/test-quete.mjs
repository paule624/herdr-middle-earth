// Checks that the quest credits every deed of the hook's ledger to the hero's sheet (quete.js), with
// Herdr's shared values stubbed. Run: node tools/test-quete.mjs
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const dir = mkdtempSync(join(tmpdir(), "middle-earth-quete-"));
writeFileSync(join(dir, "herdr.mjs"), "const v = {}; export const shared = (k) => v[k] ?? null; export const setShared = (k, x) => { v[k] = JSON.parse(JSON.stringify(x)); };\n");
writeFileSync(join(dir, "kit.mjs"), "export const hash = (s) => [...String(s)].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);\n");
writeFileSync(join(dir, "quete.mjs"), readFileSync(join(here, "..", "mods", "middle-earth", "quete.js"), "utf8")
  .replace('from "herdr"', 'from "./herdr.mjs"').replace('from "./kit.js"', 'from "./kit.mjs"'));
const { Quete, fiche, niveau, talent, hasSkill, GAIN, FOE_BLOWS } = await import(pathToFileURL(join(dir, "quete.mjs")).href);

let failed = 0;
const check = (what, got, want) => {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  failed += ok ? 0 : 1;
  console.log(`${ok ? "ok  " : "FAIL"} ${what}: ${JSON.stringify(got)}${ok ? "" : ` (expected ${JSON.stringify(want)})`}`);
};

const q = new Quete();
const hero = { tA: "frodon", tB: "aragorn" };
const work = (addr) => (hero[addr] ? { trade: "mine", apt: (b) => (b === "mine" ? 0.8 : 1) } : null);
/** One reading of the ledger, as the map does it every second. */
const read = (book, alive = Object.keys(hero)) => {
  q.begin();
  q.ledger(book, (a) => (alive.includes(a) ? hero[a] : null), () => "sam", work);
  return q.end(new Set(alive));
};
const sheet = (id) => { const { xp, coups, taches, essais, commits, pushs, abattus } = fiche(id); return { xp, coups, taches, essais, commits, pushs, abattus }; };

read({ tA: { coups: 3, edits: 2, cmds: 1, taches: 1, essais: 1, echecs: 1, commits: 1, pushs: 1, t: 1 } });
check("every deed of the ledger on the sheet", sheet("frodon"),
  { xp: 3 * GAIN.coup + GAIN.tache + GAIN.essai + GAIN.echec + GAIN.commit + GAIN.push, coups: 3, taches: 1, essais: 2, commits: 1, pushs: 1, abattus: 0 });
check("its edits feed its combat", fiche("frodon").m.combat, 2);
check("its commands feed its trade, at its people's pace", fiche("frodon").m.mine, 0.8);

read({ tA: { coups: 3, edits: 2, cmds: 1, taches: 1, essais: 1, echecs: 1, commits: 1, pushs: 1, t: 1 } });
check("the same ledger read again credits nothing", sheet("frodon").xp, 58);

read({ tA: { coups: 4, edits: 2, cmds: 2, taches: 1, essais: 1, echecs: 1, commits: 1, pushs: 2, t: 2 } });
check("a push more", sheet("frodon").pushs, 2);
check("and its experience", sheet("frodon").xp, 58 + GAIN.coup + GAIN.push);
check("two edits fell no foe yet", sheet("frodon").abattus, 0);
check("a level reached is shown", q.up("tA")?.n, niveau(sheet("frodon").xp).n);

read({ tA: { coups: 4, edits: 2, cmds: 2, taches: 1, essais: 1, echecs: 1, commits: 1, pushs: 2, t: 2 }, tB: { coups: 2, edits: 2, commits: 3, t: 3 } });
check("another terminal's deeds go to its own hero", sheet("aragorn"), { xp: 2 + 3 * GAIN.commit, coups: 2, taches: 0, essais: 0, commits: 3, pushs: 0, abattus: 0 });
check("and not to the first", sheet("frodon").commits, 1);

// a terminal that closed keeps crediting the character it had
read({ tA: { coups: 4, edits: 2, cmds: 2, taches: 1, essais: 1, echecs: 1, commits: 1, pushs: 3, t: 4 }, tB: { coups: 2, edits: 2, commits: 3, t: 3 } }, ["tB"]);
check("a closed terminal's push goes to the hero it had", sheet("frodon").pushs, 3);

// a count that fell: a new terminal under an old name starts from nothing
read({ tA: { coups: 1, edits: 1, taches: 1, t: 5 }, tB: { coups: 2, edits: 2, commits: 3, t: 3 } });
check("a count that fell is counted from nothing", sheet("frodon").coups, 5);

// a foe falls every four edits, whatever the reading they come in
check("the new terminal's first edit fells nothing", sheet("frodon").abattus, 0);
read({ tA: { coups: 3, edits: 3, taches: 1, t: 6 }, tB: { coups: 2, edits: 2, commits: 3, t: 3 } });
check("nor its third", sheet("frodon").abattus, 0);
read({ tA: { coups: 4, edits: 4, taches: 1, t: 6 }, tB: { coups: 2, edits: 2, commits: 3, t: 3 } });
check("its fourth edit fells a foe", sheet("frodon").abattus, 1);
read({ tA: { coups: 11, edits: 11, taches: 1, t: 7 }, tB: { coups: 2, edits: 2, commits: 3, t: 3 } });
check("at eleven edits: two foes, on the eighth", sheet("frodon").abattus, 2);
read({ tA: { coups: 14, edits: 12, cmds: 2, taches: 1, t: 8 }, tB: { coups: 2, edits: 2, commits: 3, t: 3 } });
check("the twelfth edit a third, and commands fell nothing", sheet("frodon").abattus, 3);
check("FOE_BLOWS", FOE_BLOWS, 4);

// levels, the master stroke, the talents
const xp0 = sheet("aragorn").xp;
q.begin(); q.gain("tB", "aragorn", "push", 4); q.end(new Set(["tA", "tB"]));
check("level 3 reached", niveau(xp0 + 100).n >= 3, true);
check("the master stroke is learnt at level 3", hasSkill("aragorn"), true);
check("and is told once", q.up("tB")?.learned, true);
q.begin(); q.craft("tB", "aragorn", "combat", 45); q.end(new Set(["tA", "tB"]));
check("a talent gained at mastery 3", talent("aragorn", "combat").noeuds, 1);
check("and told to the chronicle", q.news.map((n) => `${n.id}:${n.branch}:${n.node}`), ["aragorn:combat:0"]);

console.log(`\n${failed ? `${failed} failed` : "all good"}`);
process.exit(failed ? 1 : 0);
