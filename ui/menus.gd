class_name Menus
extends CanvasLayer
## A stack of screens over a dimmed, paused game.

signal opened
signal closed

var player: Player
## The zone on screen, for the map.
var zone: ZoneData
var stack: Array[Screen] = []
var _shade: ColorRect
var _area: Control


func _init(hero: Player = null) -> void:
	player = hero
	layer = 10
	process_mode = Node.PROCESS_MODE_ALWAYS


func _ready() -> void:
	_shade = ColorRect.new()
	_shade.color = Color(0.03, 0.02, 0.02, 0.6)
	add_child(_shade)
	_shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_shade.hide()
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_area)
	_area.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	EventBus.dialogue_requested.connect(func(npc: NpcData) -> void: open(DialogueScreen.new(npc)))
	EventBus.reading_requested.connect(func(find: FindData) -> void: open(ReadScreen.new(find)))
	EventBus.travel_requested.connect(func(from: StringName) -> void: open(TravelScreen.new(from)))
	EventBus.ending_requested.connect(func() -> void: open(EndingScreen.new()))


func is_open() -> bool:
	return not stack.is_empty()


func top() -> Screen:
	return null if stack.is_empty() else stack.back()


func open(screen: Screen) -> void:
	var first: bool = stack.is_empty()
	if not first:
		stack.back().hide()
	screen.menus = self
	stack.append(screen)
	_area.add_child(screen)
	var free: Vector2 = (Vector2.ONE - screen.cover) * 0.5
	screen.anchor_left = free.x
	screen.anchor_right = 1.0 - free.x
	screen.anchor_top = free.y
	screen.anchor_bottom = 1.0 - free.y
	screen.offset_left = 0.0
	screen.offset_right = 0.0
	screen.offset_top = 0.0
	screen.offset_bottom = 0.0
	_shade.show()
	get_tree().paused = true
	if first:
		opened.emit()


## Closes the top screen.
func back() -> void:
	if stack.is_empty():
		return
	var screen: Screen = stack.pop_back()
	_area.remove_child(screen)
	screen.queue_free()
	if stack.is_empty():
		_shade.hide()
		get_tree().paused = false
		closed.emit()
	else:
		stack.back().show()
		stack.back().refresh()


func close_all() -> void:
	while is_open():
		back()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"pause") and player != null and player.is_alive():
		if not is_open():
			open(PauseScreen.new())
		elif stack.back().closable:
			back()
		get_viewport().set_input_as_handled()


## The Android back button.
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and not Travel.busy:
		if is_open() and stack.back().closable:
			back()
		elif not is_open() and player != null and player.is_alive():
			open(PauseScreen.new())


func _exit_tree() -> void:
	if is_open():
		get_tree().paused = false
