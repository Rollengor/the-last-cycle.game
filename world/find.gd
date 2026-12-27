class_name Find
extends Interactable
## A chest, page or inscription in the world. What was found stays found.

const ART: String = "res://assets/pilot/world/"

var data: FindData
var _sprite: Sprite2D


static func create(find: FindData, ground: Vector2) -> Find:
	var node: Find = Find.new()
	node.data = find
	node.position = Iso.to_screen(ground)
	node.prompt_key = "PROMPT_OPEN" if find.kind == FindData.Kind.CHEST else "PROMPT_READ"
	return node


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.centered = false
	add_child(_sprite)
	_show_state()


## An inscription can be read again; a chest opens once and a page is taken along.
func can_interact() -> bool:
	return data.kind == FindData.Kind.INSCRIPTION or not _is_found()


func interact() -> void:
	if not can_interact():
		return
	GameState.hero.flags[data.flag()] = true
	for item: StringName in data.items:
		GameState.give(item, data.items[item])
	if data.kind != FindData.Kind.CHEST:
		EventBus.reading_requested.emit(data)
	GameState.changed()
	_show_state()


func _is_found() -> bool:
	return GameState.hero.flags.get(data.flag(), false)


func _show_state() -> void:
	var art: String = "stone0"
	var drop: float = 28.0
	match data.kind:
		FindData.Kind.CHEST:
			art = "chest1" if _is_found() else "chest0"
			drop = 22.0
		FindData.Kind.PAGE:
			art = "journal0"
			drop = 15.0
			visible = not _is_found()
	_sprite.texture = load(ART + art + ".png")
	_sprite.offset = Vector2(-_sprite.texture.get_width() * 0.5, -_sprite.texture.get_height() + drop)
