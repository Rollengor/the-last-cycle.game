# Placeholders

**Nothing in `assets/placeholders/` is final art or sound.** `tools/make_placeholders.gd` draws it all, and the game shows a notice while it is in use. Regenerate with `tools/make_placeholders.sh` (needs a display).

Frame sizes and layout follow [ASSET_SPEC.md](ASSET_SPEC.md), so final sheets with the same names work without code changes.

| Files | Stands in for |
| --- | --- |
| `hero/hero_*.png` | Hero: idle, walk, run, attack, heavy, skill, interact, dodge (unused), hit, death. No block: an arc on the ground stands in |
| `npc/*.png` | Willowbrook townspeople: idle |
| `wolf/wolf_*.png` | Corrupted Wolf: idle, walk, run, attack (includes the wind-up), hit, death |
| `world/ground.png` (grass, path, water) | Springlands ground tiles, including shore and path edges, which don't exist yet |
| `world/tree_*`, `rock`, `bush`, `wall`, `house` | Springlands props |
| `world/spores`, `web`, `root`, `shard`, `branch` | Gather points |
| `effects/fireball.png` | Fireball animation |
| `ui/*.png` | Button, item and skill icons. `skill_fireball.png` is also the app icon. |
| `audio/*.wav` | All sounds. There is no music or ambience yet. |

Also temporary, but drawn in code: the slash trail and burst (`combat/feedback.gd`), joystick and button frames (`ui/touch_controls.gd`), bars and defeat screen (`ui/hud.gd`), all menus (`ui/ui_theme.gd`), and Godot's default font.

The attack warning (`combat/telegraph.gd`) is also drawn in code, but on purpose: it must match the hit area exactly.

The Thornhart Antler borrows the Living Wood icon, and the Thornhart Talisman the Hunter's Charm icon. Rowan borrows Tom's sheet until Rowan has a model.

## Pilot art (`assets/pilot/`)

A first try at final graphics, built in code and rendered with Blender 5.2 (`tools/art/build.sh`). Under review and not final; the placeholders it replaces are kept, except where the map no longer uses their format.

| Files | Contents | Made by |
| --- | --- | --- |
| `hero/`, `npc/`, `wolf/` | character sheets | `tools/art/characters.py` |
| `mushroom/`, `spider/`, `golem/`, `thornhart/` | creature sheets | `tools/art/monsters.py` |
| `zones/*/ground_*.webp` (in `assets/`) | the ground of the Springlands zones | `tools/art/map.py` |
| `map/ground_*.webp` | the test map's ground, with baked shadows | `tools/art/map.py` |
| `world/` | trees, rock, bush, wall, house, gather points | `tools/art/map.py` |

The ground pictures are lossy WebP, compressed for the GPU on import; they can always be rendered again.

## Top-down trial (`assets/topdown/`)

A test location for the top-down view that is to replace the isometric one. Under review and not final. `godot --path . res://trial/trial.tscn` walks the hero round it (J attacks, K blocks, L falls).

The picture is the painted map `tools/pixel/source/map.jpg`, supplied by the user, reduced to 64 colors by `tools/pixel/camp_map.py`. Obstacles, tree crowns and fires are traced over it by hand in that script; `tools/pixel/build.sh` writes the result, and `--check FILE` shows the tracing over the map. It holds 24 picture pixels to the metre. The figures painted in the camp are part of the picture and still to be removed.

The hero is the art kit's ranger, taken apart into layers by `tools/pixel/hero.py`: armor atlases, one picture per sword and per shield, held at points recorded for every frame (1, 2 and 3 change them in the trial). The knight armor, flame sword and heater shield only try the system out. The hero walks at every speed and has no heavy, skill, interact or hit animation yet, and putting equipment on has not been timed on a phone.

Characters are added one at a time, each after its animations are approved, at whatever pixel density suits their drawing.
