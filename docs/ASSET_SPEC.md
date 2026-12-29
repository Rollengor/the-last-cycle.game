# Asset specification

Every asset, from any source, must follow this. It exists so that art from different sessions or people still matches.

## Projection and scale

- Isometric 2:1. Ground tile **128×64 px**, equal to 1×1 metre in game rules.
- 1 metre of height is about 78 px. The hero is about 125 px tall.
- Camera angle 30° above the horizon. No perspective distortion.
- Warm key light from the left, low enough to shape forms; cool rim light from behind. The game draws contact shadows under characters; don't paint them into character sprites.

## Style

The muted valley of the test map is the reference for scenery: `tools/art/map.py`, with the look study in `tools/art/ravine.py`. Its painted finish is `tools/art/ravine_finish.py`. Characters follow `tools/art/characters.py`.

- A muted, slightly hazy palette of olive grass, grey rock and worn paving. Painterly, with soft edges to the detail.
- Detailed, grounded surfaces: visible grain on stone, cloth, leather, metal and fur, with bumps that catch the light. The style of Diablo 3 or Path of Exile 2, but not their dark mood: the colors stay alive.
- Realistic proportions and layered equipment. The silhouette must still read at 50% size.
- No black outlines. Edges are separated by value and the rim light.
- Characters are lighter or more saturated than the ground behind them.
- No pixel art, toy-like smooth shapes or flat cartoon shading.

| Region | Main colors | Accent |
| --- | --- | --- |
| Springlands | `#5E8C4A` `#8FB862` `#7A6248` | `#F2D7E2` blossom |
| Crimsonlands | `#A8482F` `#D08A3A` `#5B4638` | `#7FA8A0` ghost light |
| Silverlands | `#B9CBDA` `#6F8CA8` `#3E4C61` | `#8DE3F0` ice glow |
| Emeraldlands | `#4E9A5B` `#E3C878` `#2F8C93` | `#FFB93B` sun |
| Ashlands | `#3A3436` `#6B5A55` `#1F1B1E` | `#FF6A2B` magma |

Interface colors: health `#C8453B`, mana `#3F7FC4`, experience `#D9B44A`. Danger warnings are always `#FF5A3C`, and no scenery uses that color.

## Character sheets

- One PNG per animation: `<character>_<animation>.png`.
- **Rows are directions**, in this order: E, SE, S, SW, W, NW, N, NE (on screen, clockwise).
- **Columns are frames**, left to right.
- The point between the feet is at 50% width and 80% height of each frame.
- Transparent background, straight alpha, at least 2 px empty margin.

| Type | Frame size |
| --- | --- |
| Hero, humanoids, wolf-sized enemies | 192×192 |
| Large enemies | 256×256 |
| Bosses | 512×512, may be split into parts |

| Animation | Frames | Loops |
| --- | ---: | --- |
| idle | 4 | yes |
| walk, run | 8 | yes |
| attack, heavy, skill | 6 | no |
| interact | 4 | no |
| block | 5 | no (raising, held, two of sparks) |
| hit | 3 | no |
| death | 6 | no |

Attack playback speed is set by game data. Frames 1–2 are wind-up, 3–4 the strike, 5–6 the recovery.

## Environment and interface

- Props are single PNGs with the ground contact point at the bottom center.
- Ground tiles must tile seamlessly within the 128×64 diamond.
- Interface icons are 128×128 and readable at 48 px.

## Import and memory

- Lossless in the repository. Mobile compression is configured at export.
- Largest texture 2048×2048.
- One atlas set per region, loaded and released with the region.

## Full asset list

| Group | Count |
| --- | --- |
| Hero | 1, with 10 animations |
| Regular enemies | 20: 4 per region |
| Rare monsters | 5 |
| Bosses | 5, with animations per phase |
| NPCs | about 25, idle plus one gesture |
| Regions | 5 tile sets, prop sets, towns and arenas, each with a corrupted and a healed look |
| Item icons | about 80 |
| Effects | weapon trails, projectiles, impacts, healing, warnings, weather |
| Music | 5 region themes, combat, boss, menu, 2 endings |
