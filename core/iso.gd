class_name Iso
## The only place that converts between ground space (metres) and screen space (pixels).

const TILE: Vector2 = Vector2(128.0, 64.0)
const HALF: Vector2 = TILE * 0.5
## Screen pixels per metre of height.
const HEIGHT: float = 78.0
const PHYSICS_SOLID: int = 1
const PHYSICS_WATER: int = 2
## Screen pixels per metre when the world is seen from above.
const FLAT: float = 48.0

## True while the world is seen straight from above. Only the trial screen sets it, for now.
static var flat: bool = false


static func to_screen(ground: Vector2) -> Vector2:
	if flat:
		return ground * FLAT
	return Vector2((ground.x - ground.y) * HALF.x, (ground.x + ground.y) * HALF.y)


static func to_ground(screen: Vector2) -> Vector2:
	if flat:
		return screen / FLAT
	var a: float = screen.x / HALF.x
	var b: float = screen.y / HALF.y
	return Vector2(a + b, b - a) * 0.5


## The ground direction a surface faces, from its normal on screen. Normals do not convert like positions.
static func normal_to_ground(normal: Vector2) -> Vector2:
	return Vector2(normal.dot(to_screen(Vector2.RIGHT)), normal.dot(to_screen(Vector2.DOWN))).normalized()


## Turns a stick direction on screen into a unit direction on the ground.
static func stick_to_ground(stick: Vector2) -> Vector2:
	return to_ground(stick).normalized()


## Sprite sheet row for a ground direction: E, SE, S, SW, W, NW, N, NE on screen.
static func direction_row(ground_direction: Vector2) -> int:
	var turn: float = 0.0 if flat else PI / 4.0
	return posmod(roundi((ground_direction.angle() + turn) / (PI / 4.0)), 8)


## A ground circle as a screen polygon (an ellipse).
static func circle_polygon(radius: float, points: int = 12) -> PackedVector2Array:
	var result: PackedVector2Array = PackedVector2Array()
	for i: int in points:
		result.append(to_screen(Vector2.from_angle(TAU * i / points) * radius))
	return result


## A ground rectangle, centred on the origin, as a screen polygon.
static func box_polygon(size: Vector2) -> PackedVector2Array:
	var h: Vector2 = size * 0.5
	return PackedVector2Array([
		to_screen(Vector2(-h.x, -h.y)), to_screen(Vector2(h.x, -h.y)),
		to_screen(Vector2(h.x, h.y)), to_screen(Vector2(-h.x, h.y)),
	])
