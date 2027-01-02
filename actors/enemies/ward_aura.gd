class_name WardAura
extends Node2D
## The ring of a light that shields others, and a thread of it to each one it shields.

const COLOR: Color = Color("6fd8ff")

var _giver: Enemy


func _init(giver: Enemy) -> void:
	_giver = giver
	z_index = -2


func _process(_delta: float) -> void:
	queue_redraw()


func _draw() -> void:
	if not _giver.is_alive():
		return
	var ring: PackedVector2Array = WorldSpace.circle_polygon(_giver.data.ward_radius, 40)
	draw_colored_polygon(ring, Color(COLOR, 0.16))
	ring.append(ring[0])
	draw_polyline(ring, Color(COLOR, 0.95), 3.0, true)
	for other: Combatant in Combatant.members(_giver.team):
		var enemy: Enemy = other as Enemy
		if enemy != null and enemy.ward_giver() == _giver:
			draw_line(Vector2.ZERO, enemy.position - _giver.position, Color(COLOR, 0.8), 3.0, true)
