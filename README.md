![Middle-earth: a Herdr layout for your coding agents](banner.gif)

# Middle-earth: a Herdr layout for your coding agents

Your coding agents become the Fellowship. A pixel-art map of Middle-earth fills the top of the
[Herdr](https://herdr.dev) window, your terminal sits below it, and every agent is a hero who
walks the road to where its work is done.

![Middle-earth](preview.png)

- **Every agent is a member of the Fellowship**, in the order agents appear: Gandalf the Grey,
  Aragorn, Legolas, Gimli, Frodo, Sam, Boromir, Merry, Pippin, then Galadriel, Elrond, Arwen,
  Bilbo, Éowyn, Faramir, Théoden, Thorin, Saruman, Radagast… A name stays with its terminal.
  Hobbits are drawn smaller.
- **Heroes really work in the world** (with the Claude Code hook). Editing code is a battle with
  orcs, Uruk-hai, goblins, wargs or wraiths: every successful edit is a blow, four blows fell
  a foe, and three failed tools bring a cave troll. Running commands or thinking is a trade:
  each hero starts with its own (axes mine at the Barrow-downs, the Doors of Durin or Erebor,
  swords and bows drill at a target, wizards gaze into the palantír, the spade works the
  fields) and takes up another with each new task, pick or spade in hand whatever it bears.
  In the fields it digs one time and harvests the next: a carrot pulled from the row and
  tossed in a basket.
  Reading code is scouting a forest under circling crows, or splitting logs at its edge, one
  task in two; tests are a training
  dummy that falls when they pass, and the hero lowers its arm while the verdict shows; a
  commit seals a scroll; a push sends a great eagle east;
  every subagent is a will-o'-the-wisp.
- **They walk.** Each hero lives in its region (the Shire and Bree; Rivendell, Moria and
  Isengard; Rohan, Erebor and Gondor), walks at its own pace along the road and around
  buildings and lakes, and never zaps from scene to scene. Idle, it walks back to the camp fire
  and sits down; done, it waits at its region's hall under a gold "?"; blocked, it halts on the
  spot, shouts "You shall not pass!", and after two minutes a Nazgûl starts circling it.
- **A chronicle** tells what happened: "Gimli felled an Uruk-hai", "A great eagle carries
  Éowyn's message away", "A Nazgûl circles Arwen… still waiting for an answer."
- **A quest that plays itself**: every member of the Fellowship gains experience from the real
  work of the agent playing it (1 for a successful edit or command, 5 for a task taken up, 8 for
  a passing test run, 15 for a commit, 25 for a push, 5 for a foe felled, one every four edits) and
  rises in level. The level stands by its name on the map, a chevron then a star mark its rank
  (Companion, Veteran at level 5, Champion at 10, Legend at 20), a ring glows at its feet, and
  a column of light greets each new level. The chosen hero's card shows its experience and its
  deeds, and says on hover what each one counts and earns. Nothing is clicked, nothing is lost,
  and it is saved between sessions. The hook counts the work whatever layout Herdr shows, also
  behind a wrapper such as `rtk git push`; the map credits it when it is next on screen.
- **Master strokes**: at level 3 a hero learns the stroke of its gear, which then plays by itself
  every sixth successful blow of a task: a crescent of light off the sword, three arrows one on
  the other, the axe splitting the ground, lightning called down by the staff, a fall of stars
  from the elven light, flowers springing up around Sam's spade, and Bilbo vanishing.
- **Trades and what each people is made for**: the chosen hero's card pins its trade (Hunt,
  Mine, Fields, Palantír) or leaves it to change with each task. A dwarf mines faster and digs
  slower, a hobbit the other way round, an elf shoots faster, a wizard reads the stone faster,
  a man drills a little faster: the gesture plays quicker or slower, and the card marks it
  with a plus or a minus.
- **Masteries and talents**: beside its level a hero grows a mastery in each branch of its work,
  Combat from its edits and each trade from the commands run while it plies it, faster where
  its people have the knack. A branch gives three talents, at mastery 3, 6 and 10: a quicker
  gesture, then something that shows (foes felled in three blows, nuggets of gold leaping from
  the rock, flowers where it digs, a flash of gold on the target, a second halo round the
  palantír), then a quicker gesture still. "Talents" in the card shows the paths; nothing is
  chosen there, each talent comes with practice, and the chronicle tells it.
- **Gear that shows its rank**: a Veteran's gear takes a pale light that rides its point through
  every gesture, the blade's tip, the axe's head, the bow's horn, the staff's gem; a Champion's
  turns to gold and leaves a trail, a Legend's burns brighter and trails longer. Each rank also
  brings the master stroke round sooner: every fifth blow, then every fourth, then every third.
- **Choose who is who**: click the chosen hero's portrait to give that agent another member of
  the Fellowship; the levels belong to the characters.
- **The world lives on its own**: hens, a farmer and a peasant in the Shire, a merchant at his
  stall, a cat on the Prancing Pony's step, a stag by the Old Forest, fish leaping in the
  Brandywine, a crow on Isengard, guards with lanterns at night, smoking chimneys, a glowing
  forge. Day and night follow your clock.
- **On the left**: the realms (your spaces) with heraldic banners and their quests (tabs); a
  chosen hero's card with what it is doing. In the map's bottom right corner, a minimap (click
  to travel, or drag its gold frame).
- French or English, from your system language.

## Install

Ask your agent in Herdr:

> Read ~/.config/herdr-app/AGENTS.md, then add this layout: https://github.com/paule624/herdr-middle-earth

or by hand:

```sh
git clone https://github.com/paule624/herdr-middle-earth
cd herdr-middle-earth
./install.sh --hook        # the layout, its theme and mod, the camera keys, and the activity hook
herdr-app do layout.switch '{"name":"Middle-earth"}'
```

`ctrl-shift-l` switches layouts. In this layout, `ctrl-alt-1` / `2` / `3` move the map to the
Shire, Rivendell, or Rohan and Gondor. Drag the map to travel; it follows the hero whose
terminal you focus. Run `./install.sh` again after a `git pull` (it also updates a hook you
installed earlier); `./uninstall.sh` removes everything, hook included.

### The activity hook (Claude Code)

Without it, heroes still walk, rest, wait and call for help from Herdr's agent status, and walk
their region's road while they work. With it, they do the scenes above. `./install.sh --hook`
copies `integrations/claude-code/middle-earth-activity.py` to `~/.claude/hooks/` and registers it in
`~/.claude/settings.json` (it asks first and keeps a backup) for `UserPromptSubmit`,
`PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PreCompact`, `SubagentStart`,
`SubagentStop`, `Stop`, `SessionStart` and `SessionEnd`. It writes
`~/.local/state/middle-earth/<terminal>.json`, answers `{"async": true}` at once so it never
slows Claude down, and does nothing outside Herdr. Other agents (Codex, …) only walk the road.

## What it reads and runs

- The activity files above, if the hook is installed.
- Once per start, `sh` to read your system language (`TL_LANG=fr|en` forces one).
- The quest's levels are kept in Herdr's own shared values (`tdm.quete`), nowhere else.
- No network calls.

## The demo

`./install.sh --demo` adds `Middle-earth-demo`: an invented Fellowship in every scene,
invented realms and quests, and an invented Claude Code session in place of your terminal.
The preview was taken with it, so it shows no one's work. `"nuit": true` on the map block
forces the night.

## Rebuilding the art

Everything is drawn by pure-Python scripts, no dependencies: `tools/compagnie.py` the
Fellowship (24 x 24 chibi figures built from parts: body, hair, beard, headgear, cloak, gear, each
with walk, work and rest frames, a blocked and a done pose), `tools/gestes.py` their gestures
animated frame by frame (the pick on a block of ore, sword cuts and parries, an archer's shot,
the axe, the staff and the elven light raised and bursting, digging, the harvest, logs split on a block, Bilbo at his book, a long look
from the forest's edge; each with its wind-up, smear, impact and sparks, and the foe or the
dummy answers frame for frame; it also holds the rig the title card poses its figures with), `tools/bestiaire.py` the foes,
villagers, animals and effects in the same style, `tools/village.py` the places (Bag End, the
Prancing Pony, Rivendell, Orthanc, Meduseld, the gate of Erebor, Minas Tirith and the Shire's barn,
well, stalls and signpost, front-facing like the heroes), `tools/terre.py` the ground, `tools/gen.py`
the banners and ornaments, `tools/aigle.py` the eagle, `tools/anneau.py` the ring of the top
bar and `tools/apercu.py` the animated title card at the top of this page (`banner.gif`, written frame by frame through `tools/gifio.py`, and a still `banner.png`). One art pixel is 3 logical px everywhere.

## Development

The mod is plain JavaScript, which Herdr runs as it is (no build step). It is type-checked with
JSDoc against the API of the Herdr installed on your machine: `./install.sh`, then
`tools/check.sh` (needs Node; it fetches TypeScript with `npx` the first time). The types come
from the `gpui-kit.d.ts` that Herdr writes into the installed mod, so the check always matches
your Herdr version.

The mod is in layers (`mods/middle-earth/`). `core/` holds the rules: the quest, what each hero
does, where it walks; it imports neither Herdr nor GPUI, so Node runs it as it is. `adapters/` says
where the agents come from: `herdr.js` is the only file that speaks to Herdr (the real terminals,
what the hook writes, the values every block shares), and `demo.js` is the invented Fellowship,
which gives the same things and credits nothing. `ui/` holds the views, `data/` what the tools
generate, and `main.js` gives each block its source and its role. `tools/check.sh` also runs
`node tools/frontieres.mjs`, which checks what each layer imports and that no file of code is over
400 lines.

`node tools/rendu.mjs` renders every role in Node, with Herdr and GPUI stood in for, in the demo
and with five invented terminals over a simulated minute, and prints what each one draws. Run it
before and after a change that should change nothing on screen: the two outputs are the same.

`herdr-app do middle-earth.levelup` plays the light of a new level on the focused hero, and
`herdr-app do middle-earth.skill` the master stroke of every hero at its work, to see them
without waiting (nothing is gained). `herdr-app do middle-earth.gear` shows the light of each
rank's gear in turn on every hero at its work, the fourth call giving them back their own.
`herdr-app do middle-earth.talents` lights every talent, on the map and in the card, and a
second call puts them out.

`python3 tools/test-hook.py` plays a session's events to the hook in a throwaway home and checks
every deed it counts; `node tools/test-quete.mjs` feeds a ledger to the quest and checks the
hero's sheet; `node tools/test-activite.mjs` plays a terminal's activity to the map and checks
that every foe felled is seen to fall; `node tools/test-monde.mjs` walks from every place to
every other and checks that nobody goes through a house or a lake, nor brushes a wall.

## Credits and licences

- Code, map and tools: MIT (see `LICENSE`).
- The Fellowship, the foes, the villagers, the animals, the effects, the places and the ground
  are this project's own pixel art, drawn by the scripts in `tools/`.
- The activity hook and parts of the mod's code are adapted from
  [World of Codecraft](https://github.com/kevinpardo/world-of-codecraft) by Kevin Pardo, MIT
  (`mods/middle-earth/LICENSE-world-of-codecraft.txt`).
- Fonts: Cinzel, Cinzel Decorative and Alegreya Sans, SIL Open Font License (`mods/middle-earth/fonts/`).

This layout is an unofficial fan project, free and non-commercial. It is not affiliated
with or endorsed by the Tolkien Estate, Middle-earth Enterprises, or any film studio. The names
of characters and places belong to their owners; no artwork, logo or footage from the books'
editions or the films is used.

---

## En français

Vos agents deviennent la Communauté de l'Anneau sur une carte de la Terre du Milieu en pixel
art : Gandalf lit le palantír, Gimli mine à Erebor, Legolas tire à l'arc, les hobbits
travaillent aux champs de la Comté, on combat des orques à chaque édition de code, un aigle
emporte chaque push, et un Nazgûl rôde autour de l'agent qui attend votre réponse depuis
trop longtemps. Chaque héros gagne de l'expérience avec le vrai travail de son agent et monte
de niveau, sans rien cliquer. Installation : `./install.sh --hook`, puis `ctrl-shift-l` jusqu'à
« Middle-earth ». L'interface suit la langue du système.
