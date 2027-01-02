#!/usr/bin/env bash
# Draws all the art in assets/topdown and writes data/zones. Needs Python with Pillow.
set -euo pipefail
cd "$(dirname "$0")"
python3 hero.py
python3 characters.py
python3 golem_model.py
python3 boar_model.py
python3 spider_model.py
python3 mushroom_model.py
python3 thornhart_model.py
python3 autumn.py
python3 winter.py
python3 sun.py
python3 ash.py
python3 nature.py
python3 zone_plan.py
