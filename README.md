# Terre du Milieu: a Middle-earth layout for Herdr

Your coding agents become the Fellowship. A pixel-art map of Middle-earth fills the top of the
[Herdr](https://herdr.dev) window, your terminal sits below it, and every agent is a hero who
walks the road to where its work is done.

![Terre du Milieu](preview.png)

- **Every agent is a member of the Fellowship**, in the order agents appear: Gandalf the Grey,
  Aragorn, Legolas, Gimli, Frodo, Sam, Boromir, Merry, Pippin, then Galadriel, Elrond, Arwen,
  Bilbo, Éowyn, Faramir, Théoden, Thorin, Saruman, Radagast… A name stays with its terminal.
  Hobbits are drawn smaller.
- **Heroes really work in the world** (with the Claude Code hook). Editing code is a battle with
  orcs, Uruk-hai, goblins, wargs or wraiths: every successful edit is a blow, four blows fell
  a foe, and three failed tools bring a cave troll. Running commands or thinking is each hero's
  trade, chosen so its gesture fits: dwarves and warriors mine (the Barrow-downs, the Doors of
  Durin, Erebor), archers shoot at targets, wizards gaze into the palantír, hobbits and priests
  work the fields. Reading code is scouting a forest under circling crows; tests are a training
  dummy that falls when they pass; a commit seals a scroll; a push sends a great eagle east;
  every subagent is a will-o'-the-wisp.
- **They walk.** Each hero lives in its region (the Shire and Bree; Rivendell, Moria and
  Isengard; Rohan, Erebor and Gondor), walks at its own pace along the road and around
  buildings and lakes, and never zaps from scene to scene. Idle, it walks back to the camp fire
  and sits down; done, it waits at its region's hall under a gold "?"; blocked, it halts on the
  spot, shouts "You shall not pass!", and after two minutes a Nazgûl starts circling it.
- **A chronicle** tells what happened: "Gimli felled an Uruk-hai", "A great eagle carries
  Éowyn's message away", "A Nazgûl circles Arwen… still waiting for an answer."
- **The world lives on its own**: hens, a farmer and a peasant in the Shire, a merchant at his
  stall, a cat on the Prancing Pony's step, a stag by the Old Forest, fish leaping in the
  Brandywine, a crow on Isengard, guards with lanterns at night, smoking chimneys, a glowing
  forge. Day and night follow your clock.
- **On the left**: the realms (your spaces) with heraldic banners and their quests (tabs); a
  minimap (click to travel); an Animations switch; the chosen hero's card with what it is doing.
- French or English, from your system language.

## Install

Ask your agent in Herdr:

> Read ~/.config/herdr-app/AGENTS.md, then add this layout: https://github.com/paul-emile-robert/herdr-terre-du-milieu

or by hand:

```sh
git clone https://github.com/paul-emile-robert/herdr-terre-du-milieu
cd herdr-terre-du-milieu
./install.sh --hook        # the layout, its theme and mod, the camera keys, and the activity hook
herdr-app do layout.switch '{"name":"Terre-du-Milieu"}'
```

`ctrl-shift-l` switches layouts. In this layout, `ctrl-alt-1` / `2` / `3` move the map to the
Shire, Rivendell, or Rohan and Gondor. Drag the map to travel; it follows the hero whose
terminal you focus. Run `./install.sh` again after a `git pull`; `./uninstall.sh` removes
everything, hook included.

### The activity hook (Claude Code)

Without it, heroes still walk, rest, wait and call for help from Herdr's agent status, and walk
their region's road while they work. With it, they do the scenes above. `./install.sh --hook`
copies `integrations/claude-code/tdm-activity.py` to `~/.claude/hooks/` and registers it in
`~/.claude/settings.json` (it asks first and keeps a backup) for `UserPromptSubmit`,
`PreToolUse`, `PostToolUse`, `PostToolUseFailure`, `PreCompact`, `SubagentStart`,
`SubagentStop`, `Stop`, `SessionStart` and `SessionEnd`. It writes
`~/.local/state/terre-du-milieu/<terminal>.json`, answers `{"async": true}` at once so it never
slows Claude down, and does nothing outside Herdr. Other agents (Codex, …) only walk the road.

## What it reads and runs

- The activity files above, if the hook is installed.
- Once per start, `sh` to read your system language (`TL_LANG=fr|en` forces one).
- No network calls.

## The demo

`./install.sh --demo` adds `Terre-du-Milieu-demo`: an invented Fellowship in every scene,
invented realms and quests, and an invented Claude Code session in place of your terminal.
The preview was taken with it, so it shows no one's work. `"nuit": true` on the map block
forces the night.

## Rebuilding the art

`tools/terre.py` paints the ground (pure Python, no dependencies), `tools/gen.py` the banners
and ornaments, `tools/teintes.py` repaints the wizards (Gandalf's grey, Saruman's white,
Radagast's brown) from the elf mage sprite, `tools/aigle.py` draws the eagle and
`tools/anneau.py` the ring of the top bar.

## Development

The mod is plain JavaScript, which Herdr runs as it is (no build step). It is type-checked with
JSDoc against the API of the Herdr installed on your machine: `./install.sh`, then
`tools/check.sh` (needs Node; it fetches TypeScript with `npx` the first time). The types come
from the `gpui-kit.d.ts` that Herdr writes into the installed mod, so the check always matches
your Herdr version.

## Credits and licences

- Code, map and tools: MIT (see `LICENSE`).
- Heroes, creatures, village buildings, rings and markers: from
  [World of Codecraft](https://github.com/kevinpardo/world-of-codecraft) by Kevin Pardo, MIT
  (`mods/terre-du-milieu/LICENSE-world-of-codecraft.txt`). The activity hook is adapted from
  its `wocc-activity.py`.
- Fonts: Cinzel, Cinzel Decorative and Alegreya Sans, SIL Open Font License (`mods/terre-du-milieu/fonts/`).

Terre du Milieu is an unofficial fan project, free and non-commercial. It is not affiliated
with or endorsed by the Tolkien Estate, Middle-earth Enterprises, or any film studio. The names
of characters and places belong to their owners; no artwork, logo or footage from the books'
editions or the films is used.

---

## En français

Vos agents deviennent la Communauté de l'Anneau sur une carte de la Terre du Milieu en pixel
art : Gandalf lit le palantír, Gimli mine à Erebor, Legolas tire à l'arc, les hobbits
travaillent aux champs de la Comté, on combat des orques à chaque édition de code, un aigle
emporte chaque push, et un Nazgûl rôde autour de l'agent qui attend votre réponse depuis
trop longtemps. Installation : `./install.sh --hook`, puis `ctrl-shift-l` jusqu'à
« Terre-du-Milieu ». L'interface suit la langue du système.
