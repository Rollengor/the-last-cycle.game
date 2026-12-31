class_name EchoWay
extends Interactable
## A way that is remembered and not seen. Echo Sight, taken from the keeper of the region, opens it
## for good.

signal opened

const ART: String = "res://assets/topdown/world/echo_veil.png"
## Whose defeat gives the hero the sight.
const KEEPER: StringName = &"scarecrow_king"
const FADE_TIME: float = 0.9
## The faintest and the strongest the shimmer gets.
const SHIMMER: Vector2 = Vector2(0.75, 1.0)

## The ground it closes, and the flag that remembers it.
var area: Rect2
var flag: StringName
var _veil: Sprite2D
var _body: StaticBody2D
var _time: float = 0.0


static func create(ground: Rect2, zone: StringName, index: int) -> EchoWay:
	var node: EchoWay = EchoWay.new()
	node.area = ground
	node.flag = flag_of(zone, index)
	# It is reached from the east.
	node.position = WorldSpace.to_screen(Vector2(ground.end.x, ground.get_center().y))
	node.reach = 1.4
	node.prompt_key = "PROMPT_ECHO"
	return node


static func flag_of(zone: StringName, index: int) -> StringName:
	return StringName("echo_%s_%d" % [zone, index])


## True once the hero can see what is remembered.
static func has_sight() -> bool:
	return GameState.hero.flags.get((Content.enemies[KEEPER] as BossData).flag(), false)


func _ready() -> void:
	if is_open():
		return
	var centre: Vector2 = WorldSpace.to_screen(area.get_center()) - position
	_veil = Sprite2D.new()
	_veil.texture = load(ART)
	_veil.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_veil.position = centre
	# Over the roof that covers the room behind it.
	_veil.z_index = 1
	add_child(_veil)
	_body = StaticBody2D.new()
	_body.collision_layer = WorldSpace.PHYSICS_SOLID
	_body.collision_mask = 0
	_body.position = centre
	var shape: CollisionPolygon2D = CollisionPolygon2D.new()
	shape.polygon = WorldSpace.box_polygon(area.size)
	_body.add_child(shape)
	add_child(_body)


func _process(delta: float) -> void:
	if _veil != null and not is_open():
		_time += delta
		_veil.modulate.a = lerpf(SHIMMER.x, SHIMMER.y, 0.5 + 0.5 * sin(_time * 2.0))


func is_open() -> bool:
	return GameState.hero.flags.get(flag, false)


func can_interact() -> bool:
	return not is_open()


func interact() -> void:
	if not can_interact():
		return
	if not has_sight():
		EventBus.notice.emit(tr("NOTICE_ECHO_FAINT"))
		return
	GameState.hero.flags[flag] = true
	GameState.changed()
	remove_child(_body)
	_body.queue_free()
	create_tween().tween_property(_veil, ^"modulate:a", 0.0, FADE_TIME)
	opened.emit()
