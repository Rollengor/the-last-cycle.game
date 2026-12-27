#!/usr/bin/env bash
# Renders the pilot art with Blender and writes the sheets to assets/pilot/. Takes about an hour.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
work="${1:-$(mktemp -d)}"
mkdir -p "$work/people" "$work/ground" "$work/props"
render() {
	blender --background --factory-startup --python-exit-code 1 --python "$root/tools/art/characters.py" -- "$1" "$2" >"$work/$1.log" 2>&1
}
pids=()
for what in hero wolf npc; do
	render "$what" "$work/people" & pids+=($!)
done
for what in mushroom spider golem thornhart; do
	blender --background --factory-startup --python-exit-code 1 --python "$root/tools/art/monsters.py" -- "$what" "$work/people" >"$work/$what.log" 2>&1 & pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done
python3 "$root/tools/art/zone_plan.py" >/dev/null
for what in props ground; do
	blender --background --factory-startup --python-exit-code 1 --python "$root/tools/art/map.py" -- "$what" "$work/$what" >"$work/$what.log" 2>&1
done
python3 "$root/tools/art/assemble.py" "$work" "$root/assets/pilot"
python3 "$root/tools/art/assemble_map.py" "$work" "$root/assets/pilot"
