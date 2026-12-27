class_name Hud
extends CanvasLayer
## Health, mana, loot messages, touch controls and the defeat screen.

const MESSAGE_TIME: float = 2.0

var controls: TouchControls
var restart_button: Button
var _player: Player
var _area: Control
var _health: ProgressBar
var _mana: ProgressBar
var _messages: VBoxContainer
var _defeat: Control


func _init(player: Player) -> void:
	_player = player


func _ready() -> void:
	_area = Control.new()
	_area.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_area)
	_area.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	controls = TouchControls.new(_player)
	_area.add_child(controls)
	_health = _add_bar(Vector2(24.0, 22.0), Vector2(300.0, 24.0), Color("c8453b"))
	_mana = _add_bar(Vector2(24.0, 52.0), Vector2(230.0, 16.0), Color("3f7fc4"))
	_messages = VBoxContainer.new()
	_messages.position = Vector2(24.0, 82.0)
	_messages.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_area.add_child(_messages)
	_add_notice()
	_build_defeat_screen()
	_player.health_changed.connect(_on_health_changed)
	_player.mana_changed.connect(func(current: float, maximum: float) -> void: _fill(_mana, current, maximum))
	_on_health_changed(_player.health, _player.max_health)
	_fill(_mana, _player.mana, _player.max_mana)
	EventBus.item_gained.connect(_on_item_gained)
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
	var label: Label = Label.new()
	label.text = tr("HUD_GAINED") % [count, tr(item.name_key)]
	label.add_theme_font_size_override(&"font_size", 20)
	label.add_theme_constant_override(&"outline_size", 6)
	label.add_theme_color_override(&"font_outline_color", Color.BLACK)
	_messages.add_child(label)
	var fade: Tween = label.create_tween()
	fade.tween_interval(MESSAGE_TIME)
	fade.tween_property(label, ^"modulate:a", 0.0, 0.4)
	fade.tween_callback(label.queue_free)


func _restart() -> void:
	get_tree().reload_current_scene()
