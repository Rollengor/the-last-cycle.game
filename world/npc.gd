class_name Npc
extends Interactable
## A townsperson, with a marker when there is a quest to give or to report.

var data: NpcData
var _marker: Label


static func create(npc: NpcData, ground: Vector2) -> Npc:
	var node: Npc = Npc.new()
	node.data = npc
	node.position = Iso.to_screen(ground)
	node.reach = 1.6
	return node


func _ready() -> void:
	var shadow: Polygon2D = Polygon2D.new()
	shadow.polygon = Iso.circle_polygon(0.3, 20)
	shadow.color = Color(0.0, 0.0, 0.0, 0.28)
	shadow.z_index = -1
	add_child(shadow)
	var sprite: SheetSprite = SheetSprite.new()
	sprite.sheet_path = data.sheet_path
	sprite.row = 2
	add_child(sprite)
	var title: Label = _label(17, Vector2(-90.0, -119.0))
	title.text = data.name_key
	_marker = _label(40, Vector2(-90.0, -167.0))
	_marker.modulate = Color("ffd35c")
	EventBus.hero_changed.connect(_update_marker)
	_update_marker()


func interact() -> void:
	EventBus.npc_talked.emit(data.id)
	EventBus.dialogue_requested.emit(data)


func _label(font_size: int, at: Vector2) -> Label:
	var label: Label = Label.new()
	label.position = at
	label.size.x = 180.0
	label.pivot_offset = Vector2(90.0, float(font_size) * 1.4)
	label.scale = Vector2.ONE * FollowCamera.TEXT_SCALE
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override(&"font_size", font_size)
	label.add_theme_constant_override(&"outline_size", 7)
	label.add_theme_color_override(&"font_outline_color", Color(0.08, 0.05, 0.04))
	add_child(label)
	return label


func _update_marker() -> void:
	_marker.text = marker(data.id)


## "?" when there is a quest to report to this person, "!" when there is one to give.
static func marker(npc: StringName) -> String:
	var result: String = ""
	for quest: QuestData in Content.quests.values():
		if quest.giver != npc:
			continue
		match QuestLog.state(GameState.hero, quest):
			QuestLog.State.READY:
				return "?"
			QuestLog.State.AVAILABLE:
				result = "!"
	return result
