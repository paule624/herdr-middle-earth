# Middle-earth

A Middle-earth layout: a pixel-art map fills the top of the window, the terminal sits below it,
and every coding agent is a member of the Fellowship who walks the road to where its work is
done, fights orcs while it edits code, mines, shoots at targets, gazes into the palantír or
works the fields, rests by a camp fire when idle, and calls for help (with a Nazgûl circling)
when blocked. A parchment column on the left holds the realms and quests and the chosen hero's
card; a minimap sits in the map's bottom right corner.

![Middle-earth](preview.png)

## What you see

- **Top bar (54 px, drags the window, traffic lights at 18,26):** dark leather `#22170f` with
  a gold rule (`#8a6334` then `#d9a441`, 2 px). Left: a plain gold ring in pixel art with a warm glow (`art/anneau.png`, no inscription), "TERRE DU MILIEU" in
  Cinzel Decorative 19 px `#f2c25a` over "CHRONIQUES DE LA COMMUNAUTÉ" in Cinzel 10 px. Centre:
  a pill with each hero's portrait (27 px) and a status jewel, "LA COMMUNAUTÉ" and
  "n / m en route". When a hero is blocked, a pulsing red pill "Arwen appelle à l'aide !".
  Right: sun or moon and the clock (Cinzel 18 px).
- **Left column (268 px):** a parchment panel `#ecdcb4` framed in leather and gold.
  "Royaumes": one card per space with a cloth banner (colour and gold charge from a hash of its
  name), "I · NAME", "n quêtes · m héros", then its tabs as quests (status jewel, name, or the
  agent's terminal title when the tab is unnamed, and the portraits of the heroes on it).
  Buttons "+ Quête" and "+ Royaume". Below (496 px): "Héros choisi". In the map's bottom right corner, the minimap (gold squares for places,
  coloured dots for heroes, a gold frame for the view). "Héros choisi": the focused agent's portrait (81 px, hobbits
  60), name in Cinzel Decorative, epithet ("le Gris"), race and class, program, status,
  "Activité : …", the trades to pin (or "Auto"), its quest, with "Héros", "Talents" and "Suivant »".
  "Talents" turns the card into the hero's paths: per branch a line of three medallions, gold once gained.
- **Map (top right, takes the rest):** a world of 3000 × 640 px in pixel art (one art pixel =
  3 px). West to east: the Shire's hedged fields, Bag End (a round green door in a hill) where
  the road starts, a barn, a well, two market stalls and a signpost; Lake Evendim; the
  Barrow-downs (a mound with standing stones and a mine mouth); the Prancing Pony; the Old Forest;
  the Brandywine and its wooden bridge; Rivendell (an elven house by a waterfall) and its gardens;
  the Misty Mountains with the Doors of Durin; Fangorn and a pond; Isengard (Orthanc, black and
  horned); the dry plains of Rohan with Edoras (Meduseld, the golden hall) and its farms; Erebor
  (a forge gate in the mountain) and its mine; Minas Tirith (seven white tiers and the White
  Tower) at the road's end. Every place is front-facing pixel art, like the heroes. Three camp fires (the Shire, Rivendell, Rohan).
  Place names on small leather plaques (Cinzel 12 px), under the heroes. Frame: 3 px leather
  `#33241a` and a 1 px gold rule. Hint top right: "✥ Glisser pour voyager". Chronicle bottom
  left: the last four events, newest first, fading.
- **Terminal (400 px, under the map):** the active tab's panes on `#22170f`, 1 px `#5a4128`
  borders, 2 px `#e2ae4a` focus, each with a 30 px leather header: the hero's portrait, "Gandalf
  le Gris", "· Claude Code", a status pill, folder and branch, and four small buttons (split
  right, split down, zoom, close).
- **Theme `Middle-earth`:** walnut background `#17120d`, parchment text `#ecdfc4`, gold cursor
  `#e2ae4a`, earthy ANSI colours. It is a file of its own, which the layout names: copy
  `themes/Middle-earth.json` to `~/.config/herdr-app/themes/` too (`./install.sh` does).

## How it behaves

- **Who is who:** agents get the roster in order of appearance (Gandalf, Aragorn, Legolas,
  Gimli, Frodo, Sam, Boromir, Merry, Pippin, Galadriel, Elrond, Arwen, Bilbo, Éowyn, Faramir,
  Théoden, Thorin, Saruman, Radagast, Éomer, Haldir, Balin, Glorfindel, Celeborn; a 25th is
  "Gandalf II"). The assignment is kept in shared state `tdm.roster` while the terminal lives.
  Each has its own 24 x 24 chibi figure (`art/compagnie/<id>/`, shown at 72 px), its gear
  (staff, sword, bow, axe, elven light, spade, quill), its trade and a home region (1
  Shire/Bree, 2 Rivendell/Isengard, 3 Rohan/Erebor/Gondor); hobbits are shorter.
- **Status (Herdr):** idle → walks to its region's fire and sits (`rest`), "z" rising; done →
  walks to its region's hall (the Prancing Pony, Rivendell, Minas Tirith), gold ring and "?";
  blocked → halts where it stands, pulsing red ring, "!" bobbing, a bubble alternating "À
  l'aide !" / "Vous ne passerez pas !"; after 2 minutes blocked a Nazgûl (the wraith sprite,
  faced towards the hero) circles it and the chronicle says so.
- **Working, with the hook:** the scene follows the activity file. Editing → battle at the
  region's battlefield: foe beside the hero on the side its gesture strikes (the elf archer
  aims left, everyone else right), name plate and blow pips over it; each successful edit
  is a blow on it (commands play the gesture but do not hurt it), 4 fell it (fade and dust; felled while the hero is still on its way, it falls once the hero is there), 3 failed tools in a task bring a cave troll (8
  blows); a failed tool flashes "Aïe !". Commands and thinking → the hero's trade: warriors and
  artificers mine (sparks and chips), rangers and rogues shoot at a target (arrows or knives
  flying), mages and priests gaze into the palantír (a dark globe with violet fire), hobbits
  work the fields (clods and straw); "· · ·" while thinking. Reading → a forest edge, idle,
  crows circling. Web → the palantír. Tests → a training dummy appears beside it (falls if they
  pass, "Tests réussis !" / "Tests en échec"; the hero stands still for the 5 s of the verdict). Compacting → sits, runes orbit, a crystal
  pulses. Commit → a sealed scroll and "Scellé !". Push → a great eagle flies off east,
  "Message envoyé !". One will-o'-the-wisp per running subagent.
- **Working, no hook (other agents):** walks its region's road, a new stretch every ~40 s.
- **Walking:** routes go onto the road, along it and off it, around buildings and lakes (the
  lower part of each place's sprite, and the lakes, as boxes; a walker keeps half a hero's width
  from a house's side walls and a few steps from its door, 12 px from its back and from the
  water, by the shortest way from corner to corner, and takes the low side of the road where it
  runs along the foot of a house, so that no hero is drawn over a wall it passes), at each hero's sprite speed (hobbits 70 %). A scene changes only after it has
  been asked for 6 s and held 15 s, or 12 s and 35 s when it means walking elsewhere;
  meditation, tests and the end of work switch at once.
- **Camera:** starts on the focused hero, follows focus changes, minimap clicks, drags on the minimap (its frame follows the pointer)
  and drags on the map (both axes); `ctrl-alt-1/2/3` (commands `middle-earth.west`,
  `.centre`, `.est`) jump to the regions.
- **Chronicle:** joins, quests set out, quests done, calls for aid, foes felled, commits,
  pushes, Nazgûl; 40 kept in the mod's localStorage.
- **Clicks:** a hero, a portrait or a "!" pill focuses its terminal; a realm or quest selects
  it; "Héros" opens the choice of its character, "Talents" its paths, "Suivant »" goes to the next agent. In the demo, clicks do nothing (its heroes have no terminal).
- **Portraits** everywhere are the head and shoulders of the hero's own figure (`still.png`),
  so the bar, the realms, the card and the pane header always show the hero of the map.
- **Poses:** walking `walk-a`/`walk-b` at 4 fps (mirrored when going left), working at its
  place `work-a`/`work-b` at 2.6 fps, resting or meditating `idle-a`/`idle-b` (eyes closed, a
  pipe for Gandalf and Bilbo), `blocked` (arms up, mouth open), `done` (gear raised, a smile).
- **Day and night:** night from 20:00 to 07:00: a blue wash over the ground, night sprites (`-n`) for heroes and
  places, whose windows and forge stay lit, brighter fire glows, guards' lanterns.

## Built from

- **Layout `layouts/Middle-earth.json`:** column [`fronton` block 54 px, row `royaume`
  (padding 6, gap 6) [column `gauche` 268 px [`registre` weight 1, `commande` 430 px], column
  `droite` [`carte` weight 1, `main` 400 px: `{ "tab": "active" }` with a pane header mod]]].
  Every block is mod `middle-earth` with `props.role`: `fronton`, `registre`, `commande`,
  `carte`, `pane`; the demo adds `terminal` and `"demo": true`.
- **Mod `mods/middle-earth/`,** in layers (`node tools/frontieres.mjs` checks what each imports):
  `main.js` gives each block its source (Herdr or the demo) and its role.
  `core/`, the rules, no Herdr nor GPUI (Node runs them as they are): `ports.js` (what they need
  from outside: a source of agents, the shared settings), `heros.js` (the roster, who an agent is),
  `quete.js` (experience, levels and masteries, credited from the hook's ledger), `metiers.js`
  (trades, gestures, aptitudes, pace), `activite.js` (anti-zapping, scenes, blows, foes, falls,
  master strokes), `aides.js` (a companion for each subagent a hero sent), `monde.js` (regions and their places, the buildings, road routing around
  obstacles, walking legs), `hash.js`.
  `adapters/`: `herdr.js`, the only module that imports `herdr` (`host` for the views; `herdr`, the
  real terminals and what the hook writes), and `demo.js` (the invented Fellowship, realms, levels and
  session: the same source, which credits, saves and runs nothing).
  `ui/`, the views: `kit.js` (palette, portraits, banners, buttons), `i18n.js`, `fronton.js`,
  `registre.js`, `commande.js`, `pane.js`, `terminal.js` (the demo's), `carte.js` (camera, goals,
  poses, frame timer), `figure.js` (a hero, its name plate, the Nazgûl), `effets.js` (the effects of
  a hero's work), `creatures.js` (the foe and the dummy), `chronique.js`, `minicarte.js`, `vie.js`
  (villagers and animals), `geste.js` (a gesture played frame by frame).
  `data/`, what the tools write: `compagnie-data.js`, `bestiaire-data.js`, `gestes-data.js`,
  `terre-data.js`, `village-data.js`. And `KEYS.json`.
- **Herdr API,** called from `adapters/herdr.js` only: `agents()`, `spaces()`, `panes()`, `props()`, `shared`/`setShared`,
  `nextCommand()`, `readTextFile`, `home()`, `exec` (once, `sh`, for the language),
  `window()`, `settings().zoom`, `run("agent.focus" | "agent.next" | "space.select" |
  "tab.select" | "tab.new" | "space.new" | "pane.*")`.
- **Art:** the Fellowship by `tools/compagnie.py` (a body per people, and a build of its own where
  it tells one from another: `girth` for a stout Sam or a slim Legolas, `tall` for Pippin, the
  smallest), its gestures frame by frame by `tools/gestes.py`, each gesture one strip of its frames
  side by side (a few hundred files rather than thousands; `tools/pngio.py` saves the pixel art with a
  palette) (played by `ui/geste.js`, a small view per hero, so the map is not redrawn for them), and one master
  stroke per kind of gear, learnt at level 3 and played every sixth blow of a task: its frames ride
  in the hero's gesture view, so they are loaded before they are wanted; the tool also notes where
  the gear's point is on each frame, and `ui/geste.js` hangs a ranked hero's light there, with fading
  copies on the points before it, at no cost in frames; foes (orc, Uruk-hai, goblin, warg, wraith,
  cave troll), the dummy, villagers, animals and effects by `tools/bestiaire.py`; the ground by
  `tools/terre.py`; the places by `tools/village.py`; banners and ornaments by `tools/gen.py`; the
  eagle by `tools/aigle.py`; the ring by `tools/anneau.py`; the animated title card `banner.gif` (and its still `banner.png`) by `tools/apercu.py`, encoded by `tools/gifio.py`. Fonts Cinzel, Cinzel Decorative, Alegreya Sans (OFL).
- **Hook:** `integrations/claude-code/middle-earth-activity.py` writes
  `~/.local/state/middle-earth/<HC_TERMINAL_ID>.json` (and `<HC_TERMINAL_ID>~<agent id>.json` for each running
  subagent, its companion's on the map, with the same fields for its own work): `act` (pense, eclaire, code,
  commande, test, web, medite, fini), `coups`, `err`, `errT`, `errTache`, `subs` (and `agents`, each
  subagent by id, so a background one outlives its parent's turn; `repos`, that turn over), `tache`,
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
- **Gesture sides:** every figure faces the viewer and strikes to the right: targets and foes
  stand on its right (an archer's target farther away). Creature files face left, "-g" right.
- **A hero's own trade follows its gear** (axes mine, swords and bows drill at a target, staves
  and elven light gaze into the palantír, the spade works the fields), and `tools/gestes.py`
  also draws every hero with the pick and the spade: the trade then turns with the task's
  number, or stays the one pinned to the character (`core/metiers.js`). The fields have a second
  gesture, the harvest, and so has the forest's edge, splitting logs (`<scene>2` in
  `data/gestes-data.js`): `gestureOf` gives one then the other, each time the hero's work brings it
  back there. A people's aptitude is the
  pace of the gesture, and so are the first and third talents of a branch (`paceOf`); the
  second is drawn beside the hero at its trade (`ui/effets.js`). A master stroke waits for a gesture with nothing drawn beside the hero
  (the rock, the heap, the basket), which would vanish with it.
- **`setShared` from render** only when the value changes (`tdm.view`), positions at most once
  a second (`tdm.pos`), or every mod redraws in a loop.
- **A mod reload stops its tasks:** camera commands right after an install may be missed.
- **Limits:** 24 named heroes (then numbered); 9 seats per fire, then offsets.

## Done when

- `herdr-app check mods/middle-earth` passes, and so do `tools/check.sh` (types, layers, 400 lines
  at most per file of code) and the tests.
- A change meant to change nothing on screen leaves `node tools/rendu.mjs` printing the same.
- With the demo layout, the map shows: Gandalf at the palantír, Aragorn shooting right at a
  target, Legolas fighting on his left (Faramir reading at the forest's edge and Balin at the mine for his two subagents, a
  line in the chronicle when a real one comes and goes), Gimli mining at Erebor, Sam at the harvest in his fields with
  "· · ·", Bilbo splitting logs at the forest's edge, Boromir against a cave troll, Merry at the dummy, Pippin sitting by the fire,
  Galadriel meditating, Elrond under a "?" at Rivendell, Arwen blocked with a Nazgûl beside
  her, a chronicle filling up, an eagle flying east every 30 s.
- A real Claude Code agent with the hook walks to its trade's place when it runs commands and
  to the battlefield when it edits, and back to the fire when it goes idle, without crossing a
  building.
- Clicking a hero focuses its terminal; the minimap moves the view; `ctrl-alt-3` shows Minas
  Tirith.
- With `"nuit": true` on the map block, windows are lit and the guards carry lanterns.
