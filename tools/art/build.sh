#!/usr/bin/env bash
# Renders the pilot art with Blender and writes the sheets to assets/pilot/. Takes a few minutes.
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
work="${1:-$(mktemp -d)}"
mkdir -p "$work/people" "$work/world"
render() {
	blender --background --factory-startup --python-exit-code 1 --python "$root/tools/art/render.py" -- "$1" "$2" >"$work/$1.log" 2>&1
}
pids=()
for what in hero wolf npc; do
	render "$what" "$work/people" & pids+=($!)
done
render world "$work/world" & pids+=($!)
for pid in "${pids[@]}"; do wait "$pid"; done
python3 "$root/tools/art/assemble.py" "$work" "$root/assets/pilot"
