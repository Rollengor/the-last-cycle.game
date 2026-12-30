class_name Hazard
extends Node2D
## A pooled patch of dangerous ground.

const CLOUD_FPS: float = 8.0

var data: HazardData
var team: Combatant.Team
var ground_position: Vector2
var _age: float = 0.0
var _next: float = 0.0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _init() -> void:
	z_index = -1
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST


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


## Faint while it is only a warning, then solid, fading at the end. A cloud also grows as it warns.
func _draw() -> void:
	var warming: float = clampf(_age / data.attack.windup, 0.0, 1.0)
	var left: float = data.attack.windup + data.duration - _age
	var alpha: float = (0.15 + 0.3 * float(_age >= data.attack.windup)) * clampf(left / 0.5, 0.0, 1.0)
	if data.cloud != null:
		_draw_cloud(warming, clampf(left / 0.8, 0.0, 1.0))
		return
	var area: PackedVector2Array = WorldSpace.circle_polygon(data.attack.reach, 24)
	draw_colored_polygon(area, Color(data.color, alpha))
	# Like the warning of an attack, it fills as the time runs out.
	if warming < 1.0:
		draw_colored_polygon(WorldSpace.circle_polygon(data.attack.reach * maxf(warming, 0.05), 24), Color(data.color, 0.3))
	area.append(area[0])
	draw_polyline(area, Color(data.color, warming), 2.5, true)


func _draw_cloud(warming: float, lasting: float) -> void:
	var side: float = data.cloud.get_height()
	var frames: int = int(data.cloud.get_width() / side)
	var frame: int = int(_age * CLOUD_FPS) % frames
	var size: float = side * lerpf(0.35, 1.0, warming)
	draw_texture_rect_region(data.cloud, Rect2(-Vector2.ONE * size * 0.5, Vector2.ONE * size),
			Rect2(frame * side, 0.0, side, side), Color(1.0, 1.0, 1.0, lerpf(0.5, 1.0, warming) * lasting))
