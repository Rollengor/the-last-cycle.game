#!/usr/bin/env bash
# Redraws the top-down pixel art in assets/topdown/. Needs python3 with Pillow; takes a few seconds.
set -euo pipefail
cd "$(dirname "$0")"
python3 terrain.py
python3 characters.py
