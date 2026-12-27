class_name CharacterScreen
extends Screen


func _init() -> void:
	title_key = "MENU_CHARACTER"


func build() -> void:
	var hero: HeroState = GameState.hero
	body.add_child(UiTheme.label(tr("CHARACTER_XP") % [hero.level, hero.experience, Progression.experience_needed(hero.level)]))
	body.add_child(UiTheme.label(tr("CHARACTER_POINTS") % hero.attribute_points, 22, UiTheme.ACCENT))
	var both: HBoxContainer = columns(body)
	var left: VBoxContainer = scroll_list(both)
	for attribute: StringName in HeroState.ATTRIBUTES:
		var label: Label = UiTheme.label("%s: %d" % [tr("ATTRIBUTE_" + String(attribute).to_upper()), hero.attributes[attribute]], 24)
		var plus: Button = UiTheme.button("+", _raise.bind(attribute), hero.attribute_points > 0)
		plus.name = String(attribute)
		left.add_child(row([expanding(label), plus]))
	var right: VBoxContainer = scroll_list(both)
	var stats: Dictionary[StringName, float] = menus.player.stats
	for stat: StringName in stats:
		var percent: bool = stat not in [&"max_health", &"max_mana", &"health_regen", &"mana_regen"]
		var value: String = "%.1f" % stats[stat] if stat in [&"health_regen", &"mana_regen"] else "%d" % roundi(stats[stat] * (100.0 if percent else 1.0))
		var name_label: Label = UiTheme.label(tr("STAT_" + String(stat).to_upper()), 18, UiTheme.DIM)
		right.add_child(row([expanding(name_label), Label.new()]))
		(right.get_child(-1).get_child(1) as Label).text = value + ("%" if percent else "")


func _raise(attribute: StringName) -> void:
	if Progression.raise_attribute(GameState.hero, attribute):
		GameState.changed()
