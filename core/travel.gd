extends CanvasLayer
## Moves the hero between zones behind a black screen, loading the next zone in the background.

const WORLD: String = "res://world/zone.tscn"
const FADE: float = 0.25

## True from the start of a journey until the new zone is ready. Nothing may be saved or opened meanwhile.
var busy: bool = false
var _shade: ColorRect


func _ready() -> void:
	layer = 50
	process_mode = Node.PROCESS_MODE_ALWAYS
	_shade = ColorRect.new()
	_shade.color = Color.BLACK
	add_child(_shade)
	_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_shade.hide()


func _input(_event: InputEvent) -> void:
	if busy:
		get_viewport().set_input_as_handled()


## A zero position means the start of the zone.
func go(zone: StringName, ground: Vector2) -> void:
	if busy:
		return
	busy = true
	var tree: SceneTree = get_tree()
	tree.paused = true
	await _fade(1.0)
	# Held here until the zone uses them.
	var loaded: Array[Resource] = await _load(PackedStringArray([Content.zones[zone].ground]))
	GameState.hero.zone = zone
	GameState.hero.position = ground
	var error: Error = tree.change_scene_to_file(WORLD)
	if error != OK:
		push_error("Could not open a zone: " + error_string(error))
	await tree.scene_changed
	loaded.clear()
	tree.paused = false
	busy = false
	GameState.request_save()
	await _fade(0.0)


func _fade(to: float) -> void:
	_shade.modulate.a = 1.0 - to
	_shade.show()
	var tween: Tween = create_tween()
	tween.tween_property(_shade, ^"modulate:a", to, FADE)
	await tween.finished
	_shade.visible = busy


func _load(paths: PackedStringArray) -> Array[Resource]:
	var result: Array[Resource] = []
	for path: String in paths:
		ResourceLoader.load_threaded_request(path)
	for path: String in paths:
		while ResourceLoader.load_threaded_get_status(path) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			await get_tree().process_frame
		result.append(ResourceLoader.load_threaded_get(path))
	return result
