class_name GatherNode
extends Interactable
## A resource that can be picked up, and may grow back.

var data: GatherData
## Set for things that are taken only once per game.
var flag: StringName
var _wait: float = 0.0
var _sprite: Sprite2D


static func create(gather: GatherData, ground: Vector2, zone: StringName) -> GatherNode:
	var node: GatherNode = GatherNode.new()
	node.data = gather
	node.position = WorldSpace.to_screen(ground)
	node.prompt_key = "PROMPT_GATHER"
	node.flag = StringName("taken_%s_%s_%d_%d" % [zone, gather.id, floori(ground.x), floori(ground.y)])
	return node


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.texture = data.texture
	_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	add_child(_sprite)
	if data.respawn <= 0.0 and GameState.hero.flags.get(flag, false):
		queue_free()


func _process(delta: float) -> void:
	if _wait > 0.0:
		_wait -= delta
		if _wait <= 0.0:
			show()


func can_interact() -> bool:
	return visible and not is_queued_for_deletion()


func interact() -> void:
	if not can_interact():
		return
	hide()
	if data.respawn > 0.0:
		_wait = data.respawn
	else:
		GameState.hero.flags[flag] = true
		queue_free()
	GameState.give(data.item, data.count)
