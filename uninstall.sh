#!/bin/sh
# Remove Terre du Milieu from Herdr, and its Claude Code hook if it was installed.
# Your other layouts, mods, keys and hooks are left as they are.
set -eu

DEST=${HERDR_APP_HOME:-"$HOME/.config/herdr-app"}
rm -rf "$DEST/mods/terre-du-milieu"
rm -f "$DEST/layouts/Terre-du-Milieu.json" "$DEST/layouts/Terre-du-Milieu.png" "$DEST/layouts/Terre-du-Milieu-demo.json" "$DEST/themes/Terre-du-Milieu.json"
[ -f "$DEST/keys.json" ] && python3 - "$DEST/keys.json" <<'EOF'
import json, sys
p = sys.argv[1]
d = json.load(open(p))
d.pop("layout:Terre-du-Milieu", None)
json.dump(d, open(p, "w"), indent=2, ensure_ascii=False)
open(p, "a").write("\n")
EOF

SETTINGS="$HOME/.claude/settings.json"
if [ -f "$SETTINGS" ]; then
  python3 - "$SETTINGS" <<'EOF'
import json, sys
p = sys.argv[1]
d = json.load(open(p))
for ev, lst in list(d.get("hooks", {}).items()):
    keep = []
    for m in lst:
        m["hooks"] = [h for h in m.get("hooks", []) if "tdm-activity.py" not in h.get("command", "")]
        if m["hooks"]:
            keep.append(m)
    d["hooks"][ev] = keep
    if not keep:
        del d["hooks"][ev]
json.dump(d, open(p, "w"), indent=2, ensure_ascii=False)
open(p, "a").write("\n")
EOF
fi
rm -f "$HOME/.claude/hooks/tdm-activity.py"
rm -rf "$HOME/.local/state/terre-du-milieu"
echo "Terre du Milieu removed."
