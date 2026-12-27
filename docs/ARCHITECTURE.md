# Architecture

**Godot 4.8, typed GDScript, Compatibility renderer (OpenGL ES 3).** No add-ons.

Godot has native isometric tile maps, Y-sorting, navigation and UI, and its scenes are text files that can be reviewed and tested from the command line. Take 4.8.x patches only between phases.

## Rules of play versus the screen

There are two coordinate spaces, and `core/iso.gd` is the only code that converts between them.

- **Screen space** (pixels): node positions, collision, navigation, Y-sorting.
- **Ground space** (metres): speeds, ranges, hit shapes, AI distances.

A 2 m swing therefore reaches 2 m in every direction, although the screen compresses depth by half.

## Combat flow

```
touch / keyboard / gamepad -> PlayerIntent -> Player state machine
  -> AttackData timing -> HitShape test in ground space
  -> Combatant.receive_hit() -> EventBus.hit_landed -> flash, numbers, sound, shake
```

- `AttackData` owns timing, shape and damage. Animations are stretched to fit it.
- Hits are geometry checks against target radii, not physics overlaps. Each swing hits a target once at most.
- Presentation only reacts to events. It never changes an outcome.
- Button presses are buffered for 150 ms.
- Game rules run in `_physics_process` at 60 Hz.

## Folders

| Folder | Contents |
| --- | --- |
| `core/` | coordinates, event bus, audio, content database, game state, saves, settings, input |
| `actors/` | combatant base, player, enemies |
| `combat/` | attacks, hit shapes, projectiles, pools, feedback |
| `systems/` | hero state, stats, progression, equipment, crafting, trade, quests, data classes |
| `world/` | map, props, NPCs, gather points, pickups, camera |
| `ui/` | HUD, touch controls, theme, menu stack and `screens/`, main menu |
| `data/` | `.tres` content |
| `assets/placeholders/` | generated temporary assets |
| `locale/` | translations |
| `tests/`, `tools/` | tests; placeholder generator |

Folders are created when first needed.

## Conventions

- Content is typed `Resource` files with a stable `id`. Saves and references use the ID.
- All visible text goes through a translation key.
- Few autoloads. Systems are plain classes that own their state; UI reads it and sends requests.
- Files and functions use `snake_case`, classes `PascalCase`. Every variable is typed.
- Effects, projectiles and damage numbers are pooled.

## Progress and saving

- `GameState` (autoload) owns `HeroState`: everything that outlives the world. It reacts to world events (kills, talking, reaching places) and announces `hero_changed`.
- The classes in `systems/` are the rules. They change a `HeroState` and nothing else, so they are tested without a world.
- `Stats.compute` is the only place where level, attributes, equipment, passives, sets and buffs add up. Resources in `data/` are never changed at run time.
- **Quests** are data. Objectives advance through `QuestLog.record`; enemies and items know nothing about quests. Dialogue lines live in the quest and NPC files.
- **Saves** are versioned JSON in `user://`, written to a temporary file and swapped, with one backup. Only ids are stored, and Resource files are never loaded from a save, because they can contain code. Only version 1 exists so far; `SaveService._migrate` is where later formats are converted.
- Autosave happens after any change to the hero, and when the app is paused, loses focus or closes.

## Zones

A region is a few zones. Only one is loaded at a time.

- The plan in `tools/art/zones/` is the single source: it gives both the rendered ground and `ZoneData` (collision, things, people, enemies, exits), so the picture and the collision cannot drift apart.
- `Zone` builds the zone that `HeroState.zone` names. `Travel` fades out, loads the next zone's pictures in the background, and swaps the scene. Nothing is saved while travelling.
- An exit can stay closed until a quest is accepted. A fallen hero returns to the zone's `retreat`.
- A save from before zones existed keeps its progress and starts in the first zone.
- Chests, journal pages and inscriptions are `FindData` in `data/finds/`; a zone's plan says where each one lies (`FINDS`). What was found is a flag in `HeroState`.
- The minimap and the map are drawn by `MapView` from the zone's layout, so they need no art of their own.

## Planned for later phases

- **Bosses** share a phase runner driven by data. Only unique attacks get a script.
- A world map, once there is a second region.
