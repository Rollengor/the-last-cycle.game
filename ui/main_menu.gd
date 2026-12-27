class_name MainMenu
extends Control

const WORLD: String = "res://world/prototype.tscn"

var buttons: VBoxContainer
var menus: Menus
var _message: Label
var _confirming: bool = false


func _ready() -> void:
	theme = UiTheme.get_theme()
	GameState.autosave = false
	var background: ColorRect = ColorRect.new()
	background.color = Color(0.07, 0.11, 0.08)
	add_child(background)
	background.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var center: CenterContainer = CenterContainer.new()
	add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var column: VBoxContainer = VBoxContainer.new()
	column.custom_minimum_size.x = 440.0
	column.add_theme_constant_override(&"separation", 16)
	center.add_child(column)
	var title: Label = UiTheme.label(tr("MENU_TITLE"), 60, UiTheme.ACCENT)
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(title)
	_message = UiTheme.label("", 18, UiTheme.BAD)
	_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(_message)
	buttons = VBoxContainer.new()
	buttons.add_theme_constant_override(&"separation", 12)
	column.add_child(buttons)
	var notice: Label = UiTheme.label(tr("HUD_PLACEHOLDER"), 15, UiTheme.DIM)
	notice.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	column.add_child(notice)
	menus = Menus.new()
	add_child(menus)
	_show_main()


## The Android back button leaves the game from the title, or closes a window first.
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_GO_BACK_REQUEST and menus != null and not menus.is_open():
		get_tree().quit()


func _show_main() -> void:
	_confirming = false
	_clear()
	if SaveService.exists(GameState.save_path):
		_add("MENU_CONTINUE", _continue)
	_add("MENU_NEW", _new_game)
	_add("MENU_SETTINGS", func() -> void: menus.open(SettingsScreen.new()))
	if not OS.has_feature("mobile"):
		_add("MENU_QUIT", func() -> void: get_tree().quit())


func _clear() -> void:
	for child: Node in buttons.get_children():
		buttons.remove_child(child)
		child.queue_free()


func _add(key: String, pressed: Callable) -> void:
	var button: Button = UiTheme.button(tr(key), pressed)
	button.name = key
	buttons.add_child(button)


func _continue() -> void:
	if GameState.load_game():
		_start.call_deferred()
	else:
		_message.text = tr("MENU_LOAD_FAILED")


func _new_game() -> void:
	if SaveService.exists(GameState.save_path) and not _confirming:
		_confirming = true
		_message.text = tr("MENU_OVERWRITE")
		(func() -> void:
			_clear()
			_add("MENU_OVERWRITE_YES", _new_game)
			_add("MENU_BACK", func() -> void:
				_message.text = ""
				_show_main.call_deferred())).call_deferred()
		return
	SaveService.erase(GameState.save_path)
	GameState.new_game()
	_start.call_deferred()


func _start() -> void:
	GameState.autosave = true
	GameState.save_game()
	get_tree().change_scene_to_file(WORLD)
