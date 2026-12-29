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
