class_name FrameCounter
extends Label
## Frame rate and the longest frame of the last second, when switched on in the settings.

const PERIOD: float = 1.0

var _time: float = 0.0
var _frames: int = 0
var _worst: float = 0.0
var _last: int = 0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_font_size_override(&"font_size", 18)
	add_theme_constant_override(&"outline_size", 6)
	add_theme_color_override(&"font_outline_color", Color.BLACK)
	set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	grow_horizontal = Control.GROW_DIRECTION_BOTH
	offset_top = 38.0
	Settings.changed.connect(_apply)
	_apply()


func _apply() -> void:
	visible = Settings.value(&"show_fps") > 0.5
	set_process(visible)
	_last = Time.get_ticks_usec()


## Uses the clock, because the delta that Godot reports is smoothed.
func _process(_delta: float) -> void:
	var now: int = Time.get_ticks_usec()
	var frame: float = (now - _last) / 1000000.0
	_last = now
	_time += frame
	_frames += 1
	_worst = maxf(_worst, frame)
	if _time >= PERIOD:
		text = "%d FPS   %.1f ms" % [roundi(_frames / _time), _worst * 1000.0]
		_time = 0.0
		_frames = 0
		_worst = 0.0
