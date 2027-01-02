# Placeholders

Nothing here is final. The world is seen from above in pixel art; `tools/pixel/build.sh` draws it.

## Art in `assets/topdown/`

| Files | What it is | State |
| --- | --- | --- |
| `zones/willowbrook.png`, `old_forest.png`, `root_lair.png` | The painted maps in `tools/pixel/source/`, pixelated. Collision traced by hand in `tools/pixel/zones/` | Under review |
| `zones/crimson_ford.png`, `crimson_fields.png`, `scarecrow_field.png` | The painted maps of Crimsonlands, traced the same way | Under review |
| `crow/`, `strawman/`, `pumpkin/`, `reaper/`, `wicker_bull/` | The enemies of Crimsonlands, drawn by `autumn.py` | Stand-ins; models at the end |
| `scarecrow_king/`, `king_post/` | The Scarecrow King and the song posts of his armour, drawn by `autumn.py` | Stand-ins; models at the end |
| `world/echo_veil`, `straw_shot`, `sprout*` | The remembered doorway, the King's thrown straw and the shoots of a healed field, drawn by `nature.py`; the floor under the farm roof by `painted.py` | Under review |
| `frost_wolf/`, `snow_spirit/`, `frozen_knight/`, `icicle_trap/`, `white_bear/`; `world/ice_shot` | The enemies of the Silverlands, drawn by `winter.py`; their drops reuse an older icon | Stand-ins; models at the end |
| `npc/ingrid`, `torvald`, `sigrun`, `eirik`, `liv`; `world/tablet`, `doll` | The people of Frosthaven and what they ask for; new gear and drops reuse older icons | Stand-ins |
| `ice_king/`; `world/frost_mark`; the ice walls and frozen floor | The boss of the Silverlands; walls and floor are drawn by code. | Stand-ins |
| `npc/marta`, `osric`, `hanna`, `pete`, `nell`; `world/note.png`, `ribbon.png` | The people of Crimson Ford, a verse of the melody, a ribbon | Stand-ins; their items reuse the older icons |
| `zones/frosthaven.png`, `frozen_lake.png`, `ice_ring.png` | The painted maps of the Silverlands, traced the same way; the open water and the crevasse drawn on by `painted.py` | Under review; empty for now |
| `zones/sunhaven.png`, `sun_gardens.png`, `sun_court.png` | The painted maps of Emeraldlands, traced the same way | Under review |
| `sand_panther/`, `sunflower/`, `bronze_scarab/`, `light_bearer/`, `golden_lion/` | The enemies of Emeraldlands, drawn by `sun.py`; their drops reuse an older icon | Stand-ins; models at the end |
| `npc/samira`, `idris`, `nura`, `yusuf`, `zaid`; `world/gear`, `star_glass` | The people of Sunhaven and what they ask for; new gear and drops reuse older icons | Stand-ins |
| `solar_colossus/`; `world/sun_crystal*`, `sun_bridge`, `sun_slab`, `rubble`; the rays, noon and rain | The boss of Emeraldlands and what his seal opens; his light and the rain are drawn by code | Stand-ins |
| `world/waystone.png` | The stone of passage in each town | Stand-in |
| The ash that falls in the Ashlands | Drawn by code | Stand-in |
| `ash_hound/`, `ember_spirit/`, `cinder_husk/`, `obsidian_guard/`, `cinder_drake/`; `world/ember_shot.png` | Enemies of the Ashlands | Stand-ins |
| `npc/cyrus`, `hesta`, `vesper`, `taya`; `world/splinter.png`, `lantern.png` | People of the Last Refuge and what is gathered in the wastes | Stand-ins |
| `aurex/`; the glow of the seals; the endings, which are text only | The last boss and the epilogue | Stand-ins |
| `zones/test_valley.png` | Drawn tile by tile by `tools/pixel/draw.py` | Only the tests use it |
| `hero/` | The art kit's ranger in layers. The knight armor, flame sword and heater shield try out the layers | Under review; no heavy, skill, interact or hit animation (he swings or stands instead) |
| `root/`, `root_node/` | The Ancient Root and the nodes of its armour, drawn flat by `tools/pixel/characters.py` | Stand-ins until the model is approved |
| `spider/` | Modelled and rendered by `tools/pixel/spider_model.py`, seen from straight above; the game turns it | Approved |
| `golem/` | Modelled and rendered by `tools/pixel/golem_model.py`: one drawing from a tilted camera, facing down, which the game turns | Approved; the reference for other creatures |
| `boar/` | Modelled and rendered by `tools/pixel/boar_model.py`, seen from straight above; the game turns it | Approved |
| `mushroom/` | Modelled and rendered by `tools/pixel/mushroom_model.py`; it hops, with its shadow apart | Approved, with the spore cloud it leaves (`spore_cloud.png`) |
| `thornhart/` | Modelled and rendered by `tools/pixel/thornhart_model.py`, seen from straight above; the game turns it | Approved |
| `world/root_knot`, `root_bridge`, `blossom*` | The crossing and the flowers of a healed region, drawn by `tools/pixel/nature.py` | Under review |
| `npc/` | The hero's body in other colors | Stand-ins; Rowan uses Tom's |
| `world/` | Things to gather, chests, pages, inscriptions | Stand-ins |

## Icons and effects in `assets/placeholders/`

Made by `tools/make_placeholders.sh`: interface icons (`ui/`) and the fireball (`effects/`).

Music and sound in `assets/audio/` are CC0 files the player chose; see `CREDITS.md`.
