class_name Crown
extends Polygon2D
## A tree crown cut from the ground picture, drawn above whoever walks under it and faded while it
## hides the hero.

const FADED: float = 0.55
const FADE_SPEED: float = 3.0
const POINTS: int = 20

var _radius: Vector2


## Takes the crown in ground metres: centre (x, y) and radii (z, w).
static func create(picture: Texture2D, picture_scale: float, at: Vector4) -> Crown:
	var crown: Crown = Crown.new()
	crown.texture = picture
	crown.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	crown.scale = Vector2.ONE * picture_scale
	var centre: Vector2 = WorldSpace.to_screen(Vector2(at.x, at.y)) / picture_scale
	crown._radius = WorldSpace.to_screen(Vector2(at.z, at.w))
	var points: PackedVector2Array = PackedVector2Array()
	for i: int in POINTS:
		points.append(centre + Vector2.from_angle(TAU * i / POINTS) * (crown._radius / picture_scale))
	crown.polygon = points
	crown.uv = points
	crown.position = Vector2.ZERO
	crown.set_meta(&"centre", centre * picture_scale)
	return crown


func _process(delta: float) -> void:
	var goal: float = 1.0
	for player: Combatant in Combatant.members(Combatant.Team.PLAYER):
		if ((player.position - (get_meta(&"centre") as Vector2)) / _radius).length() < 1.2:
			goal = FADED
	if modulate.a != goal:
		modulate.a = move_toward(modulate.a, goal, FADE_SPEED * delta)
