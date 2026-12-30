class_name UiTheme
## The one look of every menu, built in code until there is real art.

const PANEL: Color = Color(0.11, 0.09, 0.08, 0.97)
const BUTTON: Color = Color(0.24, 0.19, 0.14)
const BORDER: Color = Color(0.75, 0.65, 0.45)
const TEXT: Color = Color(0.94, 0.9, 0.82)
const DIM: Color = Color(0.65, 0.6, 0.52)
const ACCENT: Color = Color("ffd35c")
const BAD: Color = Color("ff7a66")
const RARITY: Array[Color] = [Color(0.94, 0.9, 0.82), Color("8fd36a"), Color("6cb6ff"), Color("c58bff"), Color("ffa63d")]

static var _theme: Theme


static func get_theme() -> Theme:
	if _theme != null:
		return _theme
	_theme = Theme.new()
	_theme.default_font_size = 20
	_theme.set_stylebox(&"panel", &"PanelContainer", box(PANEL, 2, 18))
	_theme.set_stylebox(&"normal", &"Button", box(BUTTON, 2, 10))
	_theme.set_stylebox(&"hover", &"Button", box(BUTTON.lightened(0.08), 2, 10))
	_theme.set_stylebox(&"pressed", &"Button", box(BUTTON.lightened(0.2), 2, 10))
	_theme.set_stylebox(&"disabled", &"Button", box(BUTTON.darkened(0.45), 1, 10))
	_theme.set_stylebox(&"focus", &"Button", StyleBoxEmpty.new())
	for type: StringName in [&"Button", &"Label"]:
		_theme.set_color(&"font_color", type, TEXT)
	_theme.set_color(&"font_disabled_color", &"Button", DIM.darkened(0.2))
	_theme.set_color(&"font_hover_color", &"Button", TEXT)
	_theme.set_color(&"font_pressed_color", &"Button", ACCENT)
	return _theme


static func box(color: Color, border: int, margin: float) -> StyleBoxFlat:
	var style: StyleBoxFlat = StyleBoxFlat.new()
	style.bg_color = color
	style.border_color = BORDER
	style.set_border_width_all(border)
	style.set_corner_radius_all(8)
	style.set_content_margin_all(margin)
	return style


static func label(text: String, size: int = 20, color: Color = TEXT) -> Label:
	var result: Label = Label.new()
	result.text = text
	result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	result.add_theme_font_size_override(&"font_size", size)
	result.add_theme_color_override(&"font_color", color)
	return result


## Buttons are at least 64 px high, to be comfortable for a thumb.
static func button(text: String, pressed: Callable, enabled: bool = true) -> Button:
	var result: Button = Button.new()
	result.text = text
	result.disabled = not enabled
	result.custom_minimum_size = Vector2(120.0, 64.0)
	# The click first: what is pressed may rebuild the screen.
	result.pressed.connect(func() -> void: Audio.play("button", -12.0))
	result.pressed.connect(pressed)
	return result
