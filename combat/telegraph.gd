class_name Telegraph
extends Node2D
## Ground warning that covers exactly the area an attack is about to hit.

const COLOR: Color = Color("ff5a3c")

var _outline: PackedVector2Array = PackedVector2Array()
var _fill: PackedVector2Array = PackedVector2Array()


func _init() -> void:
	z_index = -1
	hide()


func display(attack: AttackData, aim: Vector2, progress: float) -> void:
	_outline = _area(attack, aim, 1.0)
	_fill = _area(attack, aim, clampf(progress, 0.05, 1.0))
	show()
	queue_redraw()


func stop() -> void:
	hide()


## The shape of the attack, filled as far as `fraction` of the warning has passed.
func _area(attack: AttackData, aim: Vector2, fraction: float) -> PackedVector2Array:
	match attack.shape:
		AttackData.Shape.LINE:
			return _line(attack, aim, fraction)
		AttackData.Shape.ARC:
			return _sector(attack, aim, fraction)
	# A circle that does not move grows from the middle.
	if attack.lunge_speed <= 0.0:
		return WorldSpace.circle_polygon(attack.reach * fraction, 24)
	# Otherwise it is the hit circle swept along the lunge.
	var end: Vector2 = aim * attack.lunge_speed * attack.active * fraction
	var points: PackedVector2Array = PackedVector2Array()
	for i: int in 9:
		points.append(WorldSpace.to_screen(end + aim.rotated(-PI / 2.0 + PI * i / 8.0) * attack.reach))
	for i: int in 9:
		points.append(WorldSpace.to_screen(aim.rotated(PI / 2.0 + PI * i / 8.0) * attack.reach))
	return points


func _line(attack: AttackData, aim: Vector2, fraction: float) -> PackedVector2Array:
	var side: Vector2 = aim.orthogonal() * attack.width * 0.5
	var end: Vector2 = aim * attack.reach * fraction
	return PackedVector2Array([WorldSpace.to_screen(side), WorldSpace.to_screen(end + side), WorldSpace.to_screen(end - side), WorldSpace.to_screen(-side)])


func _sector(attack: AttackData, aim: Vector2, fraction: float) -> PackedVector2Array:
	var half: float = deg_to_rad(attack.arc_degrees) * 0.5
	var points: PackedVector2Array = PackedVector2Array([Vector2.ZERO])
	for i: int in 13:
		points.append(WorldSpace.to_screen(aim.rotated(lerpf(-half, half, i / 12.0)) * attack.reach * fraction))
	return points


func _draw() -> void:
	draw_colored_polygon(_outline, Color(COLOR, 0.18))
	draw_colored_polygon(_fill, Color(COLOR, 0.4))
	var closed: PackedVector2Array = _outline.duplicate()
	closed.append(_outline[0])
	draw_polyline(closed, Color(COLOR, 0.9), 2.5, true)
