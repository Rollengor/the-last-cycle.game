#!/usr/bin/env bash
# Regenerates assets/placeholders. Runs in an empty project, because the game cannot load without these files.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/tools"
cp "$root/tools/make_placeholders.gd" "$work/tools/"
printf 'config_version=5\n[application]\nconfig/name="placeholders"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n' > "$work/project.godot"
godot --path "$work" -s tools/make_placeholders.gd
cp -r "$work/assets/placeholders" "$root/assets/"
