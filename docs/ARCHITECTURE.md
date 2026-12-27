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
| `core/` | coordinates, event bus, audio |
| `actors/` | combatant base, player, enemies |
| `combat/` | attacks, hit shapes, projectiles, pools, feedback |
| `systems/` | loot; later progression, inventory, crafting, quests, dialogue, saves |
| `world/` | regions and props |
| `ui/` | HUD and touch controls |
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

## Planned for later phases

- **Quests** listen to events such as `enemy_killed` and `item_gained`. No quest logic in enemies or items.
- **Bosses** share a phase runner driven by data. Only unique attacks get a script.
- **Saves** are versioned JSON in `user://`, written to a temporary file and swapped, with one backup and migrations. Autosave on region change, quest progress, boss defeat and app pause. Resource files are never loaded from saves, because they can contain code.
