# Game design

A compact 2–3 hour top-down 2D action RPG for Android and iOS. Real-time combat, five regions, offline, two endings.

## Pillars

1. **Combat you can read.** Every dangerous attack is telegraphed. Positioning and timing beat statistics.
2. **A world that heals.** Each boss defeated visibly changes its region.
3. **Good intentions, terrible results.** The Guardians stopped time out of love and fear.

## Story

The world of Elior lived by four seasons, kept in balance by the Tree of Time. Its four Guardians, afraid of losing what they protected, stopped the cycle. This became the Great Stillness. An ordinary wanderer finds the Heart of the Cycle and must gather five seals.

### Roles (resolves conflicts in the original brief)

| Role | Who |
| --- | --- |
| Creator of the Tree | Aurex, the First Flame. Made the fifth seal to restart the cycle. |
| The four Guardians | Edward (gave up his memories and power), Cyrus (exiled in the Last Refuge), and two who are dead and known through journals |
| The four Wardens | The Ancient Root, the Scarecrow King, the Ice King, the Solar Colossus. They hold the seals and were bound by the Guardians' order: "We only followed the command." |

Edward sacrificed his memories, so he guides the hero by instinct and fragments. He does not knowingly lie. The melody in Crimsonlands is the first fragment the player can trace to him.

### Regions

| Region | Levels | Town | Boss | Seal | Ability | Revelation |
| --- | --- | --- | --- | --- | --- | --- |
| Springlands | 1–4 | Willowbrook | The Ancient Root | Life | Nature's Grasp | The Wardens followed a command |
| Crimsonlands | 4–7 | Crimson Ford | The Scarecrow King | Memory | Echo Sight | The boss's melody is Edward's song |
| Silverlands | 7–10 | Frosthaven | The Ice King | Stillness | Frost Step | The Guardians stopped time on purpose |
| Emeraldlands | 10–13 | Sunhaven | The Solar Colossus | Strength | Sunburst | The seals are parts of one mechanism |
| Ashlands | 13–16 | The Last Refuge | Aurex | Fifth Seal | – | Aurex made the Tree and wants the cycle to resume |

### Endings

- **A New Dawn:** restart the cycle. The seasons turn, life recovers, and death returns too.
- **Eternity:** refuse. Nobody ages, nothing grows. Beautiful, and slowly lifeless.

## Combat

| Input | Effect |
| --- | --- |
| Attack | Fast directional swing |
| Heavy attack (hold) | A press slashes at once; held on, the next swings are slower, wider and stronger |
| Block (hold) | The hero stands behind a raised shield and can turn it. It covers ahead and both diagonals ahead, not the sides or the back, and stops a share of each hit; the rest gets through |
| 4 skill slots | Any unlocked active skill |
| Potion | Restores health |
| Interact | Appears near people and objects. Also triggers a region ability at a matching obstacle, so no build can get stuck. |

Attacks follow the stick or facing. A mild, configurable assist bends an attack toward an enemy already near the aim. A target is never required.

Desktop keys: WASD or arrows to move, J attack, hold K or Space to block, L I O P skills, H health potion, G mana potion, E interact, Esc menu.

## Progression targets

- Level 1 to 16. No region should require repeating cleared areas.
- A level costs 100 experience more than the one before, from 100. Springlands, played through once, gives about 1340: level 4 on the main road, 5 with everything.
- Experience sources, roughly: 45% quests, 35% enemies, 20% bosses.
- Four attributes: Strength, Agility, Vitality, Intelligence.
- Three skill branches (Warrior, Hunter, Mage) with five skills each. A full playthrough unlocks about half.
- Crafting is useful and optional. The main story is winnable with dropped equipment.

## RPG rules

Numbers live in `data/` and can be tuned without code.

- **Levels:** 1–16. Each gives 2 attribute points, 1 skill point, a little health and mana, and a full heal. A new hero has 1 skill point.
- **Skills:** 15, three ranks each. Active ones go in any of 4 slots.
- **Block:** the share stopped is the shield's own value, plus 0.5% per level and per point of Strength or Agility, plus the Sure Guard skill, at most 85%.
- **Equipment:** weapon, shield, armor, accessory; five rarities; set bonuses.
- **Coins** (not in the original brief) drop from enemies and come from quests and selling.
- **Respec:** from Edward, for a fee that grows with level.
- **Death:** back to town, keeping everything.
- **Saving:** one automatic save.
- **Languages:** English and Ukrainian. The game follows the device and can be switched in settings.

## Balance targets

| Measure | Target |
| --- | --- |
| Regular enemy at equal level | 3–5 basic hits |
| Hero survives | 6–8 regular hits |
| Boss fight, reasonably prepared | 2–4 minutes |
| Shortest warning before a regular enemy's hit | 0.45 s |
| Main story | about 160 minutes |

## Content budget

5 towns, about 25 named NPCs, 20 enemies, 5 rare monsters, 5 bosses, 15 side quests, 5 equipment sets, 15 or more skills, 25–30 recipes. Rare monsters are not yet named or designed.
