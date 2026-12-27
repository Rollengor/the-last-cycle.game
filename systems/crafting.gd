class_name Crafting


## A translation key saying why it cannot be made, or an empty string.
static func problem(hero: HeroState, recipe: RecipeData) -> String:
	if hero.level < recipe.required_level:
		return "PROBLEM_LEVEL"
	for id: StringName in recipe.inputs:
		# A worn item can be upgraded without taking it off first.
		if hero.owned(id) < recipe.inputs[id]:
			return "PROBLEM_MATERIALS"
	if hero.coins < recipe.coins:
		return "PROBLEM_COINS"
	return ""


static func craft(hero: HeroState, recipe: RecipeData) -> bool:
	if problem(hero, recipe) != "":
		return false
	var worn_slot: StringName = &""
	for id: StringName in recipe.inputs:
		var missing: int = recipe.inputs[id] - mini(hero.count(id), recipe.inputs[id])
		hero.add(id, -(recipe.inputs[id] - missing))
		if missing > 0:
			worn_slot = hero.equipment.find_key(id)
			hero.equipment.erase(worn_slot)
	hero.coins -= recipe.coins
	hero.add(recipe.output, recipe.count)
	if worn_slot != &"" and Content.items[recipe.output].slot() == worn_slot:
		Equipment.equip(hero, recipe.output)
	return true
