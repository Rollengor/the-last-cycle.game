class_name HazardData
extends Resource
## A patch of ground that hurts for a while. Its attack gives the size, the damage and, as
## wind-up, the warning before it first bites.

@export var attack: AttackData
@export var duration: float = 3.0
## Seconds between one hurt and the next.
@export var interval: float = 0.6
@export var color: Color = Color(0.55, 0.75, 0.25)
## Square frames side by side, looped over the patch in place of the coloured circle.
@export var cloud: Texture2D
@export_group("Frost")
## How much it slows whoever stands on it, and for how long after.
@export var slow: float = 0.0
@export var slow_time: float = 0.0
## Length and thickness in metres of a wall that rises here when the warning ends, or zero.
@export var wall: Vector2 = Vector2.ZERO
