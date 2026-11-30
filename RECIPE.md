# Terre du Milieu

A Middle-earth layout: a pixel-art map fills the top of the window, the terminal sits below it,
and every coding agent is a member of the Fellowship who walks the road to where its work is
done, fights orcs while it edits code, mines, shoots at targets, gazes into the palantír or
works the fields, rests by a camp fire when idle, and calls for help (with a Nazgûl circling)
when blocked. A parchment column on the left holds the realms and quests, a minimap and the
chosen hero's card.

![Terre du Milieu](preview.png)

## What you see

- **Top bar (54 px, drags the window, traffic lights at 18,26):** dark leather `#22170f` with
  a gold rule (`#8a6334` then `#d9a441`, 2 px). Left: a plain gold ring in pixel art with a warm glow (`art/anneau.png`, no inscription), "TERRE DU MILIEU" in
  Cinzel Decorative 19 px `#f2c25a` over "CHRONIQUES DE LA COMMUNAUTÉ" in Cinzel 10 px. Centre:
  a pill with each hero's portrait (27 px) and a status jewel, "LA COMMUNAUTÉ" and
  "n / m en route". When a hero is blocked, a pulsing red pill "Arwen appelle à l'aide !".
  Right: sun or moon and the clock (Cinzel 18 px).
- **Left column (268 px):** a parchment panel `#ecdcb4` framed in leather and gold.
  "Royaumes": one card per space with a cloth banner (colour and gold charge from a hash of its
  name), "I · NAME", "n quêtes · m héros", then its tabs as quests (status jewel, name — or the
  agent's terminal title when the tab is unnamed — and the portraits of the heroes on it).
  Buttons "+ Quête" and "+ Royaume". Below (430 px): "Carte de la Terre du Milieu" with the
  minimap (gold squares for places, coloured dots for heroes, a gold frame for the view), the
  "Animations oui/non" switch, and "Héros choisi": the focused agent's portrait (81 px, hobbits
  60), name in Cinzel Decorative, epithet ("le Gris"), race and class, program, status,
  "Activité : …" and its quest, with "Aller" and "Suivant ».
- **Map (top right, takes the rest):** a world of 3000 × 640 px in pixel art (one art pixel =
  3 px). West to east: the Shire's hedged fields, barn, well and two market stalls; Lake
  Evendim; the Barrow-downs (a mound with standing stones and a mine mouth); the Prancing Pony;
  the Old Forest; the Brandywine and its wooden bridge; Rivendell (a gold-roofed temple) and its
  gardens; the Misty Mountains with the Doors of Durin; Fangorn and a pond; Isengard (a tower);
  the dry plains of Rohan with Edoras (a keep) and its farms; Erebor (a forge) and its mine;
  Minas Tirith (a great hall) at the road's end. Three camp fires (the Shire, Rivendell, Rohan).
  Place names on small leather plaques (Cinzel 12 px), under the heroes. Frame: 3 px leather
  `#33241a` and a 1 px gold rule. Hint top right: "✥ Glisser pour voyager". Chronicle bottom
  left: the last four events, newest first, fading.
- **Terminal (400 px, under the map):** the active tab's panes on `#22170f`, 1 px `#5a4128`
  borders, 2 px `#e2ae4a` focus, each with a 30 px leather header: the hero's portrait, "Gandalf
  le Gris", "· Claude Code", a status pill, folder and branch, and four small buttons (split
  right, split down, zoom, close).
- **Theme `Terre-du-Milieu`:** walnut background `#17120d`, parchment text `#ecdfc4`, gold cursor
  `#e2ae4a`, earthy ANSI colours.

## How it behaves

- **Who is who:** agents get the roster in order of appearance (Gandalf, Aragorn, Legolas,
  Gimli, Frodo, Sam, Boromir, Merry, Pippin, Galadriel, Elrond, Arwen, Bilbo, Éowyn, Faramir,
  Théoden, Thorin, Saruman, Radagast, Éomer, Haldir, Balin, Glorfindel, Celeborn; a 25th is
  "Gandalf II"). The assignment is kept in shared state `tdm.roster` while the terminal lives.
  Each has a sprite, a home region (1 Shire/Bree, 2 Rivendell/Isengard, 3 Rohan/Erebor/Gondor)
  and hobbits are drawn at 66 %.
- **Status (Herdr):** idle → walks to its region's fire and sits (`rest`), "z" rising; done →
  walks to its region's hall (the Prancing Pony, Rivendell, Minas Tirith), gold ring and "?";
  blocked → halts where it stands, pulsing red ring, "!" bobbing, a bubble alternating "À
  l'aide !" / "Vous ne passerez pas !"; after 2 minutes blocked a Nazgûl (the wraith sprite,
  faced towards the hero) circles it and the chronicle says so.
- **Working, with the hook:** the scene follows the activity file. Editing → battle at the
  region's battlefield: foe beside the hero on the side its gesture strikes (the elf archer
  aims left, everyone else right), name plate and blow pips over it; each successful edit or
  command is a blow, 4 fell it (fade and dust), 3 failed tools in a task bring a cave troll (8
  blows); a failed tool flashes "Aïe !". Commands and thinking → the hero's trade: warriors and
  artificers mine (sparks and chips), rangers and rogues shoot at a target (arrows or knives
  flying), mages and priests gaze into the palantír (a dark globe with violet fire), hobbits
  work the fields (clods and straw); "· · ·" while thinking. Reading → a forest edge, idle,
  crows circling. Web → the palantír. Tests → a training dummy appears beside it (falls if they
  pass, "Tests réussis !" / "Tests en échec"). Compacting → sits, runes orbit, a crystal
  pulses. Commit → a sealed scroll and "Scellé !". Push → a great eagle flies off east,
  "Message envoyé !". One will-o'-the-wisp per running subagent.
- **Working, no hook (other agents):** walks its region's road, a new stretch every ~40 s.
- **Walking:** routes go onto the road, along it and off it, around buildings and lakes (boxes
  grown by 12 px), at each hero's sprite speed (hobbits 70 %). A scene changes only after it has
  been asked for 6 s and held 15 s, or 12 s and 35 s when it means walking elsewhere;
  meditation, tests and the end of work switch at once.
- **Camera:** starts on the focused hero, follows focus changes, minimap clicks (shared
  `tdm.goto`) and drags (both axes); `ctrl-alt-1/2/3` (commands `terre-du-milieu.ouest`,
  `.centre`, `.est`) jump to the regions.
- **Chronicle:** joins, quests set out, quests done, calls for aid, foes felled, commits,
  pushes, Nazgûl; 40 kept in the mod's localStorage.
- **Clicks:** a hero, a portrait or a "!" pill focuses its terminal; a realm or quest selects
  it; "Aller" / "Suivant ». In the demo, clicks do nothing (its heroes have no terminal).
- **Portraits** everywhere are a bust cut from the hero's own map sprite (`stand.png`, the top
  57 %), so the bar, the realms, the card and the pane header always show the hero of the map.
- **Day and night:** night from 20:00 to 07:00: a blue wash over the ground, lit windows
  (`iso-*-nuit.svg`), night sprites (`-n`), brighter fire glows, guards' lanterns.
- **Animations off:** everything freezes on its first frame, no timers.

## Built from

- **Layout `layouts/Terre-du-Milieu.json`:** column [`fronton` block 54 px, row `royaume`
  (padding 6, gap 6) [column `gauche` 268 px [`registre` weight 1, `commande` 430 px], column
  `droite` [`carte` weight 1, `main` 400 px: `{ "tab": "active" }` with a pane header mod]]].
  Every block is mod `terre-du-milieu` with `props.role`: `fronton`, `registre`, `commande`,
  `carte`, `pane`; the demo adds `terminal` and `"demo": true`.
- **Mod `mods/terre-du-milieu/`:** `main.js` (roles), `kit.js` (palette, roster, `heroOf`,
  portraits, banners, buttons), `i18n.js`, `fronton.js`, `registre.js`, `commande.js`,
  `pane.js`, `carte.js` (camera, goals, heroes, frame timer, chronicle, Nazgûl), `monde.js`
  (regions and their places, road routing around obstacles, walking legs), `activite.js`
  (activity files, anti-zapping, scenes, foes, dummy, effects), `vie.js` (villagers and
  animals), `demo.js` and `terminal.js` (the demo), data files `heros-data.js`,
  `creatures-data.js`, `heros-variantes.js`, `terre-data.js`, and `KEYS.json`.
- **Herdr API:** `agents()`, `spaces()`, `panes()`, `props()`, `shared`/`setShared`,
  `nextCommand()`, `readTextFile`, `home()`, `exec` (once, `sh`, for the language),
  `window()`, `settings().zoom`, `run("agent.focus" | "agent.next" | "space.select" |
  "tab.select" | "tab.new" | "space.new" | "pane.*")`.
- **Art:** World of Codecraft's heroes (elves, dwarves, men; orcs as foes), creatures,
  isometric buildings, rings and markers (MIT); the elf mage repainted grey, white and brown by
  `tools/teintes.py`; the ground by `tools/terre.py`; banners and ornaments by `tools/gen.py`;
  the eagle by `tools/aigle.py`; the ring by `tools/anneau.py`. Fonts Cinzel, Cinzel Decorative, Alegreya Sans (OFL).
- **Hook:** `integrations/claude-code/tdm-activity.py` writes
  `~/.local/state/terre-du-milieu/<HC_TERMINAL_ID>.json`: `act` (pense, eclaire, code,
  commande, test, web, medite, fini), `coups`, `err`, `errT`, `errTache`, `subs`, `tache`,
  `essai {ok, t}`, `commitT`, `pushT`, `t`.

## Watch out

- **Real files, not symlinks:** Herdr loads images and hot-reloads mods only from real paths in
  its home (`install.sh` copies).
- **Images take a few seconds** to appear after switching to the layout (up to a minute right
  after a reinstall, which invalidates them all): the map shows labels on an empty ground meanwhile.
- **Redraws:** heroes and villagers move with native transitions to the end of their current
  leg (always declared, 16 ms when standing); the 100 ms data timer redraws only when an
  on-screen frame, a leg or a step changes. Animating every frame of every hero on every tick
  costs far more.
- **Two-frame swaps** (flames, crows, the eagle, the dummy, creature poses) are two clamped
  opacity loops in step (`-6 → 7` and `7 → -6`, linear).
- **Gesture sides:** WoC's action loops are front-facing and strike one side; the elf ranger
  aims left. Put targets and foes on that side.
- **No pickaxe or hoe animation exists:** each hero plays its class's action loop at the right
  place, with particles; trades are chosen so the gesture fits.
- **`setShared` from render** only when the value changes (`tdm.view`), positions at most once
  a second (`tdm.pos`), or every mod redraws in a loop.
- **A mod reload stops its tasks:** camera commands right after an install may be missed.
- **Limits:** 24 named heroes (then numbered); 9 seats per fire, then offsets.

## Done when

- `herdr-app check mods/terre-du-milieu` passes.
- With the demo layout, the map shows: Gandalf at the palantír, Aragorn shooting right at a
  target, Legolas fighting on his left, Gimli mining at Erebor, hobbits in the fields with
  "· · ·", Boromir against a cave troll, Merry at the dummy, Pippin sitting by the fire,
  Galadriel meditating, Elrond under a "?" at Rivendell, Arwen blocked with a Nazgûl beside
  her, a chronicle filling up, an eagle flying east every 30 s.
- A real Claude Code agent with the hook walks to its trade's place when it runs commands and
  to the battlefield when it edits, and back to the fire when it goes idle, without crossing a
  building.
- Clicking a hero focuses its terminal; the minimap moves the view; `ctrl-alt-3` shows Minas
  Tirith.
- With `"nuit": true` on the map block, windows are lit and the guards carry lanterns.
