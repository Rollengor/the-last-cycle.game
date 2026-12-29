---
name: creature-model
description: Draw or redraw an enemy, monster, boss or character of The Last Cycle as animated top-down pixel art, modelled and rendered from code to match the approved golem. Use it for any new creature sprite, a replacement for a stand-in, or a change to how one looks or moves.
---

# Creature models

The golem (`tools/pixel/golem_model.py`, sheets in `assets/topdown/golem/`) was approved on 2026-12-29 as the reference for every enemy and character. It keeps the tilted camera it was approved with, which gives it volume: the game turns its one facing-down drawing, and `extra["even"]` spreads its shadow round the outline so that turning does not move it (2026-12-30; re-rendering it from straight above was rejected). Take materials, facets, light and shadow from it; `boar_model.py` is the reference for the view of a new creature. Before drawing, render both and look at them:

```sh
python3 tools/pixel/golem_model.py --preview SCRATCH_DIR   # sheets, GIFs and preview_keys.png
```

A new creature has to look as if it belongs beside it.

## Process

1. One creature at a time. Show every animation and get the user's approval before it goes into the game. Do not start the next one until then.
2. Draw from scratch. Do not use reference pictures unless the user gives one for this creature.
3. Work in previews (`--preview`), not in `assets/`, until approval.
4. Look at the pictures yourself before showing them: every frame of every animation, and the drawing turned to several angles.

## Top view only

The user's rule (2026-12-29): **never draw a side view.** A creature is seen from straight above, drawn once, facing down the screen, and the game turns that drawing toward where it faces. This saves frames and video memory.

- Call `run(..., directions=1, elevation=math.pi / 2)`. The JSON then says `"rotate": true`, and `SheetSprite.face()` turns the sprite.
- `origin` is near the middle of the frame: it is the pivot the drawing turns about, and where the collision circle is.
- Everything the player must recognise has to show from above: eyes in front of the brow, horns and ears reaching out sideways, limbs peeking beside the trunk (not splayed flat, or it looks like a pelt).
- Height does not show. Make movements visible in the plan: reach, swing, turn of the head.
- Do not show side views in previews.

## The approved look

These came from the user's corrections. Keep them unless the user says otherwise.

- **Serious, not cartoon.** No big expressive eyes, no cute details (sprouts, leaves), no decorative bumps. Eyes are narrow glowing slits under a heavy brow.
- **Faceted, between sharp and round.** Flat faces with bevelled edges and corners. Smooth round forms read as cartoon and blur; plain boxes read as too sharp.
- **No black outline.** The rim is a darker shade of the body's own colour.
- **Even light.** From above and from the camera, never from one side.
- **Shadow.** A dark contact shadow under the body inside a soft one, the same on all sides, never offset.
- **Muted palette.** Eight-step ramps with cool dark ends. One small warm glow as the accent.
- **Death** fits the body. For a stone creature: few pieces, very different sizes, lopsided heaps close by, never a ring.

The renderer already does the light, rim, shadow and hard face edges. Do not override them per creature.

## Writing a creature

Add `tools/pixel/NAME_model.py`, which imports from `model.py`:

- `rock(name, material, radii, seed, ...)` registers a part; `child(parent, name, material, offset, radii, seed, tag)` fixes a detail to one. Units are screen pixels; +x is right, +y forward, +z up. Part names are global within one script.
- Child tags: `"eye"` (slanted slit, hidden when `extra["eyes"]` is 0) and `"core"` (glow, hidden when `extra["glow"]` is 0).
- `scene(animation, frame)` returns `(placed, extra)`; see the docstring of `model.py`. It runs in worker processes, so seed every random generator.
- `run(sys.argv[1:], NAME, scene, ANIMATIONS, TIMING, PICKS, frame=..., origin=...)` renders and writes.
- `scatter(names, heaps, radius)` places the pieces of a crumbled body.

`model.py` has two shapes: `mesh()` makes stones, and `tube()` makes a faceted body along a line of points (trunk, limbs, horns, ears, tail), registered with `solid()`. `boar_model.py` shows an animal built from them. For anything they cannot make, add a primitive that returns the same `(face, normal)` list, and ramps in `RAMPS`; `TEXTURE` speckles fur and moss. A creature on legs passes a low `contact` to `run()`, or its body blots the ground; `scale` resizes the whole creature and `shadow` lightens its shadow.

Thin limbs run together where they leave the body (the user's correction on the spider): make them thin at the base and joints and full between, lighter than the body, spread their roots, and carry neighbours at different heights (`spider_model.py`). Keep the look above. A change to the shared renderer must leave the golem's sheets byte for byte the same (`md5sum` before and after), unless the user asked to change the golem too.

The hero is built from layers so that equipment shows (`actors/hero_sprite.gd`, `tools/pixel/hero.py`). This pipeline does not make those layers: plan them with the user before redrawing the hero.

A creature that hops gives `lift` in `extra`: its shadow is then rendered apart and stays on the ground, and it covers ground only while in the air (`mushroom_model.py`). The mushroom is read from above by its round cap: a shape and colour that stand out from the ground mattered more than size or detail (the user rejected brown, uneven and mossy versions).

## What the game needs

- One row, facing down (+y in the model). The node, and so the collision circle, is at the middle of the frame.
- `frame`: the smallest square that holds every frame with a few pixels to spare. All sheets of a creature share it, and video memory on phones matters: sheets take frames × frame² × 4 bytes. Tell the user the figure.
- Animations, as `tests/test_content.gd` requires: `idle`, `walk`, `attack`, `death`; `run` if `chase_speed > 2`; `hit` if it is not `unstoppable`; `rise` if `wake_range > 0`. Draw nothing the game will not play.
- `attack` has six frames timed by `AttackData`: two wind-up, two strike, two recovery. The blow lands on the third.
- The reach and shape of the drawn blow should agree with the warning on the ground (`AttackData`).
- Set `sheet_path` and `bar_height` in `data/enemies/ID.tres`, add the script to `tools/pixel/build.sh`, remove the creature from `characters.py`, and update `docs/PLACEHOLDERS.md`.

## Checking

```sh
python3 tools/pixel/NAME_model.py
godot --headless --path . --import
godot --headless --fixed-fps 60 --path . -s tests/run_tests.gd
```

Check that no frame touches the edge of its cell (`getbbox()` of each cell). Then look at the creature in the running game, at game scale, against the real ground. To let the user try it, write a temporary `-s` script that spawns it in the start zone with its own save path and autosave off, and delete it afterwards.
