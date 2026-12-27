class_name CraftScreen
extends Screen

var npc: NpcData


func _init(data: NpcData) -> void:
	npc = data
	title_key = "CRAFT_TITLE"


func build() -> void:
	var hero: HeroState = GameState.hero
	body.add_child(UiTheme.label(tr("INVENTORY_COINS") % hero.coins, 22, UiTheme.ACCENT))
	var list: VBoxContainer = scroll_list(body)
	for recipe: RecipeData in Content.recipes.values():
		if recipe.station != npc.station:
			continue
		var item: ItemData = Content.items[recipe.output]
		var needs: PackedStringArray = PackedStringArray()
		for id: StringName in recipe.inputs:
			needs.append(tr("CRAFT_NEEDS") % [tr(Content.items[id].name_key), hero.owned(id), recipe.inputs[id]])
		if recipe.coins > 0:
			needs.append(tr("SHOP_PRICE") % recipe.coins)
		var problem: String = Crafting.problem(hero, recipe)
		if problem != "":
			needs.append(tr(problem))
		var button: Button = item_button(item, tr(item.name_key), func() -> void: pass)
		button.disabled = true
		button.add_theme_color_override(&"font_disabled_color", UiTheme.RARITY[item.rarity])
		button.custom_minimum_size.x = 340.0
		var make: Button = UiTheme.button(tr("CRAFT_MAKE"), func() -> void: GameState.craft(recipe), problem == "")
		make.name = "make_" + recipe.id
		var details: Label = UiTheme.label(", ".join(needs), 17, UiTheme.TEXT if problem == "" else UiTheme.DIM)
		list.add_child(row([button, expanding(details), make]))
