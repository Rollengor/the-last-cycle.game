class_name BossPhase
extends Resource
## What a boss does from some share of its health down to the next phase.

## The share of health at which the phase begins.
@export var from_health: float = 1.0
## Pillars of the arena that fall when the phase begins.
@export var breaks: int = 0
## Multiplies the damage the boss takes during the phase, as its armour cracks.
@export var exposed: float = 1.0
@export var tint: Color = Color.WHITE
## How many of the boss's seals are alight during the phase.
@export var sealed: int = 0
## Done in order, over and over.
@export var moves: Array[BossMove] = []
## If set, the boss grows its nodes, and is armoured while any of them stands.
@export var armoured: bool = false
## Enemies that grow once, when the phase begins, at these places relative to the boss.
@export var summon: StringName
@export var summon_at: PackedVector2Array = PackedVector2Array()
