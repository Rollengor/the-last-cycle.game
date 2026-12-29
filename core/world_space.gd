class_name WorldSpace
## The only place that converts between ground space (metres) and screen space (pixels).
## The world is seen straight from above.

## Screen pixels per metre of ground.
const PER_METRE: float = 48.0
const PHYSICS_SOLID: int = 1
const PHYSICS_WATER: int = 2


static func to_screen(ground: Vector2) -> Vector2:
	return ground * PER_METRE


static func to_ground(screen: Vector2) -> Vector2:
	return screen / PER_METRE


## Turns a stick direction on screen into a unit direction on the ground.
static func stick_to_ground(stick: Vector2) -> Vector2:
	return stick.normalized()


## Sprite sheet row for a ground direction, clockwise from east.
static func direction_row(ground_direction: Vector2, directions: int) -> int:
	return posmod(roundi(ground_direction.angle() / (TAU / directions)), directions)


## A ground circle as a screen polygon.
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
