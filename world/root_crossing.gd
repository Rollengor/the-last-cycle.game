class_name RootCrossing
extends Interactable
## A knot of roots beside water that cannot be crossed. Nature's Grasp, taken from the keeper of
## the region, grows it into a bridge for good.

signal grown

const ART: String = "res://assets/topdown/world/"
## Whose defeat gives the hero the grasp.
const KEEPER: StringName = &"ancient_root"
const GROW_TIME: float = 0.7

## The ground the bridge covers, and the flag that remembers it.
var area: Rect2
var flag: StringName
var _knot: Sprite2D
var _bridge: Sprite2D
var _body: StaticBody2D


static func create(ground: Rect2, zone: StringName, index: int) -> RootCrossing:
	var node: RootCrossing = RootCrossing.new()
	node.area = ground
	node.flag = flag_of(zone, index)
	# The knot sits on the eastern bank.
	node.position = WorldSpace.to_screen(Vector2(ground.end.x, ground.get_center().y))
	node.reach = 1.4
	node.prompt_key = "PROMPT_GRASP"
	return node


static func flag_of(zone: StringName, index: int) -> StringName:
	return StringName("grown_%s_%d" % [zone, index])


## True once the hero can make roots grow.
static func has_grasp() -> bool:
	return GameState.hero.flags.get((Content.enemies[KEEPER] as BossData).flag(), false)


func _ready() -> void:
	_bridge = _sprite("root_bridge")
	_bridge.position = WorldSpace.to_screen(area.get_center()) - position
	# Under everyone who walks on it.
	_bridge.z_index = -5
	if is_grown():
		return
	_bridge.hide()
	_knot = _sprite("root_knot")
	_body = StaticBody2D.new()
	_body.collision_layer = WorldSpace.PHYSICS_WATER
	_body.collision_mask = 0
	_body.position = _bridge.position
	var shape: CollisionPolygon2D = CollisionPolygon2D.new()
	shape.polygon = WorldSpace.box_polygon(area.size)
	_body.add_child(shape)
	add_child(_body)


func is_grown() -> bool:
	return GameState.hero.flags.get(flag, false)


func can_interact() -> bool:
	return not is_grown()


func interact() -> void:
	if not can_interact():
		return
	if not has_grasp():
		EventBus.notice.emit(tr("NOTICE_ROOTS_TIGHT"))
		return
	GameState.hero.flags[flag] = true
	GameState.changed()
	_knot.queue_free()
	remove_child(_body)
	_body.queue_free()
	_bridge.show()
	_bridge.modulate.a = 0.0
	create_tween().tween_property(_bridge, ^"modulate:a", 1.0, GROW_TIME)
	grown.emit()


func _sprite(art: String) -> Sprite2D:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.texture = load(ART + art + ".png")
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(sprite)
	return sprite
