extends Node
## Player preferences, kept apart from the save.

signal changed

const PATH: String = "user://settings.cfg"
const DEFAULTS: Dictionary[StringName, float] = {
	&"volume": 1.0, &"screen_shake": 1.0, &"stick_sensitivity": 1.15, &"aim_assist": 40.0,
	&"show_fps": 0.0, &"music_volume": 0.7, &"effects_volume": 1.0,
}

## Language code to its own name.
const LANGUAGES: Dictionary[String, String] = {"en": "English", "uk": "Українська"}

## The language the player chose, or empty to follow the device.
var chosen_language: String = ""
var _values: Dictionary[StringName, float] = DEFAULTS.duplicate()


func _ready() -> void:
	var file: ConfigFile = ConfigFile.new()
	if file.load(PATH) == OK:
		for key: StringName in DEFAULTS:
			_values[key] = file.get_value("settings", key, DEFAULTS[key])
		chosen_language = file.get_value("settings", "language", "")
	_apply_volume()
	_apply_language()


func language() -> String:
	if LANGUAGES.has(chosen_language):
		return chosen_language
	var device: String = OS.get_locale_language()
	return device if LANGUAGES.has(device) else "en"


func set_language(code: String) -> void:
	chosen_language = code
	_apply_language()
	changed.emit()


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
	file.set_value("settings", "language", chosen_language)
	var error: Error = file.save(PATH)
	if error != OK:
		push_error("Could not save settings: " + error_string(error))


func _apply_language() -> void:
	TranslationServer.set_locale(language())


func _apply_volume() -> void:
	_set_bus(&"Master", &"volume")
	_set_bus(&"Music", &"music_volume")
	_set_bus(&"Effects", &"effects_volume")


func _set_bus(bus: StringName, key: StringName) -> void:
	AudioServer.set_bus_volume_db(AudioServer.get_bus_index(bus), linear_to_db(maxf(0.0001, _values[key])))
