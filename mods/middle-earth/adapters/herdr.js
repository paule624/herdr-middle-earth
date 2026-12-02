// Herdr: the only module that speaks to it. For the views (host): the block's props, the window, the
// commands sent to the mod, the values every block shares, the language. For the rules (herdr, a
// Source, core/ports.js): the real terminals, who lives in each, and what the Claude Code hook
// writes for them.

import { agents, spaces, panes, props, run, exec, shared, setShared, settings, nextCommand, home, readTextFile, window as appWindow } from "herdr";
import { hash } from "../core/hash.js";
import { CAST_SIZE, assign, heroAt, swap } from "../core/heros.js";
import { blank } from "../core/quete.js";

const LANG = "middle-earth.lang";
const ROSTER = "tdm.roster";
const QUEST = "tdm.quete";
const PINS = "tdm.metiers";
const PREVIEW = "tdm.apercu";       // `herdr-app do middle-earth.talents`: every talent shown, on the map and in the card
const CHRONICLE = "tdm.chronique";
let asked = false;

/** Herdr, for the views. */
export const host = {
  props: () => props(),
  /** The window's zoom (event positions and sizes are window px; layout values are not). */
  zoom: () => Number(settings()?.zoom) || 1,
  /** False while the window is hidden: nothing needs to move. */
  visible: () => appWindow()?.visible !== false,
  nextCommand: () => nextCommand(),
  panes: () => panes(),
  run: (cmd, args) => run(cmd, args),
  /** A value every block of the layout reads (Herdr persists it). */
  shared: (key) => shared(key),
  share: (key, value) => setShared(key, value),
  lang: () => props()?.lang ?? shared(LANG) ?? "fr",
  /** Reads the system language once per start (call it from init): TL_LANG, else the system's first language. */
  detectLang(cx) {
    if (asked) return;
    asked = true;
    cx.spawn(async () => {
      try {
        const r = await exec("sh", ["-c",
          'if [ -n "$TL_LANG" ]; then echo "$TL_LANG"; exit; fi; ' +
          '(defaults read -g AppleLanguages 2>/dev/null | sed -n 2p | tr -d " \\"(),"); ' +
          'echo "${LC_ALL:-${LC_MESSAGES:-$LANG}}"']);
        const first = (r.stdout ?? "").split("\n").map((s) => s.trim()).find(Boolean) ?? "";
        const l = /^fr/i.test(first) ? "fr" : "en";
        if (shared(LANG) !== l) setShared(LANG, l);
      } catch {}
    });
  },
  // every talent shown, to see them (a shared value: the map and the card are two blocks)
  preview: () => Boolean(/** @type {any} */ (shared(PREVIEW))?.on),
  setPreview(on) { if (host.preview() !== on) setShared(PREVIEW, { on, at: Date.now() }); },
  /** Turns the preview on or off, once: every map that is alive hears the same command. */
  togglePreview() {
    const at = /** @type {any} */ (shared(PREVIEW))?.at ?? 0;
    if (Date.now() - at > 1000) host.setPreview(!host.preview());
  },
  /** The trade pinned to a character, or null: it changes with each task (core/metiers.js). */
  pinned: (id) => /** @type {Record<string, string> | null} */ (shared(PINS))?.[id] ?? null,
  pin(id, trade) {
    const cur = { .../** @type {Record<string, string>} */ (shared(PINS) ?? {}) };
    if (trade) cur[id] = trade; else delete cur[id];
    setShared(PINS, cur);
  },
};

/** Each living agent's place in the roster: kept, new agents take the first free one (core/heros.js). */
const roster = () => assign(/** @type {Record<string, number>} */ (shared(ROSTER)) ?? {}, agents().map((a) => a.address));
const state = () => `${home()}/.local/state/middle-earth`;
const readJson = async (path) => { try { return JSON.parse((await readTextFile(path)) ?? "null"); } catch { return null; } };

/** The real terminals. @type {import("../core/ports.js").Source} */
export const herdr = {
  demo: false,
  agents: () => agents(),
  spaces: () => spaces(),
  hero(address, program = null, app = null) {
    const h = hash(address);
    return heroAt(roster()[address] ?? (h % CAST_SIZE), { seed: h, program, app, lang: host.lang() });
  },
  keep() {
    const next = roster();
    if (JSON.stringify(next) !== JSON.stringify(shared(ROSTER) ?? {})) setShared(ROSTER, next);
  },
  choose: (address, i) => setShared(ROSTER, swap(roster(), address, i)),
  sheet: (id) => ({ ...blank(), ...(/** @type {any} */ (shared(QUEST))?.heros?.[id] ?? {}) }),
  book: { load: () => shared(QUEST), save: (v) => setShared(QUEST, v) },
  activity: (address) => readJson(`${state()}/${address}.json`),
  ledger: () => readJson(`${state()}/quete.json`),
  act: (cmd, args) => run(cmd, args),
  showcase: () => null,
  blockedFor: 0,
  journal: {
    load() { try { return JSON.parse(localStorage.getItem(CHRONICLE) ?? "[]"); } catch { return []; } },
    save(lines) { try { localStorage.setItem(CHRONICLE, JSON.stringify(lines)); } catch {} },
  },
};
