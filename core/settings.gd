extends Node
## Player preferences, kept apart from the save.

signal changed

const PATH: String = "user://settings.cfg"
const DEFAULTS: Dictionary[StringName, float] = {
	&"volume": 1.0, &"screen_shake": 1.0, &"stick_sensitivity": 1.15, &"aim_assist": 40.0,
}

var _values: Dictionary[StringName, float] = DEFAULTS.duplicate()


func _ready() -> void:
	var file: ConfigFile = ConfigFile.new()
	if file.load(PATH) == OK:
		for key: StringName in DEFAULTS:
			_values[key] = file.get_value("settings", key, DEFAULTS[key])
	_apply_volume()


func value(key: StringName) -> float:
	return _values[key]


func set_value(key: StringName, to: float) -> void:
	_values[key] = to
	_apply_volume()
	changed.emit()


func store() -> void:
	var file: ConfigFile = ConfigFile.new()
	for key: StringName in _values:
		file.set_value("settings", key, _values[key])
	var error: Error = file.save(PATH)
	if error != OK:
		push_error("Could not save settings: " + error_string(error))


func _apply_volume() -> void:
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(0.0001, _values[&"volume"])))
