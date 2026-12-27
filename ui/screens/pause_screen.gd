class_name PauseScreen
extends Screen


func _init() -> void:
	title_key = "MENU_PAUSE"
	cover = Vector2(0.5, 0.96)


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
		["MENU_TO_TITLE", _to_title],
	]
	for entry: Array in entries:
		list.add_child(UiTheme.button(tr(entry[0]), entry[1]))


func _to_title() -> void:
	if GameState.autosave:
		GameState.save_game()
	GameState.autosave = false
	menus.close_all()
	get_tree().change_scene_to_file("res://ui/main_menu.tscn")
