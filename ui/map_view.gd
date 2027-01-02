class_name MapView
extends Control
## The zone's ground picture made small, with the hero and the places worth walking to.

const REFRESH: float = 0.1
const NAMES: int = 16

var zone: ZoneData
var player: Player
## Screen pixels per metre along a side of the map. Zero fits the whole zone.
var scale_per_metre: float = 0.0
## Names of people and exits, for the large map.
var labelled: bool = false
var _texture: Texture2D
var _wait: float = 0.0


func _init(zone_data: ZoneData, hero: Player, pixels_per_metre: float = 0.0) -> void:
	zone = zone_data
	player = hero
	scale_per_metre = pixels_per_metre
	labelled = pixels_per_metre == 0.0
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	clip_contents = true
	_texture = load(zone_data.ground)


## Ground metres to pixels of this control.
func to_map(ground: Vector2) -> Vector2:
	return _transform() * ground


func _transform() -> Transform2D:
	var area: Vector2 = zone.size()
	var pixels: float = scale_per_metre
	var focus: Vector2 = player.ground_position
	if pixels == 0.0:
		pixels = minf(size.x / area.x, size.y / area.y)
		focus = area * 0.5
	var turned: Transform2D = Transform2D(0.0, Vector2.ONE * pixels, 0.0, Vector2.ZERO)
	turned.origin = size * 0.5 - turned * focus
	return turned


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		_wait = REFRESH
		queue_redraw()


func _draw() -> void:
	draw_set_transform_matrix(_transform())
	draw_texture_rect(_texture, Rect2(Vector2.ZERO, zone.size()), false)
	draw_set_transform_matrix(Transform2D.IDENTITY)
	for exit: ZoneExit in zone.exits:
		if exit.zone == &"":
			continue
		var at: Vector2 = to_map(exit.area.get_center())
		var color: Color = Color("bfe6ff") if exit.is_open(GameState.hero) else Color("8a8a8a")
		draw_rect(Rect2(at - Vector2(5.0, 5.0), Vector2(10.0, 10.0)), color)
		if labelled:
			_name(at, Content.zones[exit.zone].name_key)
	for place: Vector2 in wanted_places(zone):
		draw_circle(to_map(place), 7.0, UiTheme.ACCENT, false, 3.0)
	for node: Node in get_tree().get_nodes_in_group(Interactable.GROUP):
		var npc: Npc = node as Npc
		if npc == null:
			continue
		var at: Vector2 = to_map(WorldSpace.to_ground(npc.position))
		var mark: String = Npc.marker(npc.data.id)
		draw_circle(at, 4.0, Color("f0e2a0"))
		if mark != "":
			draw_string_outline(get_theme_default_font(), at + Vector2(-5.0, -4.0), mark, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 6, Color.BLACK)
			draw_string(get_theme_default_font(), at + Vector2(-5.0, -4.0), mark, HORIZONTAL_ALIGNMENT_LEFT, -1, 22, UiTheme.ACCENT)
		if labelled:
			_name(at, npc.data.name_key)
	var hero: Vector2 = to_map(player.ground_position)
	draw_circle(hero, 6.0, Color.BLACK)
	draw_circle(hero, 4.5, Color.WHITE)


func _name(at: Vector2, key: String) -> void:
	var font: Font = get_theme_default_font()
	var text: String = tr(key)
	var start: Vector2 = at + Vector2(-font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, NAMES).x * 0.5, 20.0)
	start.x = clampf(start.x, 2.0, maxf(2.0, size.x - font.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, NAMES).x - 2.0))
	draw_string_outline(font, start, text, HORIZONTAL_ALIGNMENT_LEFT, -1, NAMES, 6, Color.BLACK)
	draw_string(font, start, text, HORIZONTAL_ALIGNMENT_LEFT, -1, NAMES, UiTheme.TEXT)


## Places in this zone that an active quest asks the hero to reach.
static func wanted_places(data: ZoneData) -> Array[Vector2]:
	var result: Array[Vector2] = []
	for id: StringName in GameState.hero.quests:
		var quest: QuestData = Content.quests[id]
		for i: int in quest.objectives.size():
			var objective: ObjectiveData = quest.objectives[i]
			if objective.type == ObjectiveData.Type.REACH and data.places.has(objective.target) \
					and not QuestLog.is_done(GameState.hero, id) and QuestLog.progress(GameState.hero, quest, i) < objective.count:
				var place: Vector3 = data.places[objective.target]
				result.append(Vector2(place.x, place.y))
	return result
