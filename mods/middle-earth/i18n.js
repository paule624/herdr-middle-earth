// Middle-earth: every visible string, in French and English.
// The language: TL_LANG, else the system's first language.

import { exec, shared, setShared, props } from "herdr";

const KEY = "middle-earth.lang";
let asked = false;

/** Reads the system language once per start (call it from init). */
export function detectLang(cx) {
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
      if (shared(KEY) !== l) setShared(KEY, l);
    } catch {}
  });
}

export const lang = () => props()?.lang ?? shared(KEY) ?? "fr";

const S = {
  fr: {
    title: "Terre du Milieu",
    subtitle: "Chroniques de la Communauté",
    company: "La Communauté",
    onRoad: (n, all) => `${n} / ${all} en route`,
    noHero: "Nul héros",
    realms: "Royaumes",
    realmLine: (q, h) => `${q} quête${q > 1 ? "s" : ""} · ${h} héros`,
    newQuest: "Quête",
    newRealm: "Royaume",
    newQuestTip: "Ouvrir une nouvelle quête (onglet) dans ce royaume",
    newRealmTip: "Fonder un nouveau royaume (espace)",
    alert: (n) => `${n} appelle à l'aide !`,
    alerts: (n) => `${n} héros appellent à l'aide !`,
    alertTip: "Rejoindre ce héros",
    status: { working: "En route", blocked: "Appelle à l'aide", done: "Quête accomplie", idle: "Au bivouac" },
    cls: { mage: "mage", guerrier: "guerrier", rodeur: "rôdeur", pretre: "prêtre", artificier: "artificier", voleur: "voleur" },
    race: { humain: "humain", elfe: "elfe", nain: "nain", istar: "magicien", hobbit: "hobbit" },
    gear: { staff: "bâton", sword: "épée", bow: "arc", axe: "hache", light: "lumière elfique", spade: "bêche", book: "plume" },
    heroLine: (n, r, c) => `${n}, ${c} ${r}`,
    map: "Carte de la Terre du Milieu",
    places: {
      gue: "Le Poney Fringant", comte: "La Comté", galgals: "Les Galgals", moria: "La Moria", fangorn: "Fangorn", rohan: "Edoras", bois: "La Vieille Forêt", lac: "Lac Evendim", crocs: "Les Monts Brumeux",
      tour: "Isengard", pont: "Pont du Brandevin", forge: "Erebor", temple: "Fondcombe", aube: "Minas Tirith",
    },
    empty: "« Tous ceux qui errent ne sont pas perdus. » Lancez un agent : il rejoindra la Communauté.",
    camp: "Bivouac",
    help: ["À l'aide !", "Vous ne passerez pas !"],
    drag: "Glisser pour voyager",
    chronicle: "Chronique de la Communauté",
    nazgul: "Nazgûl",
    foeA: { orque: "un orque", uruk: "un Uruk-hai", gobelin: "un gobelin", loup: "un warg", spectre: "un spectre", troll: "un troll des cavernes" },
    chron: {
      joins: (n) => `${n} rejoint la Communauté.`,
      sets: (n, q) => `${n} part en quête${q ? ` : ${q}` : ""}.`,
      done: (n) => `${n} a accompli sa quête et attend la suite.`,
      help: (n) => `${n} appelle à l'aide !`,
      leaves: () => `Un compagnon quitte la Communauté.`,
      felled: (n, f) => `${n} a abattu ${f}.`,
      sealed: (n) => `${n} scelle son travail (commit).`,
      eagle: (n) => `Un grand aigle emporte le message de ${n} (push).`,
      nazgul: (n) => `Un Nazgûl rôde autour de ${n}… il attend toujours une réponse.`,
      level: (n, l) => `${n} atteint le niveau ${l}.`,
      learns: (n, s) => `${n} apprend son coup de maître : ${s} !`,
      talent: (n, t, b) => `${n} acquiert le talent ${t} (${b}).`,
      rank: (n, r, g) => `${n} est désormais ${r} de la Communauté : ${g} !`,
    },
    sealed: "Scellé !", sent: "Message envoyé !", testsOk: "Tests réussis !", testsKo: "Tests en échec", ouch: "Aïe !",
    activity: "Activité",
    doing: {
      champ: "Travaille aux champs", chasse: "S'entraîne au tir", foret: "Explore la forêt", palantir: "Consulte le palantír", combat: "Combat !",
      mine: "Creuse la mine", medite: "Médite", test: "S'entraîne au mannequin", marche: "En chemin",
      working: "En route", blocked: "Appelle à l'aide", done: "Quête accomplie", idle: "Au coin du feu",
    },
    foes: { orque: "Orque", uruk: "Uruk-hai", gobelin: "Gobelin", loup: "Warg", spectre: "Spectre", troll: "Troll des cavernes" },

    chosen: "Héros choisi", noneChosen: "Choisissez un héros sur la carte.",
    hero: "Héros", change: "Changer de héros", pick: "Choisir un héros", cancel: "Annuler", swap: "joué par un autre agent, ils échangent",
    level: "Niveau", lvl: "niv.", levelUp: (n) => `Niveau ${n} !`,
    ranks: ["Compagnon", "Vétéran", "Champion", "Légende"],
    skill: "Coup de maître", skillAt: (l) => `au niveau ${l}`,
    skills: { sword: "Fend-le-vent", bow: "Triple trait", axe: "Fend-la-terre", staff: "Foudre", light: "Pluie d'étoiles", spade: "Main verte", book: "Disparition" },
    skillTip: (n) => `Se joue tout seul, tous les ${n} coups réussis d'une tâche.`,
    perks: ["", "arme enchantée", "arme dorée", "arme de légende"],
    trades: { chasse: "Chasse", mine: "Mine", champ: "Champ", palantir: "Palantír" }, auto: "Auto",
    branches: { combat: "Combat", chasse: "Chasse", mine: "Mine", champ: "Champ", palantir: "Palantír" },
    talents: "Talents", back: "Retour", mastery: "maîtrise", gifted: "doué", clumsy: "malhabile",
    talentsHint: "Rien à choisir : chaque talent se gagne tout seul, à force de pratique.",
    talentsTip: "Les maîtrises montent avec le travail : les éditions pour le combat, les commandes pour le métier du moment. Ce pour quoi son peuple est fait monte plus vite.",
    nodes: { combat: ["Main sûre", "Fureur", "Maître d'armes"], chasse: ["Œil vif", "Dans le mille", "Maître chasseur"], mine: ["Bras solide", "Filon d'or", "Maître mineur"],
      champ: ["Bon terreau", "Champ fleuri", "Maître jardinier"], palantir: ["Regard clair", "Vision", "Maître du savoir"] },
    nodeTip: { quick: "geste 10 % plus vif", master: "geste 25 % plus vif", combat: "les ennemis tombent en trois coups au lieu de quatre", chasse: "un éclat d'or sur la cible",
      mine: "des pépites d'or jaillissent du rocher", champ: "des fleurs poussent là où il bêche", palantir: "la pierre répond d'un second halo" },
    autoTip: "Métier : il en change à chaque nouvelle tâche.",
    keepTip: (m) => `Métier : toujours ${m}.`, aptUp: "Son peuple y est doué : le geste est plus vif.", aptDown: "Son peuple y est malhabile : le geste est plus lent.",
    ranksTip: "Vétéran au niveau 5 : arme enchantée · Champion au niveau 10 : arme dorée · Légende au niveau 20 : arme de légende. Le coup de maître revient plus souvent à chaque rang.",
    deeds: { coups: "Coups portés", taches: "Quêtes", essais: "Épreuves", commits: "Sceaux", pushs: "Aigles", abattus: "Ennemis" },
    deedTip: {
      coups: (g) => `Coups portés : chaque édition ou commande réussie (+${g.coup} XP)`,
      taches: (g) => `Quêtes : chaque demande confiée à l'agent (+${g.tache} XP)`,
      abattus: (g) => `Ennemis : un ennemi tombe toutes les 4 éditions (+${g.abattu} XP)`,
      essais: (g) => `Épreuves : chaque lancement de tests (+${g.essai} XP réussi, +${g.echec} XP échoué)`,
      commits: (g) => `Sceaux : chaque commit (+${g.commit} XP)`,
      pushs: (g) => `Aigles : chaque push (+${g.push} XP)`,
    },
    questLabel: "Quête", next: "Suivant",
    scroll: "Parchemin",
    splitR: "Scinder à droite", splitD: "Scinder en bas", zoom: "Agrandir", close: "Fermer",
    goTip: (n) => `Rejoindre ${n}`,
    hours: ["l'aube", "le matin", "midi", "l'après-midi", "le soir", "la nuit"],
  },
  en: {
    title: "Middle-earth",
    subtitle: "Chronicles of the Fellowship",
    company: "The Fellowship",
    onRoad: (n, all) => `${n} / ${all} on the road`,
    noHero: "No heroes",
    realms: "Realms",
    realmLine: (q, h) => `${q} quest${q > 1 ? "s" : ""} · ${h} hero${h > 1 ? "es" : ""}`,
    newQuest: "Quest",
    newRealm: "Realm",
    newQuestTip: "Open a new quest (tab) in this realm",
    newRealmTip: "Found a new realm (space)",
    alert: (n) => `${n} calls for aid!`,
    alerts: (n) => `${n} heroes call for aid!`,
    alertTip: "Go to this hero",
    status: { working: "On the road", blocked: "Calls for aid", done: "Quest fulfilled", idle: "At camp" },
    cls: { mage: "mage", guerrier: "warrior", rodeur: "ranger", pretre: "priest", artificier: "artificer", voleur: "rogue" },
    race: { humain: "man", elfe: "elf", nain: "dwarf", istar: "wizard", hobbit: "hobbit" },
    gear: { staff: "staff", sword: "sword", bow: "bow", axe: "axe", light: "elven light", spade: "spade", book: "quill" },
    heroLine: (n, r, c) => `${n}, ${r} ${c}`,
    map: "Map of Middle-earth",
    places: {
      gue: "The Prancing Pony", comte: "The Shire", galgals: "The Barrow-downs", moria: "Moria", fangorn: "Fangorn", rohan: "Edoras", bois: "The Old Forest", lac: "Lake Evendim", crocs: "The Misty Mountains",
      tour: "Isengard", pont: "Brandywine Bridge", forge: "Erebor", temple: "Rivendell", aube: "Minas Tirith",
    },
    empty: "“Not all those who wander are lost.” Start an agent and it will join the Fellowship.",
    camp: "Camp",
    help: ["Help!", "You shall not pass!"],
    drag: "Drag to travel",
    chronicle: "Chronicle of the Fellowship",
    nazgul: "Nazgûl",
    foeA: { orque: "an orc", uruk: "an Uruk-hai", gobelin: "a goblin", loup: "a warg", spectre: "a wraith", troll: "a cave troll" },
    chron: {
      joins: (n) => `${n} joins the Fellowship.`,
      sets: (n, q) => `${n} sets out${q ? `: ${q}` : ""}.`,
      done: (n) => `${n} fulfilled the quest and awaits word.`,
      help: (n) => `${n} calls for aid!`,
      leaves: () => `A companion leaves the Fellowship.`,
      felled: (n, f) => `${n} felled ${f}.`,
      sealed: (n) => `${n} seals the work (commit).`,
      eagle: (n) => `A great eagle carries ${n}'s message away (push).`,
      nazgul: (n) => `A Nazgûl circles ${n}… still waiting for an answer.`,
      level: (n, l) => `${n} reaches level ${l}.`,
      learns: (n, s) => `${n} learns a master stroke: ${s}!`,
      talent: (n, t, b) => `${n} gains the talent ${t} (${b}).`,
      rank: (n, r, g) => `${n} is now a ${r} of the Fellowship: ${g}!`,
    },
    sealed: "Sealed!", sent: "Message sent!", testsOk: "Tests passed!", testsKo: "Tests failing", ouch: "Ouch!",
    activity: "Doing",
    doing: {
      champ: "Working the fields", chasse: "Target practice", foret: "Scouting the forest", palantir: "Gazing into the palantír", combat: "Fighting!",
      mine: "Digging the mine", medite: "Meditating", test: "Training at the dummy", marche: "On the way",
      working: "On the road", blocked: "Calls for aid", done: "Quest fulfilled", idle: "By the fire",
    },
    foes: { orque: "Orc", uruk: "Uruk-hai", gobelin: "Goblin", loup: "Warg", spectre: "Wraith", troll: "Cave troll" },

    chosen: "Chosen hero", noneChosen: "Pick a hero on the map.",
    hero: "Hero", change: "Change hero", pick: "Choose a hero", cancel: "Cancel", swap: "played by another agent, they swap",
    level: "Level", lvl: "lvl", levelUp: (n) => `Level ${n}!`,
    ranks: ["Companion", "Veteran", "Champion", "Legend"],
    skill: "Master stroke", skillAt: (l) => `at level ${l}`,
    skills: { sword: "Windcleaver", bow: "Triple shot", axe: "Earthsplitter", staff: "Lightning", light: "Starfall", spade: "Green thumb", book: "Vanishing" },
    skillTip: (n) => `Plays by itself, every ${n} successful blows of a task.`,
    perks: ["", "enchanted gear", "gilded gear", "gear of legend"],
    trades: { chasse: "Hunt", mine: "Mine", champ: "Fields", palantir: "Palantír" }, auto: "Auto",
    branches: { combat: "Combat", chasse: "Hunt", mine: "Mine", champ: "Fields", palantir: "Palantír" },
    talents: "Talents", back: "Back", mastery: "mastery", gifted: "gifted", clumsy: "clumsy",
    talentsHint: "Nothing to choose: each talent comes by itself, with practice.",
    talentsTip: "Masteries rise with the work: edits for combat, commands for the trade of the moment. What its people are made for rises faster.",
    nodes: { combat: ["Sure hand", "Fury", "Master-at-arms"], chasse: ["Keen eye", "Bull's-eye", "Master hunter"], mine: ["Strong arm", "Vein of gold", "Master miner"],
      champ: ["Good soil", "In bloom", "Master gardener"], palantir: ["Clear sight", "Vision", "Master of lore"] },
    nodeTip: { quick: "a gesture 10% quicker", master: "a gesture 25% quicker", combat: "foes fall in three blows instead of four", chasse: "a flash of gold on the target",
      mine: "nuggets of gold leap from the rock", champ: "flowers come up where it digs", palantir: "the stone answers with a second halo" },
    autoTip: "Trade: a new one with each task.",
    keepTip: (m) => `Trade: always ${m}.`, aptUp: "Its people have the knack: the gesture is quicker.", aptDown: "Its people are clumsy at it: the gesture is slower.",
    ranksTip: "Veteran at level 5: enchanted gear · Champion at level 10: gilded gear · Legend at level 20: gear of legend. The master stroke comes round more often with each rank.",
    deeds: { coups: "Blows struck", taches: "Quests", essais: "Trials", commits: "Seals", pushs: "Eagles", abattus: "Foes" },
    deedTip: {
      coups: (g) => `Blows struck: every successful edit or command (+${g.coup} XP)`,
      taches: (g) => `Quests: every request given to the agent (+${g.tache} XP)`,
      abattus: (g) => `Foes: a foe falls every 4 edits (+${g.abattu} XP)`,
      essais: (g) => `Trials: every test run (+${g.essai} XP passed, +${g.echec} XP failed)`,
      commits: (g) => `Seals: every commit (+${g.commit} XP)`,
      pushs: (g) => `Eagles: every push (+${g.push} XP)`,
    },
    questLabel: "Quest", next: "Next",
    scroll: "Scroll",
    splitR: "Split right", splitD: "Split down", zoom: "Zoom", close: "Close",
    goTip: (n) => `Go to ${n}`,
    hours: ["dawn", "morning", "noon", "afternoon", "evening", "night"],
  },
};

/** A string by key; a function value is called with the extra arguments. */
export function t(key, ...args) {
  const v = (S[lang()] ?? S.fr)[key];
  return typeof v === "function" ? v(...args) : v;
}
