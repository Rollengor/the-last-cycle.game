class_name AttackData
extends Resource
## Timing, shape and strength of one attack. Animations are fitted to these times.

enum Shape { ARC, CIRCLE, LINE }

@export var id: StringName
@export var animation: StringName = &"attack"
@export_group("Timing (seconds)")
@export var windup: float = 0.12
@export var active: float = 0.08
@export var recovery: float = 0.2
## Part of the recovery that must pass before a block can cancel it.
@export var cancel_after: float = 0.05
## The aim stops following the target this long before the strike.
@export var aim_lock: float = 0.3
@export_group("Shape (metres)")
@export var shape: Shape = Shape.ARC
@export var reach: float = 1.6
@export var arc_degrees: float = 110.0
@export var width: float = 0.8
@export_group("Effect")
@export var damage: float = 10.0
@export var critical_chance: float = 0.0
@export var knockback: float = 3.0
@export var staggers: bool = true
## Unless clear, an enemy's strike of a line or a circle flashes in this colour.
@export var flash: Color = Color(0.0, 0.0, 0.0, 0.0)
## Forward speed while the attack is active, in metres per second.
@export var lunge_speed: float = 0.0


func total_time() -> float:
	return windup + active + recovery
