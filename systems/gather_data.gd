class_name GatherData
extends Resource
## Something in the world that can be picked up by interacting.

@export var id: StringName
@export var item: StringName
@export var count: int = 1
@export var texture: Texture2D
## Seconds until it grows back. 0 means it is taken once per game.
@export var respawn: float = 45.0
