class_name BossData
extends EnemyData
## A boss: it stays in its place and goes through its phases. `wake_range` is how close wakes it.

## It sleeps until this quest is accepted, so that it can be looked at first.
@export var quest: StringName
@export var phases: Array[BossPhase] = []
## What it says as it falls.
@export var death_words: String
## Radius that stops the hero's feet, in metres.
@export var body_radius: float = 1.0
@export_group("Armour")
@export var node: StringName
@export var node_at: PackedVector2Array = PackedVector2Array()
## The share of damage that passes while a node stands.
@export var armour: float = 0.1


## The flag in HeroState that remembers its defeat.
func flag() -> StringName:
	return StringName("defeated_" + id)
