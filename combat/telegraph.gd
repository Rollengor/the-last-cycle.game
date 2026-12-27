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


## The hit circle swept along the lunge.
func _area(attack: AttackData, aim: Vector2, fraction: float) -> PackedVector2Array:
	var end: Vector2 = aim * attack.lunge_speed * attack.active * fraction
	var points: PackedVector2Array = PackedVector2Array()
	for i: int in 9:
		points.append(Iso.to_screen(end + aim.rotated(-PI / 2.0 + PI * i / 8.0) * attack.reach))
	for i: int in 9:
		points.append(Iso.to_screen(aim.rotated(PI / 2.0 + PI * i / 8.0) * attack.reach))
	return points


func _draw() -> void:
	draw_colored_polygon(_outline, Color(COLOR, 0.18))
	draw_colored_polygon(_fill, Color(COLOR, 0.4))
	var closed: PackedVector2Array = _outline.duplicate()
	closed.append(_outline[0])
	draw_polyline(closed, Color(COLOR, 0.9), 2.5, true)
