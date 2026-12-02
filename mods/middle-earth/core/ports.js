// What the rules need from outside, and nothing else: the agents and what they do, where the quest
// is saved, a few settings. Two sources give them (adapters/): Herdr's real terminals with what the
// Claude Code hook writes, and the demo's invented Fellowship. The rules (core/) never ask which.
// Types only: nothing here runs.

/** @typedef {"working" | "blocked" | "done" | "idle"} Statut */

/**
 * An agent, as Herdr lists it (or the demo invents it).
 * @typedef {object} Agent
 * @property {string} address     its terminal
 * @property {string} pane
 * @property {string} space       its space (a realm) and tab (a quest)
 * @property {string} space_name
 * @property {string} tab
 * @property {number} tab_index
 * @property {string} tab_name
 * @property {Statut} status
 * @property {string | null} app  what the agent reported ("claude-code")
 * @property {{ name: string }} program
 * @property {string} title       the terminal's title
 * @property {boolean} focused
 * @property {string} [helps]     a companion's: the terminal whose subagent it is (core/aides.js)
 */

/**
 * A space (a realm) and its tabs (its quests).
 * @typedef {object} Espace
 * @property {string} id
 * @property {number} index
 * @property {string} name
 * @property {boolean} active
 * @property {Statut | null} status
 * @property {Array<{ id: string, index: number, name: string, named: boolean, active: boolean, settled: boolean, status: Statut | null }>} tabs
 */

/**
 * What the hook writes for a terminal (~/.local/state/middle-earth/<terminal>.json).
 * @typedef {object} Activite
 * @property {"pense" | "eclaire" | "code" | "commande" | "test" | "web" | "medite" | "fini"} act  what it does now
 * @property {number} [coups]     successful edits and commands this task (blows of the gesture)
 * @property {number} [frappes]   successful edits since the terminal first worked (blows on the foe); an older hook has none
 * @property {number} [err]       consecutive failed tools; errT the last one (ms)
 * @property {number} [errT]
 * @property {number} [errTache]  failed tools this task (3+: a troll)
 * @property {number} [subs]      running subagents
 * @property {Record<string, number>} [agents]  each running subagent's id and start (ms): a companion each
 * @property {number} [tache]     prompt counter (seeds the foes)
 * @property {{ ok: boolean, t: number }} [essai]  the last test run
 * @property {number} [commitT]   last git commit (ms)
 * @property {number} [pushT]     last git push (ms)
 * @property {number} [t]         last event (ms)
 */

/** The hook's ledger: terminal -> counts that only grow (coups, taches, essais, echecs, commits, pushs, edits, cmds).
 *  @typedef {Record<string, Record<string, number>>} Registre */

/** A character's sheet in the quest. @typedef {{ xp: number, coups: number, essais: number, commits: number, pushs: number, abattus: number, taches: number, m: Record<string, number> }} Fiche */

/** Where the quest is saved (a value every block of the layout reads). @typedef {{ load: () => any, save: (value: any) => void }} Livre */

/** A line of the chronicle. @typedef {{ at: number, text: string, kind: string }} Ligne */

/**
 * Where the agents come from.
 * @typedef {object} Source
 * @property {boolean} demo                    the invented Fellowship: nothing real is shown, credited or changed
 * @property {() => Agent[]} agents
 * @property {() => Espace[]} spaces
 * @property {(address: string, program?: { name?: string } | null, app?: string | null) => import("./heros.js").Hero} hero  who lives in a terminal
 * @property {() => void} keep                 saves the roster when it changed (from a timer, never from a render)
 * @property {(address: string, i: number) => void} choose   gives a terminal the character at place i of the roster
 * @property {(id: string) => Fiche} sheet     a character's sheet
 * @property {Livre | null} book               where the quest is credited; null: nothing is
 * @property {(address: string, now: number) => Promise<Activite | null>} activity  what a working agent does
 * @property {() => Promise<Registre | null>} ledger   the hook's ledger, if there is one
 * @property {(command: string, args: object) => void} act   a click's command
 * @property {(address: string, t: number) => { n: number, at: number } | null} showcase  a rise in level shown though nothing was earned
 * @property {number} blockedFor               how long a hero first seen blocked has been so (ms)
 * @property {{ load: () => Ligne[], save: (lines: Ligne[]) => void }} journal   where the chronicle is kept
 */

/**
 * The settings every block shares: every talent shown (to see them), the trade a character is kept to.
 * @typedef {object} Reglages
 * @property {() => boolean} preview
 * @property {(id: string) => string | null} pinned
 */

export {};
