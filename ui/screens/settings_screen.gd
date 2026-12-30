class_name SettingsScreen
extends Screen

## Name of the setting to its lowest and highest value and step.
const RANGES: Dictionary[StringName, Vector3] = {
	&"volume": Vector3(0.0, 1.0, 0.05), &"music_volume": Vector3(0.0, 1.0, 0.05),
	&"effects_volume": Vector3(0.0, 1.0, 0.05), &"screen_shake": Vector3(0.0, 1.0, 0.1),
	&"stick_sensitivity": Vector3(0.7, 1.8, 0.05), &"aim_assist": Vector3(0.0, 60.0, 5.0),
}


func _init() -> void:
	title_key = "MENU_SETTINGS"


func build() -> void:
	var list: VBoxContainer = scroll_list(body)
	_build_languages(list)
	for key: StringName in RANGES:
		var slider: HSlider = HSlider.new()
		slider.min_value = RANGES[key].x
		slider.max_value = RANGES[key].y
		slider.step = RANGES[key].z
		slider.value = Settings.value(key)
		slider.custom_minimum_size = Vector2(0.0, 56.0)
		slider.value_changed.connect(func(value: float) -> void: Settings.set_value(key, value))
		var label: Label = UiTheme.label(tr("SETTING_" + String(key).to_upper()))
		label.custom_minimum_size.x = 280.0
		list.add_child(row([label, expanding(slider)]))
	_build_switch(list, &"show_fps")


func _build_switch(list: VBoxContainer, key: StringName) -> void:
	var on: bool = Settings.value(key) > 0.5
	var label: Label = UiTheme.label(tr("SETTING_" + String(key).to_upper()))
	label.custom_minimum_size.x = 280.0
	var button: Button = UiTheme.button(tr("SETTING_ON" if on else "SETTING_OFF"), func() -> void:
		Settings.set_value(key, 0.0 if on else 1.0)
		refresh())
	button.name = "switch_" + key
	list.add_child(row([label, expanding(button)]))


## Each language is named in itself, so that it can be found from any other.
func _build_languages(list: VBoxContainer) -> void:
	var label: Label = UiTheme.label(tr("SETTING_LANGUAGE"))
	label.custom_minimum_size.x = 280.0
	var choices: Array[Control] = [label]
	for code: String in Settings.LANGUAGES:
		var button: Button = UiTheme.button(Settings.LANGUAGES[code], _choose_language.bind(code), code != Settings.language())
		button.name = "language_" + code
		choices.append(expanding(button))
	list.add_child(row(choices))


func _choose_language(code: String) -> void:
	Settings.set_language(code)
	refresh()


func _exit_tree() -> void:
	Settings.store()
