class_name EndingScreen
extends Screen
## The choice at the Tree, asked twice, and then what came of it.

## The places the epilogue goes through, in order.
const PARTS: Array[String] = ["SPRING", "CRIMSON", "SILVER", "EMERALD", "ASH"]

var _asked: StringName


func _init() -> void:
	title_key = "ENDING_TITLE"
	cover = Vector2(0.72, 0.9)


func build() -> void:
	var list: VBoxContainer = scroll_list(body)
	var taken: StringName = TimeTree.ending()
	if taken != &"":
		EventBus.epilogue_shown.emit(true)
		var tag: String = "DAWN" if taken == TimeTree.DAWN else "ETERNITY"
		list.add_child(UiTheme.label("ENDING_%s_NAME" % tag, 30, UiTheme.ACCENT))
		for part: String in PARTS:
			list.add_child(UiTheme.label(tr("EPILOGUE_%s_%s" % [tag, part]), 24))
		list.add_child(UiTheme.label("ENDING_THE_END", 24, UiTheme.DIM))
		_button(list, "done", "ENDING_STAY", _stay)
	elif _asked != &"":
		var tag: String = "DAWN" if _asked == TimeTree.DAWN else "ETERNITY"
		list.add_child(UiTheme.label("ENDING_%s_NAME" % tag, 30, UiTheme.ACCENT))
		list.add_child(UiTheme.label(tr("ENDING_%s_ASK" % tag), 24))
		_button(list, "confirm", "ENDING_CONFIRM", _confirm)
		_button(list, "back", "MENU_BACK", _ask.bind(&""))
	else:
		list.add_child(UiTheme.label(tr("ENDING_INTRO"), 24))
		_button(list, "dawn", "ENDING_DAWN_NAME", _ask.bind(TimeTree.DAWN))
		_button(list, "eternity", "ENDING_ETERNITY_NAME", _ask.bind(TimeTree.ETERNITY))


func _exit_tree() -> void:
	if TimeTree.ending() != &"":
		EventBus.epilogue_shown.emit(false)


func _button(list: VBoxContainer, id: String, key: String, pressed: Callable) -> void:
	var button: Button = UiTheme.button(tr(key), pressed)
	button.name = id
	list.add_child(button)


func _ask(flag: StringName) -> void:
	_asked = flag
	refresh()


func _confirm() -> void:
	TimeTree.choose(_asked)
	refresh()


## Opens the place again, so that it shows what the choice made of it.
func _stay() -> void:
	var at: Vector2 = menus.player.ground_position
	menus.close_all()
	Travel.go(GameState.hero.zone, at)
