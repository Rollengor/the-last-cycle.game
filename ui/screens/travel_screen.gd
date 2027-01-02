class_name TravelScreen
extends Screen
## Where a waystone can take the hero.

var _from: StringName


func _init(from: StringName = &"") -> void:
	_from = from
	title_key = "MENU_TRAVEL"
	cover = Vector2(0.5, 0.8)


func build() -> void:
	var list: VBoxContainer = scroll_list(body)
	var towns: Array[StringName] = Waystone.destinations(_from)
	if towns.is_empty():
		list.add_child(UiTheme.label("TRAVEL_NOWHERE", 22, UiTheme.DIM))
	for town: StringName in towns:
		var button: Button = UiTheme.button(tr(Content.zones[town].name_key), _go.bind(town))
		button.name = town
		list.add_child(button)


func _go(town: StringName) -> void:
	menus.close_all()
	Waystone.travel(town)
