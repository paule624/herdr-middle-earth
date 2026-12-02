#!/bin/sh
# Type-checks the mod (plain JavaScript with JSDoc) against the API of the Herdr installed here:
# the gpui-kit.d.ts that Herdr writes into the installed mod's folder (it also declares "herdr").
# No build: Herdr runs the .js files as they are; this only reads them. Then checks the mod's layers
# and the length of every file of code (tools/frontieres.mjs).
#
#   tools/check.sh      (needs node; fetches typescript with npx the first time)
set -eu

REPO=$(cd "$(dirname "$0")/.." && pwd)
HOME_H=${HERDR_APP_HOME:-"$HOME/.config/herdr-app"}
TYPES="$HOME_H/mods/middle-earth/gpui-kit.d.ts"
if [ ! -f "$TYPES" ]; then
  echo "No $TYPES: install the mod (./install.sh) and run 'herdr-app check $HOME_H/mods/middle-earth' once." >&2
  exit 1
fi

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
# the same options Herdr's own jsconfig.json gives a mod (strictNullChecks off: a view sets its
# state in init, which TypeScript cannot see as definite assignment)
cat > "$TMP/tsconfig.json" <<EOF
{
  "compilerOptions": {
    "target": "ES2022", "module": "ES2022", "moduleResolution": "bundler", "lib": ["ES2022"],
    "allowJs": true, "checkJs": true, "strict": true, "strictNullChecks": false, "noEmit": true,
    "noImplicitAny": false, "skipLibCheck": true
  },
  "files": ["$TYPES"],
  "include": ["$REPO/mods/middle-earth/**/*.js"]
}
EOF
npx -y -p typescript@5 tsc -p "$TMP/tsconfig.json" --pretty
echo "Types OK"
node "$REPO/tools/frontieres.mjs"
