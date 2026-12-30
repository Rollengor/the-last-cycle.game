class_name BossPhase
extends Resource
## What a boss does from some share of its health down to the next phase.

## The share of health at which the phase begins.
@export var from_health: float = 1.0
## Done in order, over and over.
@export var moves: Array[BossMove] = []
## If set, the boss grows its nodes, and is armoured while any of them stands.
@export var armoured: bool = false
## Enemies that grow once, when the phase begins, at these places relative to the boss.
@export var summon: StringName
@export var summon_at: PackedVector2Array = PackedVector2Array()
