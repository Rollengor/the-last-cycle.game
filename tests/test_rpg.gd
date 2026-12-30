extends TestCase
## Progression, items, crafting, trade and quests, without a world.


func test_experience_and_levels() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	var first: int = Progression.experience_needed(1)
	check(Progression.add_experience(hero, first - 1) == 0 and hero.level == 1, "just short")
	check(Progression.add_experience(hero, 1) == 1 and hero.level == 2 and hero.experience == 0, "level 2")
	check(hero.attribute_points == 2 and hero.skill_points == 2, "points given")
	check(Progression.add_experience(hero, 100000) == 14 and hero.level == 16 and hero.experience == 0, "capped at 16")


func test_attributes_and_equipment_change_stats() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	var base: Dictionary[StringName, float] = Stats.compute(hero)
	check(base[&"max_health"] == 100.0 and base[&"max_mana"] == 50.0 and base[&"physical_power"] == 1.0, "starting values")
	hero.attribute_points = 2
	check(Progression.raise_attribute(hero, &"vitality") and Progression.raise_attribute(hero, &"strength"), "raised")
	check(not Progression.raise_attribute(hero, &"agility"), "no points left")
	var raised: Dictionary[StringName, float] = Stats.compute(hero)
	check_near(raised[&"max_health"], 110.0, 0.001, "vitality")
	check_near(raised[&"physical_power"], 1.04, 0.001, "strength")
	hero.add(&"worn_sword", 1)
	check(Equipment.equip(hero, &"worn_sword"), "equipped")
	check_near(Stats.compute(hero)[&"physical_power"], 1.16, 0.001, "sword adds power")
	check(hero.count(&"worn_sword") == 0 and hero.owned(&"worn_sword") == 1, "moved out of the bag")
	Equipment.unequip(hero, &"weapon")
	check(hero.count(&"worn_sword") == 1 and not hero.equipment.has(&"weapon"), "back in the bag")


func test_level_requirement_and_set_bonus() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.add(&"living_root_sword", 1)
	hero.add(&"leather_armor", 1)
	check(Equipment.problem(hero, &"living_root_sword") == "PROBLEM_LEVEL", "too early")
	hero.level = 2
	Equipment.equip(hero, &"living_root_sword")
	check_near(Stats.compute(hero)[&"health_regen"], 0.3, 0.001, "one piece")
	Equipment.equip(hero, &"leather_armor")
	check_near(Stats.compute(hero)[&"health_regen"], 1.3, 0.001, "two pieces give the set bonus")


func test_skills_slots_and_respec() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	check(Progression.learn(hero, &"fireball") and hero.slots[0] == &"fireball", "first skill takes slot 1")
	check(not Progression.learn(hero, &"whirlwind"), "no points")
	hero.skill_points = 5
	check(Progression.learn(hero, &"sure_guard") and &"sure_guard" not in hero.slots, "passives take no slot")
	hero.equipment.erase(&"shield")
	check(Stats.compute(hero)[&"block"] == 0.0, "no block without a shield")
	hero.equipment[&"shield"] = &"wooden_shield"
	check_near(Stats.compute(hero)[&"block"], 0.45 + 0.005 * (hero.level - 1), 0.001, "shield, level and skill add up")
	var old: HeroState = HeroState.from_dict({"skills": {"quick_dodge": 2}})
	check(old.skills.get(&"sure_guard", 0) == 2 and old.equipment[&"shield"] == &"wooden_shield", "an old save gets a shield")
	Progression.learn(hero, &"whirlwind")
	Progression.assign(hero, 0, &"whirlwind")
	check(hero.slots[0] == &"whirlwind" and hero.slots[1] == &"fireball", "assigning swaps")
	Progression.assign(hero, 2, &"frost_nova")
	check(hero.slots[2] == &"", "cannot assign an unknown skill")
	check(Progression.learn(hero, &"fireball") and Progression.learn(hero, &"fireball"), "upgrades")
	check(not Progression.learn(hero, &"fireball"), "rank 3 is the maximum")
	check(not Progression.respec(hero), "needs coins")
	hero.coins = 100
	check(Progression.respec(hero), "respec")
	check(hero.skills.is_empty() and hero.skill_points == 6 and hero.coins == 80, "points returned for a fee")


func test_crafting_and_upgrading_a_worn_item() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 2
	var sword: RecipeData = Content.recipes[&"living_root_sword"]
	check(Crafting.problem(hero, sword) == "PROBLEM_MATERIALS", "no materials")
	hero.add(&"living_wood", 9)
	hero.add(&"root_core", 2)
	check(Crafting.problem(hero, sword) == "PROBLEM_COINS", "no coins")
	hero.coins = 70
	check(Crafting.craft(hero, sword), "crafted")
	check(hero.count(&"living_wood") == 4 and hero.coins == 40, "paid")
	Equipment.equip(hero, &"living_root_sword")
	check(Crafting.craft(hero, Content.recipes[&"living_root_sword_1"]), "upgraded while worn")
	check(hero.equipment[&"weapon"] == &"living_root_sword_1" and hero.owned(&"living_root_sword") == 0, "the new one is worn")


func test_trade() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	check(not Trade.buy(hero, &"health_potion"), "no coins")
	hero.coins = 30
	check(Trade.buy(hero, &"health_potion") and hero.coins == 5 and hero.count(&"health_potion") == 4, "bought")
	check(Trade.sell(hero, &"health_potion") and hero.coins == 15, "sold for a share")
	hero.add(&"sword_shard", 1)
	check(not Trade.sell(hero, &"sword_shard"), "quest items cannot be sold")


func test_quest_states_and_rewards() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	var intro: QuestData = Content.quests[&"heart_of_the_cycle"]
	var sword: QuestData = Content.quests[&"the_old_sword"]
	check(QuestLog.state(hero, sword) == QuestLog.State.LOCKED, "locked behind the intro")
	EventBus.npc_talked.emit(&"bran")
	check(QuestLog.state(hero, intro) == QuestLog.State.AVAILABLE, "events before accepting do not count")
	GameState.accept_quest(intro)
	EventBus.npc_talked.emit(&"bran")
	check(QuestLog.state(hero, intro) == QuestLog.State.READY, "ready")
	GameState.complete_quest(intro)
	check(QuestLog.state(hero, intro) == QuestLog.State.DONE and hero.coins == 15 and hero.experience == 30, "rewarded")
	GameState.complete_quest(intro)
	check(hero.coins == 15, "rewarded only once")
	hero.quests[&"the_first_seal"] = {"done": true, "progress": []}
	check(QuestLog.state(hero, sword) == QuestLog.State.AVAILABLE, "unlocked")
	hero.add(&"sword_shard", 3)
	GameState.accept_quest(sword)
	check(QuestLog.state(hero, sword) == QuestLog.State.READY, "items found earlier count")
	GameState.complete_quest(sword)
	check(hero.count(&"sword_shard") == 0 and hero.count(&"family_blade") == 1, "items exchanged")
	check(hero.level == 2, "experience levelled the hero")


func test_save_round_trip_and_recovery() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 3
	hero.coins = 42
	hero.skill_points = 3
	Progression.learn(hero, &"fireball")
	hero.add(&"worn_sword", 1)
	Equipment.equip(hero, &"worn_sword")
	GameState.accept_quest(Content.quests[&"wolves_at_the_door"])
	EventBus.place_reached.emit(&"wolf_clearing")
	hero.flags[&"seen"] = true
	hero.position = Vector2(3.5, 30.5)
	var expected: Dictionary = hero.to_dict()
	var path: String = GameState.save_path
	check(SaveService.write(path, hero) == OK, "written")
	check(SaveService.read(path).to_dict() == expected, "same state after loading")
	check(SaveService.write(path, hero) == OK, "written again, leaving a backup")
	var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
	file.store_string("{ broken")
	file.close()
	var recovered: HeroState = SaveService.read(path)
	check(recovered != null and recovered.to_dict() == expected, "recovered from the backup")
	SaveService.write(path, hero)
	check(SaveService.read(path + ".bak").to_dict() == expected, "a damaged file never replaces the backup")


func test_save_rejects_newer_and_fills_missing_fields() -> void:
	new_hero()
	var path: String = GameState.save_path
	for pair: Array in [['{"version": 99, "hero": {"level": 5}}', false], ['{"version": 1, "hero": {"level": 5, "items": {"gone": 2}}}', true]]:
		var file: FileAccess = FileAccess.open(path, FileAccess.WRITE)
		file.store_string(pair[0])
		file.close()
		var hero: HeroState = SaveService.read(path)
		check((hero != null) == pair[1], "usable: %s" % pair[1])
		if hero != null:
			check(hero.level == 5 and hero.items.is_empty() and hero.coins == 0, "defaults and unknown ids dropped")
