// The Fellowship: who an agent is on the map. Every agent becomes a member of the Fellowship (then
// of its friends), in the order agents appear; a name stays with its terminal while it lives (the
// sources keep the roster, adapters/). Hobbits are men drawn smaller. The look, trade and gear of
// each character come from data/compagnie-data.js (tools/compagnie.py).

import { COMPAGNIE } from "../data/compagnie-data.js";

/**
 * A hero: who an agent is on the map.
 * @typedef {object} Hero
 * @property {string} name        "Gandalf", "Frodon" (a 25th agent: "Gandalf II")
 * @property {string} epithet     "le Gris", "fils d'Arathorn"
 * @property {string} id          sprite folder in art/compagnie ("gandalf")
 * @property {string} race        "istar" | "humain" | "elfe" | "nain" | "hobbit"
 * @property {string} item        what it holds: staff, sword, bow, axe, light, spade, book
 * @property {"palantir" | "mine" | "chasse" | "champ"} trade  where it works for commands and thinking
 * @property {boolean} small      a hobbit
 * @property {1 | 2 | 3} region   1 the Shire and Bree, 2 Rivendell and Isengard, 3 Rohan, Erebor, Gondor
 * @property {string} prog        the program's name ("Claude Code")
 * @property {number} seed        a stable hash of the terminal's address
 */

const ROSTER = [
  { fr: "Gandalf", en: "Gandalf", efr: "le Gris", een: "the Grey", id: "gandalf" },
  { fr: "Aragorn", en: "Aragorn", efr: "fils d'Arathorn", een: "son of Arathorn", id: "aragorn" },
  { fr: "Legolas", en: "Legolas", efr: "Vertefeuille", een: "Greenleaf", id: "legolas" },
  { fr: "Gimli", en: "Gimli", efr: "fils de Glóin", een: "son of Glóin", id: "gimli" },
  { fr: "Frodon", en: "Frodo", efr: "Sacquet", een: "Baggins", id: "frodon" },
  { fr: "Sam", en: "Sam", efr: "Gamegie", een: "Gamgee", id: "sam" },
  { fr: "Boromir", en: "Boromir", efr: "fils de Denethor", een: "son of Denethor", id: "boromir" },
  { fr: "Merry", en: "Merry", efr: "Brandebouc", een: "Brandybuck", id: "merry" },
  { fr: "Pippin", en: "Pippin", efr: "Touque", een: "Took", id: "pippin" },
  { fr: "Galadriel", en: "Galadriel", efr: "dame de la Lórien", een: "Lady of Lórien", id: "galadriel" },
  { fr: "Elrond", en: "Elrond", efr: "seigneur de Fondcombe", een: "Lord of Rivendell", id: "elrond" },
  { fr: "Arwen", en: "Arwen", efr: "Undómiel", een: "Undómiel", id: "arwen" },
  { fr: "Bilbon", en: "Bilbo", efr: "Sacquet", een: "Baggins", id: "bilbon" },
  { fr: "Éowyn", en: "Éowyn", efr: "du Rohan", een: "of Rohan", id: "eowyn" },
  { fr: "Faramir", en: "Faramir", efr: "capitaine du Gondor", een: "Captain of Gondor", id: "faramir" },
  { fr: "Théoden", en: "Théoden", efr: "roi du Rohan", een: "King of Rohan", id: "theoden" },
  { fr: "Thorin", en: "Thorin", efr: "Écu-de-Chêne", een: "Oakenshield", id: "thorin" },
  { fr: "Saroumane", en: "Saruman", efr: "le Blanc", een: "the White", id: "saroumane" },
  { fr: "Radagast", en: "Radagast", efr: "le Brun", een: "the Brown", id: "radagast" },
  { fr: "Éomer", en: "Éomer", efr: "maréchal du Rohan", een: "Marshal of Rohan", id: "eomer" },
  { fr: "Haldir", en: "Haldir", efr: "de la Lórien", een: "of Lórien", id: "haldir" },
  { fr: "Balin", en: "Balin", efr: "fils de Fundin", een: "son of Fundin", id: "balin" },
  { fr: "Glorfindel", en: "Glorfindel", efr: "de Fondcombe", een: "of Rivendell", id: "glorfindel" },
  { fr: "Celeborn", en: "Celeborn", efr: "seigneur de la Lórien", een: "Lord of Lórien", id: "celeborn" },
];
// each hero's home region on the map (1 the Shire and Bree, 2 Rivendell and Isengard, 3 Rohan, Erebor, Gondor)
const REGION = {
  Gandalf: 2, Aragorn: 1, Legolas: 2, Gimli: 3, Frodo: 1, Sam: 1, Boromir: 3, Merry: 1, Pippin: 1, Galadriel: 2,
  Elrond: 2, Arwen: 2, Bilbo: 1, "Éowyn": 3, Faramir: 3, "Théoden": 3, Thorin: 3, Saruman: 2, Radagast: 1,
  "Éomer": 3, Haldir: 2, Balin: 3, Glorfindel: 2, Celeborn: 2,
};
// each character's people (for the card); the look, trade and gear come from compagnie-data.js
const RACE = {
  gandalf: "istar", saroumane: "istar", radagast: "istar",
  aragorn: "humain", boromir: "humain", faramir: "humain", theoden: "humain", eomer: "humain", eowyn: "humain",
  legolas: "elfe", galadriel: "elfe", elrond: "elfe", arwen: "elfe", haldir: "elfe", glorfindel: "elfe", celeborn: "elfe",
  gimli: "nain", thorin: "nain", balin: "nain",
  frodon: "hobbit", sam: "hobbit", merry: "hobbit", pippin: "hobbit", bilbon: "hobbit",
};

/** How many characters there are to choose from. */
export const CAST_SIZE = ROSTER.length;

/**
 * The character at place `i` of the roster.
 * @param {number} i
 * @param {{ seed?: number, program?: { name?: string } | null, app?: string | null, lang?: string }} [who]
 *   the seed of whoever plays it (a stable hash of its address), its program, the language of the names
 * @returns {Hero}
 */
export function heroAt(i, { seed = i, program = null, app = null, lang = "fr" } = {}) {
  const r = ROSTER[i % ROSTER.length];
  const en = lang === "en";
  const lap = Math.floor(i / ROSTER.length);              // a 25th agent: "Gandalf II"
  const num = lap ? ` ${["", "II", "III", "IV", "V"][Math.min(lap, 4)]}` : "";
  const c = COMPAGNIE[r.id] ?? { small: false, item: "sword", trade: "chasse" };
  return {
    name: (en ? r.en : r.fr) + num, epithet: en ? r.een : r.efr, id: r.id, race: RACE[r.id] ?? "humain",
    item: c.item, trade: c.trade, small: c.small,
    region: /** @type {1 | 2 | 3} */ (REGION[r.en] ?? 1 + ((seed >>> 4) % 3)),
    prog: program?.name ?? app ?? "", seed,
  };
}

/**
 * Each living terminal's place in the roster: the place it kept, else the first free one, the new
 * terminals taken in the order of their addresses.
 * @param {Record<string, number>} kept   address -> place, as saved
 * @param {string[]} live                 the addresses of the terminals alive now
 * @returns {Record<string, number>}
 */
export function assign(kept, live) {
  /** @type {Record<string, number>} */
  const next = {};
  const used = new Set();
  for (const a of live) if (kept[a] !== undefined && !used.has(kept[a])) { next[a] = kept[a]; used.add(kept[a]); }
  const fresh = live.filter((a) => next[a] === undefined).sort((x, y) => x.localeCompare(y, "en", { numeric: true }));
  let i = 0;
  for (const a of fresh) {
    while (used.has(i)) i++;
    next[a] = i; used.add(i);
  }
  return next;
}

/** The roster once the terminal at `address` takes place `i`: whoever had it takes the other's. */
export function swap(cur, address, i) {
  const next = { ...cur };
  const other = Object.keys(next).find((a) => a !== address && next[a] === i);
  if (other) next[other] = next[address];
  next[address] = i;
  return next;
}
