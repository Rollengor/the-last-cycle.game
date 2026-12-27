class_name Progression
## Experience, levels, attribute and skill points.


static func experience_needed(level: int) -> int:
	return Content.progression.xp_base + Content.progression.xp_growth * (level - 1)


## Returns the number of levels gained.
static func add_experience(hero: HeroState, amount: int) -> int:
	var rules: ProgressionData = Content.progression
	var gained: int = 0
	hero.experience += amount
	while hero.level < rules.max_level and hero.experience >= experience_needed(hero.level):
		hero.experience -= experience_needed(hero.level)
		hero.level += 1
		hero.attribute_points += rules.attribute_points_per_level
		hero.skill_points += rules.skill_points_per_level
		gained += 1
	if hero.level >= rules.max_level:
		hero.experience = 0
	return gained


static func raise_attribute(hero: HeroState, attribute: StringName) -> bool:
	if hero.attribute_points <= 0 or attribute not in HeroState.ATTRIBUTES:
		return false
	hero.attribute_points -= 1
	hero.attributes[attribute] += 1
	return true


static func learn(hero: HeroState, id: StringName) -> bool:
	var skill: SkillData = Content.skills[id]
	var rank: int = hero.skills.get(id, 0)
	if hero.skill_points <= 0 or rank >= skill.max_rank:
		return false
	hero.skill_points -= 1
	hero.skills[id] = rank + 1
	# A newly learned active skill takes the first free slot.
	if rank == 0 and skill.is_active() and &"" in hero.slots:
		hero.slots[hero.slots.find(&"")] = id
	return true


static func assign(hero: HeroState, slot: int, id: StringName) -> void:
	if id != &"" and (not hero.skills.has(id) or not Content.skills[id].is_active()):
		return
	var previous: int = hero.slots.find(id)
	if id != &"" and previous >= 0:
		hero.slots[previous] = hero.slots[slot]
	hero.slots[slot] = id


static func respec_cost(hero: HeroState) -> int:
	return Content.progression.respec_base_cost + Content.progression.respec_cost_per_level * (hero.level - 1)


static func can_respec(hero: HeroState) -> bool:
	var spent: int = hero.skills.size()
	for attribute: StringName in HeroState.ATTRIBUTES:
		spent += hero.attributes[attribute]
	return spent > 0 and hero.coins >= respec_cost(hero)


static func respec(hero: HeroState) -> bool:
	if not can_respec(hero):
		return false
	hero.coins -= respec_cost(hero)
	for attribute: StringName in HeroState.ATTRIBUTES:
		hero.attribute_points += hero.attributes[attribute]
		hero.attributes[attribute] = 0
	for id: StringName in hero.skills:
		hero.skill_points += hero.skills[id]
	hero.skills.clear()
	hero.slots.fill(&"")
	return true
