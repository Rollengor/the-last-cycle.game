# Asset specification

Every asset, from any source, must follow this. It exists so that art from different sessions or people still matches.

## View and scale

- Seen from above, pixel art. One sprite pixel is one world pixel; 48 world pixels are one metre. Characters are never scaled in the engine, and are filtered nearest.
- A painted picture used as ground is pixelated and shown at twice its size (`tools/pixel/painted.py`).
- Characters are drawn facing down the screen. 1 px near-black outline, lit from the top left, shadow down and to the right as a translucent layer.
- A muted, warm palette. Bright only for eyes, crystals, fire and effects.
- The style of `art-kit/` is the reference.

| Region | Main colors | Accent |
| --- | --- | --- |
| Springlands | `#5E8C4A` `#8FB862` `#7A6248` | `#F2D7E2` blossom |
| Crimsonlands | `#A8482F` `#D08A3A` `#5B4638` | `#7FA8A0` ghost light |
| Silverlands | `#B9CBDA` `#6F8CA8` `#3E4C61` | `#8DE3F0` ice glow |
| Emeraldlands | `#4E9A5B` `#E3C878` `#2F8C93` | `#FFB93B` sun |
| Ashlands | `#3A3436` `#6B5A55` `#1F1B1E` | `#FF6A2B` magma |

Interface colors: health `#C8453B`, mana `#3F7FC4`, experience `#D9B44A`. Danger warnings are always `#FF5A3C`, and no scenery uses that color.

## Character sheets

- One PNG per animation, `<character>_<animation>.png`, with `<character>.json` beside the set: `{"frame": px, "directions": n, "animations": {name: {"fps": f, "loop": bool}}}`.
- **Rows are directions**, clockwise from east. **Columns are frames.** Frames are square, with the anchor in the middle.
- Enemies need idle, walk, run, attack, hit and death. `attack` has 6 frames: 1–2 wind-up, 3–4 the strike, 5–6 the recovery.
- A missing run, heavy, skill, interact or hit is stood in for (`SheetSprite.FALLBACKS`).
- The hero is layered instead (`tools/pixel/hero.py`): armor atlases, one picture per sword and shield, and where they are held in every frame.

## Environment and interface

- Things lying in the world are single PNGs, anchored in the middle.
- The ground of a zone is one picture at 24 px per metre. Tree crowns are listed so that they can cover the hero.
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
