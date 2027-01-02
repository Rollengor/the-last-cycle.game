class_name CourtPillar
extends Node2D
## A pillar of the Sun Court, painted into the ground. It casts a shadow from the noon until it falls.

const GROUP: StringName = &"court_pillar"
const RUBBLE: String = "res://assets/topdown/world/rubble.png"

var _radius: float
var _body: StaticBody2D


static func create(ground: Vector2, radius: float) -> CourtPillar:
	var pillar: CourtPillar = CourtPillar.new()
	pillar.position = WorldSpace.to_screen(ground)
	pillar._radius = radius
	return pillar


func _ready() -> void:
	add_to_group(GROUP)
	z_index = -5
	_body = StaticBody2D.new()
	_body.collision_layer = WorldSpace.PHYSICS_SOLID
	_body.collision_mask = 0
	var shape: CollisionPolygon2D = CollisionPolygon2D.new()
	shape.polygon = WorldSpace.circle_polygon(_radius)
	_body.add_child(shape)
	add_child(_body)


## Down for as long as the hero stays in the zone.
func fall() -> void:
	remove_from_group(GROUP)
	remove_child(_body)
	_body.queue_free()
	var rubble: Sprite2D = Sprite2D.new()
	rubble.texture = load(RUBBLE)
	rubble.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	rubble.scale = Vector2.ONE * Zone.GROUND_SCALE
	add_child(rubble)
	EventBus.area_burst.emit(WorldSpace.to_ground(position), _radius * 1.5, Color(0.85, 0.68, 0.42))
