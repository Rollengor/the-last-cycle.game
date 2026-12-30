class_name Hud
extends CanvasLayer
## Vitals, level, quest tracker, messages, touch controls and the defeat screen.

const MESSAGE_TIME: float = 2.0

var controls: TouchControls
var menu_button: Button
var tracker: Label
var minimap: Button
var portrait: Button
var restart_button: Button
var _player: Player
var _area: Control
var _health: ProgressBar
var _mana: ProgressBar
var _messages: VBoxContainer
var _experience: ProgressBar
var _level: Label
var boss_bar: ProgressBar
var _boss_name: Label
var _boss: Boss
var _menus: Menus
var _defeat: Control


func _init(player: Player, menus: Menus) -> void:
	_player = player
	_menus = menus


func _ready() -> void:
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_area)
	_area.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	controls = TouchControls.new(_player)
	_area.add_child(controls)
	_add_portrait()
	_health = _add_bar(Vector2(112.0, 22.0), Vector2(280.0, 24.0), Color("c8453b"))
	_mana = _add_bar(Vector2(112.0, 52.0), Vector2(220.0, 16.0), Color("3f7fc4"))
	_experience = _add_bar(Vector2(112.0, 74.0), Vector2(220.0, 8.0), Color("d9b44a"))
	_add_menu_button()
	_add_minimap()
	_messages = VBoxContainer.new()
	_messages.position = Vector2(24.0, 112.0)
	_messages.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_messages)
	_add_notice()
	_add_boss_bar()
	_area.add_child(FrameCounter.new())
	_build_defeat_screen()
	_player.health_changed.connect(_on_health_changed)
	_player.mana_changed.connect(func(current: float, maximum: float) -> void: _fill(_mana, current, maximum))
	_on_health_changed(_player.health, _player.max_health)
	_fill(_mana, _player.mana, _player.max_mana)
	EventBus.item_gained.connect(_on_item_gained)
	EventBus.notice.connect(_show_message)
	EventBus.leveled_up.connect(func(level: int) -> void: _show_message(tr("HUD_LEVEL_UP") % level))
	EventBus.hero_changed.connect(_update_progress)
	Settings.changed.connect(_update_progress)
	_update_progress()
	# A finger that was down when a menu opened will not report its release.
	_menus.opened.connect(controls.reset)
	get_viewport().size_changed.connect(_fit_safe_area)
	_fit_safe_area()


func _unhandled_input(event: InputEvent) -> void:
	if _defeat.visible and event.is_action_pressed(&"restart"):
		_restart()


## Keeps the interface clear of notches and rounded corners.
func _fit_safe_area() -> void:
	if not OS.has_feature("mobile"):
		return
	var window: Vector2 = Vector2(DisplayServer.window_get_size())
	var safe: Rect2 = Rect2(DisplayServer.get_display_safe_area())
	var factor: Vector2 = get_viewport().get_visible_rect().size / window
	_area.offset_left = maxf(0.0, safe.position.x) * factor.x
	_area.offset_top = maxf(0.0, safe.position.y) * factor.y
	_area.offset_right = -maxf(0.0, window.x - safe.end.x) * factor.x
	_area.offset_bottom = -maxf(0.0, window.y - safe.end.y) * factor.y


func _add_bar(at: Vector2, bar_size: Vector2, color: Color) -> ProgressBar:
	var bar: ProgressBar = ProgressBar.new()
	bar.show_percentage = false
	bar.position = at
	bar.custom_minimum_size = bar_size
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.add_theme_stylebox_override(&"background", _box(Color(0.1, 0.08, 0.07, 0.85), 2))
	bar.add_theme_stylebox_override(&"fill", _box(color, 0))
	_area.add_child(bar)
	return bar


func _box(color: Color, border: int) -> StyleBoxFlat:
	var box: StyleBoxFlat = StyleBoxFlat.new()
	box.bg_color = color
	box.set_corner_radius_all(5)
	box.set_border_width_all(border)
	box.border_color = Color(0.75, 0.65, 0.45)
	return box


func _fill(bar: ProgressBar, current: float, maximum: float) -> void:
	bar.max_value = maximum
	bar.value = current


func _add_notice() -> void:
	var notice: Label = Label.new()
	notice.text = "HUD_PLACEHOLDER"
	notice.modulate.a = 0.6
	notice.add_theme_font_size_override(&"font_size", 15)
	notice.add_theme_constant_override(&"outline_size", 5)
	notice.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_area.add_child(notice)
	notice.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 14)


## Shown from the moment a boss wakes until it falls. Grey while it is armoured.
func _add_boss_bar() -> void:
	boss_bar = _add_bar(Vector2.ZERO, Vector2(440.0, 18.0), Color("c8453b"))
	boss_bar.set_anchors_preset(Control.PRESET_CENTER_TOP)
	boss_bar.offset_left = -220.0
	boss_bar.offset_right = 220.0
	boss_bar.offset_top = 68.0
	boss_bar.offset_bottom = 86.0
	_boss_name = UiTheme.label("", 18)
	_boss_name.autowrap_mode = TextServer.AUTOWRAP_OFF
	_boss_name.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_boss_name.add_theme_constant_override(&"outline_size", 7)
	_boss_name.add_theme_color_override(&"font_outline_color", Color.BLACK)
	boss_bar.add_child(_boss_name)
	_boss_name.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE)
	_boss_name.offset_top = -30.0
	boss_bar.hide()
	EventBus.boss_engaged.connect(_on_boss_engaged)


func _on_boss_engaged(boss: Enemy) -> void:
	_boss = boss as Boss
	_boss_name.text = boss.data.name_key
	boss_bar.show()


func _process(_delta: float) -> void:
	if not boss_bar.visible:
		return
	if not is_instance_valid(_boss) or not _boss.is_alive():
		boss_bar.hide()
		return
	_fill(boss_bar, _boss.health, _boss.max_health)
	boss_bar.modulate = Color(0.6, 0.65, 0.7) if _boss.is_armoured() else Color.WHITE


func _build_defeat_screen() -> void:
	_defeat = ColorRect.new()
	(_defeat as ColorRect).color = Color(0.05, 0.02, 0.02, 0.65)
	add_child(_defeat)
	_defeat.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var column: VBoxContainer = VBoxContainer.new()
	column.add_theme_constant_override(&"separation", 28)
	var title: Label = Label.new()
	title.text = "HUD_DEAD"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override(&"font_size", 48)
	restart_button = Button.new()
	restart_button.text = "HUD_RESTART"
	restart_button.custom_minimum_size = Vector2(260.0, 84.0)
	restart_button.add_theme_font_size_override(&"font_size", 28)
	restart_button.pressed.connect(_restart)
	column.add_child(title)
	column.add_child(restart_button)
	_defeat.add_child(column)
	column.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	column.grow_horizontal = Control.GROW_DIRECTION_BOTH
	column.grow_vertical = Control.GROW_DIRECTION_BOTH
	_defeat.hide()


func _on_health_changed(current: float, maximum: float) -> void:
	_fill(_health, current, maximum)
	if current <= 0.0:
		controls.reset()
		_defeat.show()


func _on_item_gained(item: ItemData, count: int) -> void:
	_show_message(tr("HUD_GAINED") % [count, tr(item.name_key)])


func _update_progress() -> void:
	var hero: HeroState = GameState.hero
	_level.text = tr("HUD_LEVEL") % hero.level
	_fill(_experience, hero.experience, Progression.experience_needed(hero.level))
	tracker.text = ""
	for quest: QuestData in Content.quests.values():
		var state: QuestLog.State = QuestLog.state(hero, quest)
		if state != QuestLog.State.ACTIVE and state != QuestLog.State.READY:
			continue
		tracker.text = tr(quest.name_key)
		if state == QuestLog.State.READY:
			tracker.text += "\n" + tr("JOURNAL_RETURN") % tr(Content.npcs[quest.giver].name_key)
		else:
			for i: int in quest.objectives.size():
				tracker.text += "\n" + JournalScreen.objective_text(quest, i)
		# The main quest is tracked before any other.
		if quest.category == QuestData.Category.MAIN:
			break


func _add_portrait() -> void:
	portrait = Button.new()
	portrait.icon = load("res://assets/topdown/hero/portrait.png")
	portrait.expand_icon = true
	portrait.position = Vector2(20.0, 18.0)
	portrait.size = Vector2(80.0, 80.0)
	portrait.theme = UiTheme.get_theme()
	portrait.pressed.connect(func() -> void: _menus.open(CharacterScreen.new()))
	_area.add_child(portrait)
	_level = UiTheme.label("", 16, UiTheme.ACCENT)
	_level.autowrap_mode = TextServer.AUTOWRAP_OFF
	_level.add_theme_constant_override(&"outline_size", 6)
	_level.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_level.position = Vector2(28.0, 80.0)
	_area.add_child(_level)


func _add_menu_button() -> void:
	menu_button = UiTheme.button("II", func() -> void: _menus.open(PauseScreen.new()))
	menu_button.theme = UiTheme.get_theme()
	menu_button.custom_minimum_size = Vector2(72.0, 64.0)
	_area.add_child(menu_button)
	menu_button.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT, Control.PRESET_MODE_MINSIZE, 20)
	tracker = UiTheme.label("", 18)
	tracker.autowrap_mode = TextServer.AUTOWRAP_OFF
	tracker.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	tracker.add_theme_constant_override(&"outline_size", 7)
	tracker.add_theme_color_override(&"font_outline_color", Color.BLACK)
	tracker.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(tracker)
	tracker.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	tracker.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	tracker.offset_left = -20.0
	tracker.offset_right = -20.0
	tracker.offset_top = 144.0


## Left of the menu button. A touch opens the whole map.
func _add_minimap() -> void:
	if _menus.zone == null:
		return
	minimap = UiTheme.button("", func() -> void: _menus.open(MapScreen.new()))
	minimap.theme = UiTheme.get_theme()
	minimap.focus_mode = Control.FOCUS_NONE
	minimap.custom_minimum_size = Vector2(196.0, 116.0)
	_area.add_child(minimap)
	minimap.set_anchors_preset(Control.PRESET_TOP_RIGHT)
	minimap.offset_left = -308.0
	minimap.offset_right = -112.0
	minimap.offset_top = 16.0
	minimap.offset_bottom = 132.0
	var view: MapView = MapView.new(_menus.zone, _player, 4.0)
	minimap.add_child(view)
	view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT, Control.PRESET_MODE_MINSIZE, 4)


func _show_message(text: String) -> void:
	var label: Label = Label.new()
	label.text = text
	label.add_theme_font_size_override(&"font_size", 20)
	label.add_theme_constant_override(&"outline_size", 6)
	label.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_messages.add_child(label)
	var fade: Tween = label.create_tween()
	fade.tween_interval(MESSAGE_TIME)
	fade.tween_property(label, ^"modulate:a", 0.0, 0.4)
	fade.tween_callback(label.queue_free)


## Back to safety, keeping everything. The zone has already set where that is.
func _restart() -> void:
	EventBus.before_save.emit()
	Travel.go(GameState.hero.zone, Vector2.ZERO)
