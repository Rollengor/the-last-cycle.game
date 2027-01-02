class_name SealGlow
extends Node2D
## The light standing on a seal of the floor.

const COLOR: Color = Color(1.0, 0.82, 0.35)
## Metres.
const RADIUS: float = 1.4

var _time: float = 0.0


static func create(ground: Vector2) -> SealGlow:
	var glow: SealGlow = SealGlow.new()
	glow.position = WorldSpace.to_screen(ground)
	return glow


func _init() -> void:
	z_index = -5


func _process(delta: float) -> void:
	_time += delta
	queue_redraw()


func _draw() -> void:
	var breath: float = 0.5 + 0.5 * sin(_time * 2.5)
	var ring: PackedVector2Array = WorldSpace.circle_polygon(RADIUS, 24)
	draw_colored_polygon(ring, Color(COLOR, 0.16 + 0.14 * breath))
	ring.append(ring[0])
	draw_polyline(ring, Color(COLOR, 0.55 + 0.4 * breath), 4.0, true)
