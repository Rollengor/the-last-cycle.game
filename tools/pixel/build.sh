#!/usr/bin/env bash
# Draws all the art in assets/topdown and writes data/zones. Needs Python with Pillow.
set -euo pipefail
cd "$(dirname "$0")"
python3 hero.py
python3 characters.py
python3 zone_plan.py
