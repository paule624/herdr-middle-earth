// Checks the mod's layers (mods/middle-earth), what each may import, and that no file of code is
// over 400 lines (the mod's JavaScript and the tools' Python and JavaScript):
//   core/      the rules: only core/ and data/ (no Herdr, no GPUI: Node runs them as they are)
//   data/      what the tools generate: nothing
//   adapters/  where the agents come from: core/, data/, the other adapter; "herdr" only in adapters/herdr.js
//   ui/        the views: anything but "herdr" (they reach Herdr through adapters/herdr.js)
//   main.js    picks a block's source and role
// Run: node tools/frontieres.mjs   (tools/check.sh runs it too)
import { readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const repo = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const mod = join(repo, "mods", "middle-earth");
const MAX = 400;
const ALLOWED = {
  core: ["core", "data"],
  data: [],
  adapters: ["core", "data", "adapters", "herdr"],
  ui: ["core", "data", "adapters", "ui", "gpui-kit", "gpui-base"],
  ".": ["core", "data", "adapters", "ui", "gpui-kit", "gpui-base"],
};

const walk = (dir, keep) => readdirSync(dir).flatMap((f) => {
  const p = join(dir, f);
  if (statSync(p).isDirectory()) return ["art", "fonts", "node_modules"].includes(f) ? [] : walk(p, keep);
  return keep(f) ? [p] : [];
});

const faults = [];
for (const p of walk(mod, (f) => f.endsWith(".js") && f !== "gpui-kit.d.ts")) {
  const rel = relative(mod, p), layer = rel.includes("/") ? rel.split("/")[0] : ".";
  const src = readFileSync(p, "utf8");
  for (const m of src.matchAll(/^\s*import\s[^"']*["']([^"']+)["']/gm)) {
    const spec = m[1];
    const to = spec.startsWith(".") ? relative(mod, resolve(dirname(p), spec)) : spec;
    const target = spec.startsWith(".") ? (to.includes("/") ? to.split("/")[0] : ".") : spec;
    if (!(ALLOWED[layer] ?? []).includes(target)) faults.push(`${rel}: imports ${spec} (${layer} may not use ${target})`);
    if (target === "herdr" && rel !== "adapters/herdr.js") faults.push(`${rel}: imports herdr (only adapters/herdr.js may)`);
  }
}
const code = [...walk(mod, (f) => f.endsWith(".js") && !f.endsWith("-data.js")), ...walk(join(repo, "tools"), (f) => /\.(py|mjs|js)$/.test(f)), ...walk(join(repo, "integrations"), (f) => f.endsWith(".py"))];
for (const p of code) {
  const n = readFileSync(p, "utf8").split("\n").length - 1;
  if (n > MAX) faults.push(`${relative(repo, p)}: ${n} lines (${MAX} at most)`);
}
for (const f of faults) console.log(f);
console.log(faults.length ? `\n${faults.length} faults` : "Layers OK");
process.exit(faults.length ? 1 : 0);
