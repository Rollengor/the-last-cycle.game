# Architecture

**Godot 4.8, typed GDScript, Compatibility renderer (OpenGL ES 3).** No add-ons.

Godot has native 2D, Y-sorting, navigation and UI, and its scenes are text files that can be reviewed and tested from the command line. Take 4.8.x patches only between phases.

## Rules of play versus the screen

There are two coordinate spaces, and `core/world_space.gd` is the only code that converts between them.

- **Screen space** (pixels): node positions, collision, navigation, Y-sorting.
- **Ground space** (metres): speeds, ranges, hit shapes, AI distances.

The world is seen straight from above, 48 screen pixels to a metre.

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

- The plan in `tools/pixel/zones/` is the single source: it gives both the ground picture and `ZoneData` (collision, things, people, enemies, exits), so the picture and the collision cannot drift apart.
- `Zone` builds the zone that `HeroState.zone` names. `Travel` fades out, loads the next zone's pictures in the background, and swaps the scene. Nothing is saved while travelling.
- An exit can stay closed until a quest is accepted. A fallen hero returns to the zone's `retreat`.
- A save from before zones existed keeps its progress and starts in the first zone.
- Chests, journal pages and inscriptions are `FindData` in `data/finds/`; a zone's plan says where each one lies (`FINDS`). What was found is a flag in `HeroState`.
- The minimap and the map are the zone's ground picture made small (`MapView`).

## Bosses

- `BossData` is an `EnemyData` with phases. A phase has a share of health at which it starts, the moves it repeats (a sweep, bursts under the hero, a ring of bursts, a fan of shots), and what grows when it begins. `actors/bosses/boss.gd` runs all of them, so a new boss is mostly data.
- Bursts are ordinary `Hazard` patches, which warn before they bite.
- While a node stands, little damage passes. One blow cannot carry past the next phase.
- A boss sleeps until its quest is accepted, and its defeat is a flag in `HeroState`, so it does not return.

## Healing and Nature's Grasp

- A zone's plan names the flag that heals it (`HEALED_BY`). Once set, `Zone` flowers the crowns and the `BLOOMS` patches and warms the light, at once if the hero wins while there. A `PEACEFUL` zone then keeps only the enemies an unfinished quest still asks for.
- `ROOTS` in a plan is ground that a `RootCrossing` closes. The defeated Root gives Nature's Grasp, which grows the crossing into a bridge for good and rebakes the navigation.
- An NPC greeting can wait for a flag (`after_flag`).

## Echo Sight and the fallen Scarecrow King

- `ECHOES` in a plan is ground that an `EchoWay` closes. The defeated Scarecrow King gives Echo Sight, which opens it for good and rebakes the navigation.
- `ROOFS` (picture pixels) are cut from the painted map into pictures of their own, with a floor left in the ground. A `Roof` all but clears while the hero is under it.
- `HEAL_ART` names what comes up on `BLOOMS` once a region heals: blossom, which also covers the crowns, or new shoots.
- A quest objective with `after_previous` counts only once those before it are met.

## Sound

`Audio` (autoload) plays effects for events on `EventBus`, and music on the `Music` bus: a zone's plan names its track (`MUSIC`) and whether birds sing (`BIRDS`), a boss brings its own music until it falls, and tracks cross-fade. Master, music and effects volumes are settings.

## Planned for later phases

- A world map, once there is a second region.

## Frost

A `HazardData` may slow instead of harming, or be a wall that rises when its warning ends (`wall`). A wall does not rise under whoever it strikes. A `BossMove` VOLLEY with `hang` stops its shots in the air and re-aims them; CAGE rings the hero. `ZoneData.leaps` are gaps that `FrostStep` carries the hero over, once the Ice King is relieved.
