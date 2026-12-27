class_name Pickup
extends Node2D
## Loot on the ground. Flies to the player when close.

const MAGNET_RANGE: float = 1.8
const COLLECT_RANGE: float = 0.35
const SETTLE_TIME: float = 0.35

var item: ItemData
var count: int = 1
var _age: float = 0.0
var _speed: float = 0.0
var _icon: Sprite2D


static func create(item_data: ItemData, amount: int, ground: Vector2) -> Pickup:
	var pickup: Pickup = Pickup.new()
	pickup.item = item_data
	pickup.count = amount
	pickup.position = Iso.to_screen(ground)
	return pickup


func _ready() -> void:
	_icon = Sprite2D.new()
	_icon.texture = item.icon
	_icon.scale = Vector2.ONE * 44.0 / item.icon.get_width()
	add_child(_icon)


func _physics_process(delta: float) -> void:
	_age += delta
	_icon.position.y = -20.0 - absf(sin(_age * 3.0)) * 8.0
	if _age < SETTLE_TIME:
		return
	for member: Combatant in Combatant.members(Combatant.Team.PLAYER):
		var player: Player = member as Player
		var offset: Vector2 = player.ground_position - Iso.to_ground(position)
		if offset.length() <= COLLECT_RANGE:
			player.gain(item, count)
			queue_free()
			return
		if offset.length() <= MAGNET_RANGE:
			_speed += 20.0 * delta
			position += Iso.to_screen(offset.limit_length(_speed * delta))
