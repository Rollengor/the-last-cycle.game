class_name Equipment
## Moving items between the bag and the three equipment slots.


## A translation key saying why the item cannot be worn, or an empty string.
static func problem(hero: HeroState, id: StringName) -> String:
	var item: EquipmentData = Content.items[id] as EquipmentData
	if item == null or hero.count(id) < 1:
		return "PROBLEM_CANNOT_WEAR"
	if hero.level < item.required_level:
		return "PROBLEM_LEVEL"
	return ""


static func equip(hero: HeroState, id: StringName) -> bool:
	if problem(hero, id) != "":
		return false
	var slot: StringName = Content.items[id].slot()
	unequip(hero, slot)
	hero.remove(id, 1)
	hero.equipment[slot] = id
	return true


static func unequip(hero: HeroState, slot: StringName) -> void:
	if hero.equipment.has(slot):
		hero.add(hero.equipment[slot], 1)
		hero.equipment.erase(slot)
