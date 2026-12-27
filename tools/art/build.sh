#!/usr/bin/env bash
# Renders the pilot art with Blender and writes the sheets to assets/pilot/. Takes about two hours.
# Sprites that are already in assets/pilot/world/ are kept; delete one to redraw it.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
work="${1:-$(mktemp -d)}"
mkdir -p "$work/people"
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
python3 "$root/tools/art/assemble.py" "$work" "$root/assets/pilot"
for zone in test_valley willowbrook old_forest root_lair; do
	mkdir -p "$work/$zone/ground" "$work/$zone/props"
	# The sprites are shared by all zones, so they are rendered once.
	if [ "$zone" = test_valley ]; then
		blender --background --factory-startup --python-exit-code 1 --python "$root/tools/art/map.py" -- props "$work/$zone/props" >"$work/props.log" 2>&1
	fi
	blender --background --factory-startup --python-exit-code 1 --python "$root/tools/art/map.py" -- ground "$work/$zone/ground" "$zone" >"$work/ground_$zone.log" 2>&1
	python3 "$root/tools/art/assemble_map.py" "$work/$zone" "$root/assets/pilot" "$zone"
done
