# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

The Last Cycle is a top-down 2D pixel art action RPG for Android and iOS. **Godot 4.8, typed GDScript, Compatibility renderer, no add-ons.** See `docs/ROADMAP.md` for the current phase; do not start a later phase before its gate is approved.

## Commands

```sh
godot --headless --path . --import                                    # after a clone, or after adding assets, translations or class_name scripts
godot --path .                                                        # play (starts at the title screen)
godot --headless --fixed-fps 60 --path . -s tests/run_tests.gd        # all tests
godot --headless --fixed-fps 60 --path . -s tests/run_tests.gd -- --filter=test_wolf/          # one file
godot --headless --fixed-fps 60 --path . -s tests/run_tests.gd -- --filter=test_potion_heals   # one test
godot --path . --resolution 1600x720 -s tools/capture.gd -- --out=DIR # screenshots of town, a scripted fight and every menu (needs a display)
godot --path . -s tools/capture.gd -- --stress                        # frame times with 15 wolves
godot --headless --path . --export-debug "Android debug" build/the-last-cycle-debug.apk  # arm64 test APK
tools/check_export.sh                                                 # the exported pack has the same data and working dialogue; run after changing data
tools/make_placeholders.sh                                            # regenerate placeholder icons and sound (needs a display)
tools/pixel/build.sh                                                  # redraw assets/topdown and the zone data
```

The Android export needs Godot's 4.8 export templates, JDK 17 and Android SDK build-tools 36.1.0, with their paths in Godot's editor settings. The package name `com.example.thelastcycle` is temporary.

The first import after a clone logs errors about `text.en.translation`, because the import creates that file.

## Architecture

- **Two coordinate spaces.** Node positions, collision and navigation are in screen pixels (48 to a metre). Speeds, ranges, hit shapes and AI are in ground metres. Convert only through `core/world_space.gd`. Move characters with `Combatant.move_ground()`.
- **Combat flow:** devices fill `PlayerIntent` → `Player` state machine → `AttackRunner` steps through `AttackData` timing → `HitShape` geometry → `Combatant.receive_hit()` → `EventBus`. Feedback, audio and camera only listen; they never change an outcome.
- `Player` and `Enemy` share `Combatant` and `AttackRunner`. Enemies are configured by `EnemyData`, not subclasses.
- `Combatant.members(team)` lists the living fighters.
- **Progress:** `GameState.hero` (`HeroState`) is the only lasting state; call `GameState.changed()` after altering it. Rules are in `systems/`, and `Stats.compute` is the only place bonuses add up. See `docs/ARCHITECTURE.md`.
- **UI:** `Menus` stacks `Screen`s over a paused game. A screen rebuilds itself from state in `build()`; call `refresh()`, never rebuild inside a button press.
- **Art:** `tools/pixel/build.sh` (Python with Pillow) draws everything in `assets/topdown/` and writes `data/zones/*.tres`. Don't edit either by hand.
- **Zones:** each place is planned in `tools/pixel/zones/ID.py`, either tile by tile (drawn by `draw.py`) or traced over a painted picture in `tools/pixel/source/` (the tracing is in the plan; `painted.py` holds the helpers). `world/zone.gd` builds the running zone, and `Travel` moves the hero between zones.
- Leave the `test_valley` zone as it is: the tests depend on its positions.
- **Characters:** sheets have a row per direction and a JSON file beside them (`actors/sheet_sprite.gd`). New creatures are drawn from straight above in one row, facing down, and the game turns them; never draw side views. The hero is built from layers so that equipment shows (`actors/hero_sprite.gd`, `tools/pixel/hero.py`). One sprite pixel is one world pixel, filtered nearest.
- Characters and monsters are drawn one at a time, and replace a stand-in only after approval. The golem is the reference for their look: use the `creature-model` skill (`.claude/skills/creature-model/`), which builds them with `tools/pixel/model.py`. `art-kit/CLAUDE.md` describes the style of everything else.
- Keep `editor/export/convert_text_resources_to_binary` off: the conversion emptied every `PackedStringArray` property in the exported game. Tests run from the project, so they cannot see export-only faults.
- Load data folders with `ResourceLoader.list_directory`, not `DirAccess`, which sees different names in an exported game.
- Enemies can't navigate corridors one tile wide.

## Rules

- Balance and content live in `data/*.tres`. The `id` must match the file name; `tests/test_content.gd` checks this.
- Visible text uses keys from `locale/text.csv`, which has an English and a Ukrainian column; fill both. Prefer phrasings that need no plural or case forms ("Coins: 5"). Give a `Control` the key itself where possible, so that it follows a language change.
- Type every variable and return value.
- Pool anything created during combat (`core/node_pool.gd`).
- Tests must use `open_world()` (the test valley, unless given a zone) or `new_hero()`, which redirect the save file and turn autosave off.
- Scripts run with `-s` must not name autoloads or classes that use them; load those at run time.
- Never present anything in `assets/placeholders/` as final. Keep `docs/PLACEHOLDERS.md` current.
- Mobile performance is unverified until it is measured on a phone.
- Test changes on the PC first. Build an APK only when the user explicitly asks for one.
