class_name PauseScreen
extends Screen


func _init() -> void:
	title_key = "MENU_PAUSE"
	cover = Vector2(0.5, 0.96)


var _saved: bool = false


func build() -> void:
	var list: VBoxContainer = scroll_list(body)
	var entries: Array[Array] = [
		["MENU_RESUME", func() -> void: menus.back()],
		["MENU_CHARACTER", func() -> void: menus.open(CharacterScreen.new())],
		["MENU_INVENTORY", func() -> void: menus.open(InventoryScreen.new())],
		["MENU_SKILLS", func() -> void: menus.open(SkillScreen.new())],
		["MENU_JOURNAL", func() -> void: menus.open(JournalScreen.new())],
		["MENU_MAP", func() -> void: menus.open(MapScreen.new())],
		["MENU_SETTINGS", func() -> void: menus.open(SettingsScreen.new())],
		["MENU_SAVED" if _saved else "MENU_SAVE", _save],
		["MENU_TO_TITLE", _to_title],
	]
	# An iPhone app does not close itself.
	if not OS.has_feature("ios"):
		entries.append(["MENU_QUIT_GAME", _quit])
	# Two to a row, so that the way out is seen without scrolling.
	var grid: GridContainer = GridContainer.new()
	grid.columns = 2
	grid.add_theme_constant_override(&"h_separation", 12)
	grid.add_theme_constant_override(&"v_separation", 10)
	list.add_child(grid)
	for entry: Array in entries:
		var button: Button = UiTheme.button(tr(entry[0]), entry[1])
		button.name = entry[0]
		grid.add_child(expanding(button))


## Says so on the button, and stays in the game.
func _save() -> void:
	_saved = GameState.save_game()
	refresh()


func _to_title() -> void:
	_save_on_leaving()
	GameState.autosave = false
	# Taken now: closing the menus takes this screen out of the tree.
	var tree: SceneTree = get_tree()
	menus.close_all()
	tree.change_scene_to_file("res://ui/main_menu.tscn")


func _quit() -> void:
	_save_on_leaving()
	get_tree().quit()


func _save_on_leaving() -> void:
	if GameState.autosave:
		GameState.save_game()
