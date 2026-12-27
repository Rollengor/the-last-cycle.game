#!/usr/bin/env bash
# Exports the game's pack and checks that it behaves like the project: same data, working dialogue.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
timeout 90 godot --headless --path "$root" --export-pack "Android debug" "$work/game.pck" >"$work/export.log" 2>&1 \
	|| { cat "$work/export.log"; exit 1; }
timeout 60 godot --headless --path "$root" -s "$root/tools/dump_data.gd" 2>/dev/null | grep "^res://" >"$work/project.txt"
cd "$work"
timeout 60 godot --headless --main-pack game.pck -s "$root/tools/dump_data.gd" 2>/dev/null | grep "^res://" >pack.txt
diff project.txt pack.txt >data.diff || { echo "Exported data differs from the project:"; cut -c1-200 data.diff; exit 1; }
echo "data: $(wc -l <pack.txt) resources identical"
timeout 60 godot --headless --main-pack game.pck -s "$root/tools/check_dialogue.gd" 2>&1 | tee dialogue.log | grep -E "FAIL|SCRIPT ERROR|problems" || true
grep -q "dialogue problems: 0" dialogue.log && ! grep -q "SCRIPT ERROR" dialogue.log
