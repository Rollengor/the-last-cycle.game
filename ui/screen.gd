class_name Screen
extends PanelContainer
## A menu window: title, close button and content that is rebuilt after every change.

var menus: Menus
var body: VBoxContainer
var title_key: String
## False for windows that only their own buttons may close.
var closable: bool = true
## Share of the free space the window covers.
var cover: Vector2 = Vector2(0.92, 0.92)
var _queued: bool = false


func _ready() -> void:
	theme = UiTheme.get_theme()
	var column: VBoxContainer = VBoxContainer.new()
	column.add_theme_constant_override(&"separation", 12)
	add_child(column)
	var header: HBoxContainer = HBoxContainer.new()
	var title: Label = UiTheme.label(tr(title_key), 30, UiTheme.ACCENT)
	title.autowrap_mode = TextServer.AUTOWRAP_OFF
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(title)
	if closable:
		header.add_child(UiTheme.button(tr("MENU_CLOSE"), func() -> void: menus.back()))
	column.add_child(header)
	body = VBoxContainer.new()
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_theme_constant_override(&"separation", 10)
	column.add_child(body)
	EventBus.hero_changed.connect(refresh)
	_rebuild()


## Rebuilds later, so that a button is never removed while it reports its own press.
func refresh() -> void:
	if not _queued:
		_queued = true
		_rebuild.call_deferred()


func _rebuild() -> void:
	_queued = false
	for child: Node in body.get_children():
		body.remove_child(child)
		child.queue_free()
	build()


## Fills `body`. Overridden by each screen.
func build() -> void:
	pass


func row(children: Array[Control], separation: int = 12) -> HBoxContainer:
	var result: HBoxContainer = HBoxContainer.new()
	result.add_theme_constant_override(&"separation", separation)
	for child: Control in children:
		result.add_child(child)
	return result


func expanding(control: Control) -> Control:
	control.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return control


## A column that scrolls by dragging.
func scroll_list(parent: Control, stretch: float = 1.0) -> VBoxContainer:
	var scroll: ScrollContainer = ScrollContainer.new()
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.size_flags_stretch_ratio = stretch
	parent.add_child(scroll)
	var list: VBoxContainer = VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(list)
	return list


func columns(parent: Control) -> HBoxContainer:
	var result: HBoxContainer = HBoxContainer.new()
	result.size_flags_vertical = Control.SIZE_EXPAND_FILL
	result.add_theme_constant_override(&"separation", 16)
	parent.add_child(result)
	return result


func item_button(item: ItemData, text: String, pressed: Callable) -> Button:
	var button: Button = UiTheme.button(text, pressed)
	button.icon = item.icon
	button.expand_icon = true
	button.alignment = HORIZONTAL_ALIGNMENT_LEFT
	button.add_theme_constant_override(&"icon_max_width", 44)
	button.add_theme_color_override(&"font_color", UiTheme.RARITY[item.rarity])
	return button


static func modifier_text(stat: StringName, amount: float) -> String:
	var name_of_stat: String = TranslationServer.translate("STAT_" + String(stat).to_upper())
	var flat: bool = stat in [&"max_health", &"max_mana", &"health_regen", &"mana_regen"]
	var value: String = "%+.1f" % amount if stat in [&"health_regen", &"mana_regen"] else "%+d" % roundi(amount if flat else amount * 100.0)
	return "%s %s%s" % [name_of_stat, value, "" if flat else "%"]
