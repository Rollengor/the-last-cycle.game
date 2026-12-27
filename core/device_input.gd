class_name DeviceInput
extends Node
## Feeds keyboard and gamepad into the player's intent.

const ACTIONS: Array[StringName] = [
	&"attack", &"dodge", &"skill1", &"skill2", &"skill3", &"skill4", &"health_potion", &"mana_potion", &"interact",
]
const KEYS: Dictionary[StringName, Array] = {
	&"left": [KEY_A, KEY_LEFT], &"right": [KEY_D, KEY_RIGHT],
	&"up": [KEY_W, KEY_UP], &"down": [KEY_S, KEY_DOWN],
	&"attack": [KEY_J], &"dodge": [KEY_K, KEY_SPACE],
	&"skill1": [KEY_L], &"skill2": [KEY_I], &"skill3": [KEY_O], &"skill4": [KEY_P],
	&"health_potion": [KEY_H], &"mana_potion": [KEY_G], &"interact": [KEY_E],
	&"restart": [KEY_R], &"pause": [KEY_ESCAPE],
}
const PAD_BUTTONS: Dictionary[StringName, JoyButton] = {
	&"attack": JOY_BUTTON_X, &"dodge": JOY_BUTTON_A, &"skill1": JOY_BUTTON_Y, &"skill2": JOY_BUTTON_B,
	&"skill3": JOY_BUTTON_RIGHT_SHOULDER, &"skill4": JOY_BUTTON_DPAD_UP,
	&"health_potion": JOY_BUTTON_LEFT_SHOULDER, &"mana_potion": JOY_BUTTON_DPAD_DOWN,
	&"interact": JOY_BUTTON_DPAD_RIGHT, &"restart": JOY_BUTTON_START, &"pause": JOY_BUTTON_START,
}

var intent: PlayerIntent


static func register_actions() -> void:
	if InputMap.has_action(&"attack"):
		return
	for action: StringName in KEYS:
		InputMap.add_action(action, 0.2)
		for key: Key in KEYS[action]:
			var event: InputEventKey = InputEventKey.new()
			event.physical_keycode = key
			InputMap.action_add_event(action, event)
	for action: StringName in PAD_BUTTONS:
		var button: InputEventJoypadButton = InputEventJoypadButton.new()
		button.button_index = PAD_BUTTONS[action]
		InputMap.action_add_event(action, button)
	_add_axis(&"left", JOY_AXIS_LEFT_X, -1.0)
	_add_axis(&"right", JOY_AXIS_LEFT_X, 1.0)
	_add_axis(&"up", JOY_AXIS_LEFT_Y, -1.0)
	_add_axis(&"down", JOY_AXIS_LEFT_Y, 1.0)


static func _add_axis(action: StringName, axis: JoyAxis, value: float) -> void:
	var event: InputEventJoypadMotion = InputEventJoypadMotion.new()
	event.axis = axis
	event.axis_value = value
	InputMap.action_add_event(action, event)


func _init(player_intent: PlayerIntent) -> void:
	intent = player_intent
	register_actions()


func _physics_process(_delta: float) -> void:
	intent.device_move = Input.get_vector(&"left", &"right", &"up", &"down")


func _unhandled_input(event: InputEvent) -> void:
	for action: StringName in ACTIONS:
		if event.is_action_pressed(action):
			intent.press(action)
		elif event.is_action_released(action):
			intent.release(action)


func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT or what == NOTIFICATION_APPLICATION_PAUSED:
		intent.clear()
