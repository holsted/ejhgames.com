#!/bin/sh
# Rebuild the browser version of each game and copy it into this site.
# The games live next to this folder: ../runny-runny and ../runny-runny-2.
# Only main.py and assets/ are packed, so scores and save files stay private.
#   tools/build_games.sh                 build every game
#   tools/build_games.sh runny-runny-2   build just one
set -e
site="$(cd "$(dirname "$0")/.." && pwd)"
games="${*:-runny-runny runny-runny-2}"
for game in $games; do
  src="$site/../$game"
  stage="$site/build/$game"
  rm -rf "$stage"
  mkdir -p "$stage"
  cp "$src/main.py" "$stage/"
  if [ -d "$src/assets" ]; then cp -R "$src/assets" "$stage/"; fi
  find "$stage" -name .DS_Store -delete
  "$src/venv/bin/python" -m pygbag --build --ume_block 0 --title "$game" \
    --template "$site/tools/web_template.tmpl" "$stage"
  mkdir -p "$site/$game/play"
  cp "$stage/build/web/index.html" "$stage/build/web/$game.tar.gz" "$site/$game/play/"
  cp "$site/favicon.png" "$site/$game/play/favicon.png"
done
