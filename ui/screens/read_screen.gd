class_name ReadScreen
extends Screen
## A journal page or an inscription.

var find: FindData


func _init(data: FindData) -> void:
	find = data
	title_key = data.name_key
	cover = Vector2(0.72, 0.8)


func build() -> void:
	scroll_list(body).add_child(UiTheme.label(tr(find.text_key), 24))
