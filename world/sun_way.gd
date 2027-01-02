class_name SunWay
extends Interactable
## A dead sun crystal and what it holds shut: a bridge that has sunk, or a slab over a vault.
## Sunburst, taken from the keeper of the sun, lights the crystal and opens the way for good.

signal opened

const ART: String = "res://assets/topdown/world/"
## Whose defeat gives the hero the burst.
const KEEPER: StringName = &"solar_colossus"
const OPEN_TIME: float = 0.9

## The ground it closes or, for a bridge, crosses.
var area: Rect2
var flag: StringName
var bridge: bool = false
## What lies under a slab, out of reach until it moves.
var hidden_things: Array[Interactable] = []
var _crystal: Sprite2D
var _cover: Sprite2D
var _body: StaticBody2D


static func create(crystal: Vector2, ground: Rect2, is_bridge: bool, zone: StringName, index: int) -> SunWay:
	var node: SunWay = SunWay.new()
	node.area = ground
	node.bridge = is_bridge
	node.flag = flag_of(zone, index)
	node.position = WorldSpace.to_screen(crystal)
	node.reach = 1.4
	node.prompt_key = "PROMPT_SUNBURST"
	return node


static func flag_of(zone: StringName, index: int) -> StringName:
	return StringName("sun_%s_%d" % [zone, index])


## True once the hero can call the sun into a crystal.
static func has_burst() -> bool:
	return GameState.hero.flags.get((Content.enemies[KEEPER] as BossData).flag(), false)


func _ready() -> void:
	_crystal = _sprite("sun_crystal_lit" if is_open() else "sun_crystal")
	_cover = _sprite("sun_bridge" if bridge else "sun_slab")
	_cover.position = WorldSpace.to_screen(area.get_center()) - position
	_cover.scale = WorldSpace.to_screen(area.size) / _cover.texture.get_size()
	# Under everyone who walks on it.
	_cover.z_index = -5
	_cover.visible = bridge == is_open()
	if is_open():
		return
	_body = StaticBody2D.new()
	_body.collision_layer = WorldSpace.PHYSICS_WATER if bridge else WorldSpace.PHYSICS_SOLID
	_body.collision_mask = 0
	_body.position = WorldSpace.to_screen(area.get_center()) - position
	var shape: CollisionPolygon2D = CollisionPolygon2D.new()
	shape.polygon = WorldSpace.box_polygon(area.size)
	_body.add_child(shape)
	add_child(_body)


## Keeps a find out of reach while the slab lies over it.
func hide_thing(thing: Interactable) -> void:
	if is_open():
		return
	hidden_things.append(thing)
	thing.remove_from_group(Interactable.GROUP)
	thing.modulate.a = 0.0


func is_open() -> bool:
	return GameState.hero.flags.get(flag, false)


func can_interact() -> bool:
	return not is_open()


func interact() -> void:
	if not can_interact():
		return
	if not has_burst():
		EventBus.notice.emit(tr("NOTICE_CRYSTAL_DEAD"))
		return
	GameState.hero.flags[flag] = true
	GameState.changed()
	_crystal.texture = load(ART + "sun_crystal_lit.png")
	EventBus.area_burst.emit(WorldSpace.to_ground(position), 1.5, Color(1.0, 0.85, 0.3))
	remove_child(_body)
	_body.queue_free()
	var fade: Tween = create_tween()
	_cover.show()
	if bridge:
		_cover.modulate.a = 0.0
		fade.tween_property(_cover, ^"modulate:a", 1.0, OPEN_TIME)
	else:
		fade.tween_property(_cover, ^"modulate:a", 0.0, OPEN_TIME)
	for thing: Interactable in hidden_things:
		thing.add_to_group(Interactable.GROUP)
		thing.modulate.a = 1.0
	opened.emit()


func _sprite(art: String) -> Sprite2D:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.texture = load(ART + art + ".png")
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(sprite)
	return sprite
