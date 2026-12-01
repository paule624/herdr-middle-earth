#!/bin/sh
# Install (or update) Middle-earth into the Herdr app's home.
#
#   ./install.sh            copy the layout, its theme and its mod; merge the camera keys
#   ./install.sh --hook     also install the Claude Code activity hook (asks before touching
#                           ~/.claude/settings.json, and keeps a backup)
#   ./install.sh --demo     also install the demo layout (an invented Fellowship, for screenshots)
#
# Herdr loads images and hot-reloads mods only from real files inside its home: this copies files,
# it never links them. Run it again after a `git pull`. HERDR_APP_HOME picks another Herdr home.
set -eu

REPO=$(cd "$(dirname "$0")" && pwd)
DEST=${HERDR_APP_HOME:-"$HOME/.config/herdr-app"}
HOOK=0
DEMO=0
for a in "$@"; do
  case "$a" in
    --hook) HOOK=1 ;;
    --demo) DEMO=1 ;;
    *) echo "unknown option: $a" >&2; exit 2 ;;
  esac
done

[ -d "$DEST" ] || { echo "Herdr home not found: $DEST (start the Herdr app once first)" >&2; exit 1; }
mkdir -p "$DEST/mods" "$DEST/layouts" "$DEST/themes"

# gpui-kit.d.ts and jsconfig.json are written by Herdr into the installed mod (the types tools/check.sh uses)
rsync -a --delete --exclude .DS_Store --exclude gpui-kit.d.ts --exclude jsconfig.json "$REPO/mods/middle-earth/" "$DEST/mods/middle-earth/"
cp "$REPO/layouts/Middle-earth.json" "$REPO/layouts/Middle-earth.png" "$DEST/layouts/"
cp "$REPO/themes/Middle-earth.json" "$DEST/themes/"
[ "$DEMO" = 1 ] && cp "$REPO/tools/Middle-earth-demo.json" "$DEST/layouts/"

# the camera keys (ctrl-alt-1/2/3), only in this layout; a key you already use is left alone
python3 - "$DEST/keys.json" "$REPO/mods/middle-earth/KEYS.json" <<'EOF'
import json, os, sys
dest, add = sys.argv[1], json.load(open(sys.argv[2]))
keys = json.load(open(dest)) if os.path.exists(dest) else {}
for section, binds in add.items():
    cur = keys.setdefault(section, {})
    for k, cmd in binds.items():
        if k in cur and cur[k] != cmd:
            print(f"  kept your {k} in {section} ({cur[k]})")
        else:
            cur[k] = cmd
json.dump(keys, open(dest, "w"), indent=2, ensure_ascii=False)
open(dest, "a").write("\n")
EOF
echo "Middle-earth installed in $DEST"

# a hook installed earlier follows the layout: it is this project's own file, already agreed to
INSTALLED_HOOK="$HOME/.claude/hooks/middle-earth-activity.py"
if [ "$HOOK" = 0 ] && [ -f "$INSTALLED_HOOK" ] && ! cmp -s "$REPO/integrations/claude-code/middle-earth-activity.py" "$INSTALLED_HOOK"; then
  cp "$REPO/integrations/claude-code/middle-earth-activity.py" "$INSTALLED_HOOK"
  echo "Activity hook updated ($INSTALLED_HOOK)"
fi

if [ "$HOOK" = 1 ]; then
  echo
  echo "The activity hook tells the map what each Claude Code agent is doing (reading, editing,"
  echo "running commands, testing...). It writes ~/.local/state/middle-earth/<terminal>.json,"
  echo "answers Claude Code at once (async) and does nothing outside Herdr."
  echo "It will be copied to ~/.claude/hooks/middle-earth-activity.py and registered in ~/.claude/settings.json"
  echo "for 10 events, next to your own hooks (a backup is kept)."
  printf "Go ahead? [y/N] "
  read -r ok
  case "$ok" in
    y|Y|yes|o|O|oui) ;;
    *) echo "Hook not installed."; exit 0 ;;
  esac
  mkdir -p "$HOME/.claude/hooks"
  cp "$REPO/integrations/claude-code/middle-earth-activity.py" "$HOME/.claude/hooks/middle-earth-activity.py"
  SETTINGS="$HOME/.claude/settings.json"
  [ -f "$SETTINGS" ] && cp "$SETTINGS" "$SETTINGS.before-middle-earth.bak"
  python3 - "$SETTINGS" <<'EOF'
import json, os, sys
p = sys.argv[1]
d = json.load(open(p)) if os.path.exists(p) else {}
cmd = 'python3 "$HOME/.claude/hooks/middle-earth-activity.py" 2>/dev/null || true'
hooks = d.setdefault("hooks", {})
for ev in ["UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure", "PreCompact",
           "SubagentStart", "SubagentStop", "Stop", "SessionStart", "SessionEnd"]:
    lst = hooks.setdefault(ev, [])
    if not any(h.get("command") == cmd for m in lst for h in m.get("hooks", [])):
        lst.append({"hooks": [{"type": "command", "command": cmd, "timeout": 5}]})
json.dump(d, open(p, "w"), indent=2, ensure_ascii=False)
open(p, "a").write("\n")
EOF
  echo "Hook installed. New Claude Code sessions will use it."
fi
