// A guard for changes that should change nothing on screen: renders every role of the mod in Node,
// with Herdr and GPUI stood in for and a simulated clock, and prints what each role draws (the tree
// of its elements, every style call in order) and what the mod saved, as JSON lines. Two scenes:
//   demo   every block in demo (props "demo": true): the invented Fellowship, every scene
//   reel   five invented terminals with the hook's files, whose work moves on over a minute
// Run it before and after a change, and compare:
//   node tools/rendu.mjs > before.jsonl   ...   node tools/rendu.mjs > after.jsonl   &&   cmp before.jsonl after.jsonl
import { registerHooks } from "node:module";
import { spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const scene = process.argv[2];
if (!scene) {
  // each scene in a process of its own (a module keeps its state), on one time zone
  for (const s of ["demo", "reel"]) {
    const r = spawnSync(process.execPath, [fileURLToPath(import.meta.url), s], { env: { ...process.env, TZ: "UTC" }, encoding: "utf8", maxBuffer: 1 << 30 });
    process.stdout.write(r.stdout);
    if (r.status) { process.stderr.write(r.stderr); process.exitCode = r.status; }
  }
} else {

  // ---------------------------------------------------------------- the clock
  const T0 = Date.UTC(2026, 11, 2, 14, 0, 0);
  let clock = T0;
  const RealDate = Date;
  globalThis.Date = class extends RealDate {
    constructor(...a) { super(...(a.length ? a : [clock])); }
    static now() { return clock; }
  };

  // ---------------------------------------------------------------- GPUI
  const FN = "<fn>";
  const arg = (x) => (typeof x === "function" ? FN : x);
  const ser = (x) => (x && x.__node ? x.__node : x && x.__entity ? { entity: x.view.constructor.name, r: ser(x.view.render(x.cx)) } : x);
  function el(k, a) {
    const node = { k, a, o: [], c: [] };
    const self = new Proxy(node, {
      get(_t, p) {
        if (p === "__node") return node;
        if (p === "then") return undefined;
        if (p === "child") return (x) => { if (x !== null && x !== undefined && x !== false) node.c.push(ser(x)); return self; };
        if (p === "children") return (xs) => { for (const x of xs ?? []) if (x !== null && x !== undefined && x !== false) node.c.push(ser(x)); return self; };
        if (p === "when") return (c, f) => (c ? f(self) : self);
        if (p === "hover" || p === "active") return (f) => { node.o.push([p, f(el("style")).__node.o]); return self; };
        return (...xs) => { node.o.push([p, ...xs.map(arg)]); return self; };
      },
    });
    return self;
  }
  globalThis.__gpui = { View: class {}, div: () => el("div"), image: (s) => el("image", s), svg: (s) => el("svg", s), h_flex: () => el("h_flex"), v_flex: () => el("v_flex") };

  // ---------------------------------------------------------------- Herdr
  const store = new Map();
  const files = new Map();
  const runs = [];
  let props = {};
  let agents = () => [], spaces = () => [], panes = () => [];
  globalThis.__herdr = {
    props: () => props, agents: () => agents(), spaces: () => spaces(), panes: () => panes(),
    shared: (k) => (store.has(k) ? JSON.parse(store.get(k)) : null),
    setShared: (k, v) => store.set(k, JSON.stringify(v)),
    settings: () => ({ zoom: 1 }), window: () => ({ visible: true }), home: () => "/home/frodon",
    readTextFile: async (p) => files.get(p) ?? null,
    run: (cmd, a) => { runs.push([cmd, a]); },
    exec: async () => ({ stdout: "fr\n" }),
    nextCommand: () => new Promise(() => {}),
  };
  const local = new Map();
  globalThis.localStorage = { getItem: (k) => local.get(k) ?? null, setItem: (k, v) => local.set(k, String(v)) };

  const stub = (names) => `data:text/javascript,${encodeURIComponent(names.map((n) => `export const ${n} = globalThis.__S.${n};`).join("\n"))}`;
  const STUBS = {
    "gpui-kit": stub(["View", "div", "image", "svg"]).replaceAll("__S", "__gpui"),
    "gpui-base": stub(["h_flex", "v_flex"]).replaceAll("__S", "__gpui"),
    herdr: stub(["props", "agents", "spaces", "panes", "shared", "setShared", "settings", "window", "home", "readTextFile", "run", "exec", "nextCommand"]).replaceAll("__S", "__herdr"),
  };
  registerHooks({ resolve: (s, c, next) => (STUBS[s] ? { url: STUBS[s], shortCircuit: true } : next(s, c)) });

  // ---------------------------------------------------------------- views, timers
  const timers = [];
  const mkcx = (owner) => {
    const cx = {
      timer: { every: (ms, fn) => { const t = { ms, fn, owner, cx, next: clock + ms, off: false, cancel() { this.off = true; } }; timers.push(t); return t; } },
      notify: () => { owner.dirty = true; },
      spawn: (fn) => { Promise.resolve().then(() => fn(cx)).catch((e) => fail("spawn", e)); },
      new: (K, p) => { const v = new K(); const vcx = mkcx(v); v.init?.(p, vcx); return { __entity: true, view: v, cx: vcx, set_props: (q) => v.update?.(q, vcx), release: () => { for (const t of timers) if (t.owner === v) t.off = true; } }; },
      stop_propagation: () => {},
    };
    return cx;
  };
  const out = (o) => process.stdout.write(`${JSON.stringify(o)}\n`);
  const fail = (where, e) => out({ error: where, message: String(e?.stack ?? e).split("\n").slice(0, 3).join(" | ") });

  const { default: Main } = await import(pathToFileURL(join(here, "..", "mods", "middle-earth", "main.js")).href);
  const blocks = [];
  const block = (name, p) => {
    props = p;
    const v = new Main(); const cx = mkcx(v);
    try { v.init(p, cx); } catch (e) { fail(`${name}:init`, e); }
    blocks.push({ name, p, v, cx });
  };
  const draw = (b) => { props = b.p; b.v.dirty = false; try { return ser(b.v.render(b.cx)); } catch (e) { fail(`${b.name}:render@${clock - T0}`, e); return null; } };

  /** Moves the clock on to `until`, 100 ms at a time: the timers run, a block that asked is drawn again. */
  async function run(until, at = []) {
    while (clock < until) {
      clock += 100;
      for (const t of [...timers]) {
        if (t.off || t.next > clock) continue;
        t.next += t.ms;
        const b = blocks.find((x) => x.v === t.owner);
        if (b) props = b.p;
        try { await t.fn(t.cx); } catch (e) { fail("timer", e); }
      }
      await new Promise((r) => setImmediate(r));
      for (const b of blocks) if (b.v.dirty) draw(b);
      if (at.includes(clock - T0)) for (const b of blocks) out({ scene, t: clock - T0, block: b.name, tree: draw(b) });
    }
  }
  const CHECKS = [1000, 5000, 12000, 17000, 20000, 24000, 33000, 47000, 60000];

  // ---------------------------------------------------------------- the scenes
  if (scene === "demo") {
    for (const role of ["fronton", "registre", "carte", "commande", "terminal"]) block(role, { role, demo: true, lang: "en" });
  } else {
    const dir = "/home/frodon/.local/state/middle-earth";
    const prog = { key: "claude", name: "Claude Code", shell: false, agent: true };
    // [address, status by the minute's halves, what its hook says]
    const T = [["t1", ["working", "working"], "code"], ["t2", ["working", "done"], "commande"], ["t3", ["blocked", "working"], "eclaire"],
      ["t4", ["idle", "idle"], null], ["t5", ["working", "working"], "test"]];
    const half = () => (clock - T0 < 30000 ? 0 : 1);
    agents = () => T.map(([address, st], k) => ({ address, pane: `p${k}`, space: `s${k % 2}`, space_name: ["Erebor", "Bree"][k % 2], tab: `s${k % 2}-q0`, tab_index: 1,
      tab_name: `quest ${k}`, status: st[half()], app: "claude-code", program: prog, title: `quest ${k}`, pane_name: null, seq: k, pinned: false, focused: k === 0 }));
    spaces = () => [0, 1].map((r) => ({ id: `s${r}`, index: r + 1, name: ["Erebor", "Bree"][r], named: true, folder: "/home/frodon/code", machine: null, branch: "main", active: r === 0,
      status: "working", tabs: [{ id: `s${r}-q0`, index: 1, name: "quest", named: true, active: true, panes: 2, zoomed: false, settled: false, settled_at: null, changed_at: null, working_since: null, status: "working" }] }));
    panes = () => agents().map((a) => ({ pane: a.pane, terminal: a.address, status: a.status, program: prog, folder: "/home/frodon/code/erebor", branch: "main", focused: a.focused }));
    const write = () => {
      const s = (clock - T0) / 1000;
      // t1 sends a subagent from 10 s to 45 s: a companion comes to read for it, then goes (core/aides.js)
      const sent = s >= 10 && s < 45;
      if (sent) files.set(`${dir}/t1~x1.json`, JSON.stringify({ act: s < 25 ? "eclaire" : "commande", tache: 2, coups: Math.floor(s / 4), err: 0, t: clock }));
      else files.delete(`${dir}/t1~x1.json`);
      for (const [addr, , act] of T) {
        if (!act) continue;
        const n = Math.floor(s / 3);
        files.set(`${dir}/${addr}.json`, JSON.stringify({ act: s > 40 && addr === "t1" ? "commande" : act, tache: s > 50 ? 2 : 1, coups: n, frappes: n, err: addr === "t3" ? 1 : 0, errT: clock - 500,
          errTache: addr === "t3" ? 3 : 0, subs: addr === "t1" && sent ? 1 : 0, agents: addr === "t1" && sent ? { x1: T0 + 10000 } : {}, t: clock, essai: addr === "t5" ? { ok: s > 25, t: T0 + (s > 25 ? 25000 : 9000) } : undefined,
          commitT: addr === "t2" && s > 15 ? T0 + 15000 : undefined, pushT: addr === "t2" && s > 22 ? T0 + 22000 : undefined }));
      }
      const k = Math.floor(s / 3);
      files.set(`${dir}/quete.json`, JSON.stringify(Object.fromEntries(T.map(([addr], i) => [addr, { coups: k * (i + 1), taches: 1 + (s > 50 ? 1 : 0), essais: s > 25 ? 1 : 0, echecs: 1, commits: s > 15 ? 1 : 0,
        pushs: s > 22 ? 1 : 0, edits: k * (i + 1), cmds: k }]))));
    };
    const tick = { ms: 500, fn: write, owner: null, cx: null, next: T0, off: false, cancel() {} };
    timers.push(tick);
    write();
    for (const role of ["fronton", "registre", "carte", "commande"]) block(role, { role });
    block("pane", { role: "pane", pane: "p0" });
    block("pane-t3", { pane: "p2" });
  }
  await run(T0 + 60000, CHECKS);
  out({ scene, shared: Object.fromEntries([...store].sort()), local: Object.fromEntries(local), runs });
}
