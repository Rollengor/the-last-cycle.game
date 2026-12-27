class_name TouchControls
extends Control
## Floating joystick and action buttons. Every finger is tracked separately.

const STICK_RADIUS: float = 92.0
const KNOB_RADIUS: float = 38.0
const STICK_HOME: Vector2 = Vector2(170.0, -160.0)
## Part of the screen, from the left, where a touch starts the joystick.
const STICK_ZONE: float = 0.42
## Extra pixels around a button that still count as a press.
const TOUCH_MARGIN: float = 14.0
const FINGER_STICK: StringName = &"stick"
const NO_FINGER: int = -1


class ActionButton:
	var action: StringName
	var offset: Vector2
	var radius: float
	var icon: Texture2D
	var fingers: int = 0

	func _init(button_action: StringName, corner_offset: Vector2, button_radius: float, texture: Texture2D) -> void:
		action = button_action
		offset = corner_offset
		radius = button_radius
		icon = texture


## Multiplies the stick's response. Below 1 needs a longer pull, above 1 a shorter one.
var sensitivity: float = 1.15
var buttons: Array[ActionButton] = []
var _player: Player
var _intent: PlayerIntent
var _fingers: Dictionary[int, StringName] = {}
var _stick_base: Vector2
var _stick_knob: Vector2
var _stick_finger: int = NO_FINGER


func _init(player: Player) -> void:
	_player = player
	_intent = player.intent
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	var art: String = "res://assets/placeholders/ui/"
	buttons = [
		ActionButton.new(&"attack", Vector2(-120.0, -120.0), 68.0, load(art + "attack.png")),
		ActionButton.new(&"dodge", Vector2(-275.0, -90.0), 50.0, load(art + "dodge.png")),
		ActionButton.new(&"skill1", Vector2(-245.0, -225.0), 46.0, null),
		ActionButton.new(&"skill2", Vector2(-150.0, -270.0), 44.0, null),
		ActionButton.new(&"skill3", Vector2(-365.0, -180.0), 44.0, null),
		ActionButton.new(&"skill4", Vector2(-52.0, -248.0), 44.0, null),
		ActionButton.new(&"health_potion", Vector2(-70.0, -375.0), 40.0, Content.items[&"health_potion"].icon),
		ActionButton.new(&"mana_potion", Vector2(-165.0, -375.0), 40.0, Content.items[&"mana_potion"].icon),
		ActionButton.new(&"interact", Vector2(-380.0, -320.0), 44.0, load(art + "interact.png")),
	]


## The interact button only exists while there is something to interact with.
func is_shown(button: ActionButton) -> bool:
	return button.action != &"interact" or _player.focus != null


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


func button_center(button: ActionButton) -> Vector2:
	return size + button.offset


func stick_home() -> Vector2:
	return Vector2(0.0, size.y) + STICK_HOME


func reset() -> void:
	for finger: int in _fingers.keys():
		_lift(finger)


func _input(event: InputEvent) -> void:
	if event is InputEventScreenTouch:
		var touch: InputEventScreenTouch = event
		var at: Vector2 = touch.position - global_position
		if touch.pressed and not touch.canceled:
			_touch(touch.index, at)
		else:
			_lift(touch.index)
	elif event is InputEventScreenDrag:
		var drag: InputEventScreenDrag = event
		if drag.index == _stick_finger:
			_pull_stick(drag.position - global_position)


func _process(_delta: float) -> void:
	queue_redraw()


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		reset()


func _touch(finger: int, at: Vector2) -> void:
	if not _player.is_alive():
		return
	_lift(finger)
	for button: ActionButton in buttons:
		if is_shown(button) and at.distance_to(button_center(button)) <= button.radius + TOUCH_MARGIN:
			_fingers[finger] = button.action
			button.fingers += 1
			_intent.press(button.action)
			return
	if at.x <= size.x * STICK_ZONE and at.y >= size.y * 0.25 and _stick_finger == NO_FINGER:
		_fingers[finger] = FINGER_STICK
		_stick_finger = finger
		_stick_base = at
		_pull_stick(at)


func _lift(finger: int) -> void:
	if not _fingers.has(finger):
		return
	var role: StringName = _fingers[finger]
	_fingers.erase(finger)
	if role == FINGER_STICK:
		_stick_finger = NO_FINGER
		_intent.touch_move = Vector2.ZERO
		return
	_intent.release(role)
	for button: ActionButton in buttons:
		if button.action == role:
			button.fingers -= 1


func _pull_stick(at: Vector2) -> void:
	var pull: Vector2 = at - _stick_base
	# The base follows a finger that goes past the rim, so turning back responds at once.
	if pull.length() > STICK_RADIUS:
		_stick_base = at - pull.limit_length(STICK_RADIUS)
		pull = at - _stick_base
	_stick_knob = pull
	_intent.touch_move = (pull / STICK_RADIUS * sensitivity).limit_length(1.0)


func _draw() -> void:
	if not _player.is_alive():
		return
	var held: bool = _stick_finger != NO_FINGER
	var base: Vector2 = _stick_base if held else stick_home()
	draw_circle(base, STICK_RADIUS, Color(0.08, 0.07, 0.06, 0.35 if held else 0.22))
	draw_arc(base, STICK_RADIUS, 0.0, TAU, 48, Color(0.9, 0.8, 0.6, 0.55), 3.0, true)
	draw_circle(base + (_stick_knob if held else Vector2.ZERO), KNOB_RADIUS, Color(0.9, 0.8, 0.6, 0.7 if held else 0.4))
	for button: ActionButton in buttons:
		if is_shown(button):
			_draw_button(button)


func _draw_button(button: ActionButton) -> void:
	var center: Vector2 = button_center(button)
	var radius: float = button.radius * (0.93 if button.fingers > 0 else 1.0)
	var icon: Texture2D = button.icon
	var usable: bool = true
	var waiting: float = 0.0
	var count: int = -1
	if button.action.begins_with("skill"):
		var skill: SkillData = _player.skill_in(String(button.action).to_int() - 1)
		if skill == null:
			draw_arc(center, radius, 0.0, TAU, 40, Color(0.9, 0.8, 0.6, 0.25), 2.0, true)
			return
		icon = skill.icon
		usable = _player.mana >= _player.mana_cost(skill)
		waiting = _player.cooldown_share(skill)
	elif button.action.ends_with("potion"):
		count = GameState.hero.count(button.action)
		usable = count > 0
		waiting = _player.potion_cooldown_left / _player.potion_cooldown
	draw_circle(center, radius, Color(0.12, 0.1, 0.08, 0.75))
	var icon_size: Vector2 = Vector2.ONE * radius * 1.3
	draw_texture_rect(icon, Rect2(center - icon_size * 0.5, icon_size), false, Color.WHITE if usable else Color(0.5, 0.5, 0.6, 0.45))
	if waiting > 0.0:
		var pie: PackedVector2Array = PackedVector2Array([center])
		for i: int in 25:
			pie.append(center + Vector2.from_angle(-PI / 2.0 - TAU * waiting * i / 24.0) * radius)
		draw_colored_polygon(pie, Color(0.0, 0.0, 0.0, 0.6))
	draw_arc(center, radius, 0.0, TAU, 40, Color(0.9, 0.8, 0.6, 0.85), 3.0, true)
	if count >= 0:
		var at: Vector2 = center + Vector2(12.0, radius * 0.8)
		draw_string_outline(ThemeDB.fallback_font, at, str(count), HORIZONTAL_ALIGNMENT_LEFT, -1, 22, 8, Color.BLACK)
		draw_string(ThemeDB.fallback_font, at, str(count), HORIZONTAL_ALIGNMENT_LEFT, -1, 22)
