class_name Stats
## The one place where level, attributes, equipment, passives and sets add up.
## Multipliers start at 1 in the base stats, and every source adds to them.


static func compute(hero: HeroState, buffs: Array[SkillData] = []) -> Dictionary[StringName, float]:
	var rules: ProgressionData = Content.progression
	var result: Dictionary[StringName, float] = rules.base_stats.duplicate()
	result[&"max_health"] += rules.health_per_level * (hero.level - 1)
	result[&"max_mana"] += rules.mana_per_level * (hero.level - 1)
	result[&"block"] += rules.block_per_level * (hero.level - 1)
	for attribute: StringName in HeroState.ATTRIBUTES:
		_add(result, rules.get(attribute), hero.attributes[attribute])
	var pieces: Dictionary[StringName, int] = {}
	for item: StringName in hero.equipment.values():
		var equipment: EquipmentData = Content.items[item] as EquipmentData
		_add(result, equipment.modifiers, 1)
		if equipment.set_id != &"":
			pieces[equipment.set_id] = pieces.get(equipment.set_id, 0) + 1
	for set_id: StringName in pieces:
		if pieces[set_id] >= Content.sets[set_id].pieces:
			_add(result, Content.sets[set_id].modifiers, 1)
	for id: StringName in hero.skills:
		var skill: SkillData = Content.skills[id]
		if skill.kind == SkillData.Kind.PASSIVE:
			_add(result, skill.modifiers, hero.skills[id])
	for skill: SkillData in buffs:
		_add(result, skill.modifiers, hero.skills.get(skill.id, 1))
	# Skill and training only count with a shield to use them on.
	result[&"block"] = minf(0.85, result[&"block"]) if hero.equipment.has(&"shield") else 0.0
	result[&"mana_cost"] = maxf(0.4, result[&"mana_cost"])
	result[&"damage_reduction"] = minf(0.75, result[&"damage_reduction"])
	result[&"evasion"] = minf(0.5, result[&"evasion"])
	return result


static func _add(into: Dictionary[StringName, float], modifiers: Dictionary, times: int) -> void:
	for stat: StringName in modifiers:
		assert(into.has(stat), "Unknown stat: %s" % stat)
		into[stat] += modifiers[stat] * times
