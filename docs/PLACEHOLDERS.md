# Placeholders

**Nothing in `assets/placeholders/` is final art or sound.** `tools/make_placeholders.gd` draws it all, and the game shows a notice while it is in use. Regenerate with `tools/make_placeholders.sh` (needs a display).

Frame sizes and layout follow [ASSET_SPEC.md](ASSET_SPEC.md), so final sheets with the same names work without code changes.

| Files | Stands in for |
| --- | --- |
| `hero/hero_*.png` | Hero: idle, walk, run, attack, skill, dodge, hit, death |
| `wolf/wolf_*.png` | Corrupted Wolf: idle, walk, run, attack (includes the wind-up), hit, death |
| `world/ground.png` (grass, path, water) | Springlands ground tiles, including shore and path edges, which don't exist yet |
| `world/tree_*`, `rock`, `bush`, `wall` | Springlands props |
| `effects/fireball.png` | Fireball animation |
| `ui/*.png` | Button and item icons. `skill.png` is also the app icon. |
| `audio/*.wav` | All sounds. There is no music or ambience yet. |

Also temporary, but drawn in code: the slash trail and burst (`combat/feedback.gd`), joystick and button frames (`ui/touch_controls.gd`), bars and defeat screen (`ui/hud.gd`), and Godot's default font.

The attack warning (`combat/telegraph.gd`) is also drawn in code, but on purpose: it must match the hit area exactly.
