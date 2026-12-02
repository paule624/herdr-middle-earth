// The companions who come to help: one per subagent a working hero has sent (the hook's `agents`, each
// with an activity file of its own, <terminal>~<id>), a character no terminal plays. It works in its
// hero's region, at what its subagent does, and goes when the subagent is done.

import { hash } from "./hash.js";
import { CAST_SIZE, heroAt } from "./heros.js";

/** At most this many companions beside one hero. */
export const AIDES = 3;

/**
 * The companions of these heroes.
 * @param {Array<{ a: import("./ports.js").Agent, h: import("./heros.js").Hero }>} heroes
 * @param {(address: string) => import("./ports.js").Activite | null} fileOf  a terminal's activity file
 * @param {string} lang
 * @returns {Array<{ a: import("./ports.js").Agent, h: import("./heros.js").Hero }>}
 */
export function companions(heroes, fileOf, lang) {
  const taken = new Set(heroes.map((u) => u.h.id));
  const out = [];
  for (const { a, h } of heroes) {
    if (a.status !== "working") continue;
    const sent = fileOf(a.address)?.agents ?? {};
    const ids = Object.keys(sent).filter((id) => !id.startsWith("?")).sort((x, y) => sent[x] - sent[y]).slice(0, AIDES);
    for (const id of ids) {
      const address = `${a.address}~${id}`, seed = hash(address);
      // a character of its own, the same for this subagent from one render to the next
      let i = seed % CAST_SIZE;
      for (let n = 0; n < CAST_SIZE && taken.has(heroAt(i).id); n++) i = (i + 1) % CAST_SIZE;
      const c = heroAt(i, { seed, program: a.program, lang });
      taken.add(c.id);
      out.push({ a: { ...a, address, status: /** @type {import("./ports.js").Statut} */ ("working"), focused: false, helps: a.address }, h: { ...c, region: h.region } });
    }
  }
  return out;
}
