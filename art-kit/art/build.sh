#!/usr/bin/env bash
# Rebuild every asset and copy the game-ready files into ../assets
# Requires: python3, Pillow, numpy, ffmpeg
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONHASHSEED=0   # rock grain in the golem depends on hash()

(cd golem  && python3 sprite.py)
(cd spider && python3 spider.py)
(cd map    && python3 map.py)
(cd dark   && python3 dark.py)
(cd pixel  && python3 pix.py source/camp.jpg && python3 fit.py)
(cd hero   && python3 anim.py)
(cd live   && python3 live.py)

A=../assets
mkdir -p $A/characters $A/maps $A/fx
for n in golem spider; do cp pixel/${n}_sheet.png pixel/${n}_noshadow.png pixel/${n}_shadow.png pixel/${n}_sheet.json $A/characters/; done
cp hero/hero_sheet.png hero/hero_noshadow.png hero/hero_shadow.png hero/hero_sheet.json $A/characters/
cp pixel/camp_hd.png $A/maps/
cp map/map_base.png map/map_canopy.png map/map_collision.json $A/maps/
cp dark/location_base.png dark/location_canopy.png dark/location_collision.json $A/maps/
cp live/torch_top.png live/torch_bottom.png live/campfire.png live/bird.png live/camp_fx.json $A/fx/
