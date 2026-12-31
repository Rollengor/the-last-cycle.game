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
## The direction a wall runs, on the ground.
var _along: Vector2 = Vector2.RIGHT
var _risen: bool = false
var _solid: CollisionPolygon2D


func _init() -> void:
	z_index = -1
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var body: StaticBody2D = StaticBody2D.new()
	body.collision_layer = WorldSpace.PHYSICS_SOLID
	body.collision_mask = 0
	_solid = CollisionPolygon2D.new()
	_solid.disabled = true
	body.add_child(_solid)
	add_child(body)


func place(hazard: HazardData, ground: Vector2, owner_team: Combatant.Team, along: Vector2 = Vector2.RIGHT) -> void:
	data = hazard
	team = owner_team
	ground_position = ground
	position = WorldSpace.to_screen(ground)
	_age = 0.0
	_next = hazard.attack.windup
	_along = along
	_risen = false
	_solid.disabled = true
	z_index = -1 if data.wall == Vector2.ZERO else 0
	if data.wall != Vector2.ZERO:
		_solid.polygon = _wall_outline()
	queue_redraw()
	reset_physics_interpolation()


## Moves one tick. Returns true when the patch is gone.
func advance(delta: float) -> bool:
	_age += delta
	if _age >= _next:
		_next += data.interval
		if data.wall != Vector2.ZERO:
			_rise()
		else:
			_bite()
	queue_redraw()
	var gone: bool = _age >= data.attack.windup + data.duration
	if gone:
		_solid.disabled = true
	return gone


func _bite() -> void:
	var foes: Combatant.Team = Combatant.Team.ENEMY if team == Combatant.Team.PLAYER else Combatant.Team.PLAYER
	# A copy, because defeated targets leave the list while it is being read.
	for target: Combatant in Combatant.members(foes).duplicate():
		if target.ground_position.distance_to(ground_position) <= data.attack.reach + target.radius:
			if data.attack.damage > 0.0:
				target.receive_hit(HitInfo.roll(data.attack, Vector2.ZERO, _rng))
			if data.slow > 0.0 and target.is_alive():
				target.apply_slow(data.slow, data.slow_time)


## A wall strikes whoever it would rise under, and then does not rise, so that nobody is shut in it.
func _rise() -> void:
	_next = INF
	var half: Vector2 = _along * data.wall.x * 0.5
	var caught: bool = false
	for team_in: Combatant.Team in [Combatant.Team.PLAYER, Combatant.Team.ENEMY]:
		for target: Combatant in Combatant.members(team_in).duplicate():
			var nearest: Vector2 = Geometry2D.get_closest_point_to_segment(target.ground_position, ground_position - half, ground_position + half)
			if target.ground_position.distance_to(nearest) > data.wall.y * 0.5 + target.radius:
				continue
			caught = true
			if team_in != team:
				target.receive_hit(HitInfo.roll(data.attack, Vector2.ZERO, _rng))
	if caught:
		_age = data.attack.windup + data.duration
		return
	_risen = true
	_solid.disabled = false


## True while a wall stands.
func is_standing() -> bool:
	return _risen and not _solid.disabled


## The footprint of the wall, in screen pixels about its middle.
func _wall_outline() -> PackedVector2Array:
	var half: Vector2 = _along * data.wall.x * 0.5
	var side: Vector2 = _along.orthogonal() * data.wall.y * 0.5
	var result: PackedVector2Array = PackedVector2Array()
	for point: Vector2 in [-half - side, half - side, half + side, -half + side]:
		result.append(WorldSpace.to_screen(point))
	return result


## Faint while it is only a warning, then solid, fading at the end. A cloud also grows as it warns.
func _draw() -> void:
	var warming: float = clampf(_age / data.attack.windup, 0.0, 1.0)
	var left: float = data.attack.windup + data.duration - _age
	var alpha: float = (0.15 + 0.3 * float(_age >= data.attack.windup)) * clampf(left / 0.5, 0.0, 1.0)
	if data.wall != Vector2.ZERO:
		_draw_wall(warming, clampf(left / 0.5, 0.0, 1.0))
		return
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


## An outline that fills while it is coming, then blocks of ice.
func _draw_wall(warming: float, lasting: float) -> void:
	var base: PackedVector2Array = _wall_outline()
	var rim: PackedVector2Array = base.duplicate()
	rim.append(base[0])
	if not _risen:
		draw_colored_polygon(base, Color(data.color, 0.2 + 0.35 * warming))
		draw_polyline(rim, Color(data.color, 0.4 + 0.6 * warming), 2.5, true)
		return
	var lift: Vector2 = Vector2(0.0, -26.0)
	draw_colored_polygon(base, Color(0.1, 0.22, 0.4, lasting))
	for i: int in 4:
		var face: PackedVector2Array = PackedVector2Array([base[i], base[(i + 1) % 4], base[(i + 1) % 4] + lift, base[i] + lift])
		if not Geometry2D.triangulate_polygon(face).is_empty():
			draw_colored_polygon(face, Color(data.color, lasting))
		draw_line(base[i], base[i] + lift, Color(0.05, 0.1, 0.2, lasting), 2.0)
	var top: PackedVector2Array = PackedVector2Array()
	for point: Vector2 in base:
		top.append(point + lift)
	draw_colored_polygon(top, Color(0.72, 0.88, 0.98, lasting))
	top.append(top[0])
	draw_polyline(top, Color(0.05, 0.1, 0.2, lasting), 2.0)


func _draw_cloud(warming: float, lasting: float) -> void:
	var side: float = data.cloud.get_height()
	var frames: int = int(data.cloud.get_width() / side)
	var frame: int = int(_age * CLOUD_FPS) % frames
	var size: float = side * lerpf(0.35, 1.0, warming)
	draw_texture_rect_region(data.cloud, Rect2(-Vector2.ONE * size * 0.5, Vector2.ONE * size),
			Rect2(frame * side, 0.0, side, side), Color(1.0, 1.0, 1.0, lerpf(0.5, 1.0, warming) * lasting))
