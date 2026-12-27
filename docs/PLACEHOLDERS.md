# Placeholders

**Nothing in `assets/placeholders/` is final art or sound.** `tools/make_placeholders.gd` draws it all, and the game shows a notice while it is in use. Regenerate with `tools/make_placeholders.sh` (needs a display).

Frame sizes and layout follow [ASSET_SPEC.md](ASSET_SPEC.md), so final sheets with the same names work without code changes.

| Files | Stands in for |
| --- | --- |
| `hero/hero_*.png` | Hero: idle, walk, run, attack, heavy, skill, interact, dodge, hit, death |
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

## Pilot art (`assets/pilot/`)

A first try at final graphics for the hero, townspeople, wolf, trees, bush, rock, wall, house and ground. The models are built in code and rendered with Blender 5.2: `tools/art/build.sh`. They are under review and not final; the matching placeholders are kept until the look is approved.
