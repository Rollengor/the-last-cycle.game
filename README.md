# The Last Cycle

A top-down 2D pixel art action RPG for Android and iOS, made with Godot 4.8. Currently the RPG systems with a small test town, using placeholder art and sound. English and Ukrainian.

## Play

Install [Godot 4.8](https://godotengine.org/download), then:

```sh
godot --headless --path . --import   # first time only
godot --path .
```

| Action | Touch | Keyboard | Gamepad |
| --- | --- | --- | --- |
| Move | Left stick | WASD or arrows | Left stick |
| Attack, hold for heavy | Sword | J | X |
| Block (hold) | Arrows | K or Space | A |
| Skills 1-4 | Skill buttons | L I O P | Y, B, right shoulder, D-pad up |
| Health / mana potion | Bottles | H / G | Left shoulder / D-pad down |
| Talk or gather | Gold button, when shown | E | D-pad right |
| Menu | II | Esc | Start |

Menus are used by touch or mouse; gamepad menu navigation is not done yet. On a desktop, the mouse acts as one finger.

## Documents

- [Game design](docs/GAME_DESIGN.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Asset specification](docs/ASSET_SPEC.md)
- [Placeholders](docs/PLACEHOLDERS.md)
