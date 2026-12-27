class_name MapScreen
extends Screen
## The whole of the current zone.


func _init() -> void:
	title_key = "MENU_MAP"


func build() -> void:
	title_key = menus.zone.name_key
	var view: MapView = MapView.new(menus.zone, menus.player)
	view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	body.add_child(view)
