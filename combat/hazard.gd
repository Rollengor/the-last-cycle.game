class_name Hazard
extends Node2D
## A pooled patch of dangerous ground.

var data: HazardData
var team: Combatant.Team
var ground_position: Vector2
var _age: float = 0.0
var _next: float = 0.0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _init() -> void:
	z_index = -1


func place(hazard: HazardData, ground: Vector2, owner_team: Combatant.Team) -> void:
	data = hazard
	team = owner_team
	ground_position = ground
	position = WorldSpace.to_screen(ground)
	_age = 0.0
	_next = hazard.attack.windup
	queue_redraw()
	reset_physics_interpolation()


## Moves one tick. Returns true when the patch is gone.
func advance(delta: float) -> bool:
	_age += delta
	if _age >= _next:
		_next += data.interval
		_bite()
	queue_redraw()
	return _age >= data.attack.windup + data.duration


func _bite() -> void:
	var foes: Combatant.Team = Combatant.Team.ENEMY if team == Combatant.Team.PLAYER else Combatant.Team.PLAYER
	# A copy, because defeated targets leave the list while it is being read.
	for target: Combatant in Combatant.members(foes).duplicate():
		if target.ground_position.distance_to(ground_position) <= data.attack.reach + target.radius:
			target.receive_hit(HitInfo.roll(data.attack, Vector2.ZERO, _rng))


## Faint while it is only a warning, then solid, fading at the end.
func _draw() -> void:
	var warming: float = clampf(_age / data.attack.windup, 0.0, 1.0)
	var left: float = data.attack.windup + data.duration - _age
	var alpha: float = (0.15 + 0.3 * float(_age >= data.attack.windup)) * clampf(left / 0.5, 0.0, 1.0)
	var area: PackedVector2Array = WorldSpace.circle_polygon(data.attack.reach, 24)
	draw_colored_polygon(area, Color(data.color, alpha))
	area.append(area[0])
	draw_polyline(area, Color(data.color, warming), 2.5, true)
