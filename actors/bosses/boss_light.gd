class_name BossLight
extends Node2D
## The light a boss throws: its turning ray, and everything its noon can see.

## Rays cast to find the shadows of the noon.
const RAYS: int = 180
const REACH: float = 20.0
const WARNING: Color = Color("ff5a3c")
const LIGHT: Color = Color(1.0, 0.86, 0.35)

var _lit: PackedVector2Array = PackedVector2Array()
var _ray: Vector2 = Vector2.ZERO
var _width: float = 0.0
var _progress: float = 0.0
var _burning: bool = false


func _init() -> void:
	z_index = -1
	hide()


## How far the light goes along a ground direction before stone stops it, in metres.
func clear_length(direction: Vector2, limit: float) -> float:
	var from: Vector2 = global_position
	var ray: PhysicsRayQueryParameters2D = PhysicsRayQueryParameters2D.create(
			from, from + WorldSpace.to_screen(direction * limit), WorldSpace.PHYSICS_SOLID)
	var met: Dictionary = get_world_2d().direct_space_state.intersect_ray(ray)
	return limit if met.is_empty() else WorldSpace.to_ground((met["position"] as Vector2) - from).length()


## True if no stone stands between here and a ground offset.
func sees(offset: Vector2) -> bool:
	return clear_length(offset.normalized(), offset.length()) >= offset.length() - 0.05


## Measures the shadows once: nothing that casts them moves while the noon gathers.
func gather_noon() -> void:
	_lit.clear()
	for i: int in RAYS:
		var direction: Vector2 = Vector2.from_angle(TAU * i / RAYS)
		_lit.append(WorldSpace.to_screen(direction * clear_length(direction, REACH)))
	_ray = Vector2.ZERO


func show_noon(progress: float, burning: bool) -> void:
	_progress = progress
	_burning = burning
	show()
	queue_redraw()


func show_ray(direction: Vector2, reach: float, width: float, progress: float, burning: bool) -> void:
	_lit.clear()
	_ray = direction * clear_length(direction, reach)
	_width = width
	_progress = progress
	_burning = burning
	show()
	queue_redraw()


func stop() -> void:
	_lit.clear()
	hide()


func _draw() -> void:
	if not _lit.is_empty():
		var color: Color = Color(LIGHT, 0.75) if _burning else Color(WARNING, 0.12 + 0.3 * _progress)
		# A fan of triangles in one call: the outline as a whole may touch itself.
		var points: PackedVector2Array = PackedVector2Array([Vector2.ZERO])
		points.append_array(_lit)
		var indices: PackedInt32Array = PackedInt32Array()
		for i: int in _lit.size():
			indices.append_array([0, i + 1, (i + 1) % _lit.size() + 1])
		RenderingServer.canvas_item_add_triangle_array(get_canvas_item(), indices, points, PackedColorArray([color]))
		return
	var side: Vector2 = _ray.normalized().orthogonal() * _width * 0.5
	var area: PackedVector2Array = PackedVector2Array([WorldSpace.to_screen(side), WorldSpace.to_screen(_ray + side),
			WorldSpace.to_screen(_ray - side), WorldSpace.to_screen(-side)])
	if _burning:
		draw_colored_polygon(area, Color(LIGHT, 0.85))
		draw_line(Vector2.ZERO, WorldSpace.to_screen(_ray), Color(1.0, 1.0, 0.95), _width * 16.0)
	else:
		draw_colored_polygon(area, Color(WARNING, 0.2 + 0.35 * _progress))
		area.append(area[0])
		draw_polyline(area, Color(WARNING, 0.9), 2.5, true)
