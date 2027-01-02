extends TestCase
## Sunhaven: its people, their errands and what lies in the gardens.


func _quest(id: StringName) -> QuestData:
	return Content.quests[id]


func _state(id: StringName) -> QuestLog.State:
	return QuestLog.state(GameState.hero, _quest(id))


func _npc(world: Zone, id: StringName) -> Npc:
	for node: Node in world.entities.get_children():
		if node is Npc and (node as Npc).data.id == id:
			return node
	return null


func _gathers(world: Zone, item: StringName) -> Array[GatherNode]:
	var result: Array[GatherNode] = []
	for node: Node in world.entities.get_children():
		if node is GatherNode and (node as GatherNode).data.item == item:
			result.append(node)
	return result


func test_the_five_of_sunhaven_answer() -> void:
	var world: Zone = await open_world(false, &"sunhaven")
	for id: StringName in [&"samira", &"idris", &"nura", &"yusuf", &"zaid"]:
		check(_npc(world, id) != null, "%s stands in the town" % id)
	check(Npc.marker(&"samira") == "!", "Samira has a task")
	GameState.accept_quest(_quest(&"the_day_that_stays"))
	for id: StringName in [&"idris", &"nura", &"yusuf"]:
		_npc(world, id).interact()
		tree.paused = false
		world.menus.close_all()
	check(_state(&"the_day_that_stays") == QuestLog.State.READY, "all three answered")
	GameState.complete_quest(_quest(&"the_day_that_stays"))
	check(_state(&"the_clockmakers_wheels") == QuestLog.State.AVAILABLE, "the engine is next")
	await close()


func test_the_main_road_of_the_gardens_ends_with_edward() -> void:
	var world: Zone = await open_world(false, &"sun_gardens")
	GameState.hero.quests[&"the_day_that_stays"] = {"done": true, "progress": {}}
	GameState.accept_quest(_quest(&"the_clockmakers_wheels"))
	GameState.accept_quest(_quest(&"stars_for_zaid"))
	var wheels: Array[GatherNode] = _gathers(world, &"brass_gear")
	var panes: Array[GatherNode] = _gathers(world, &"star_glass")
	check(wheels.size() == 3 and panes.size() == 3, "three wheels and three panes")
	for node: GatherNode in wheels + panes:
		node.interact()
	check(_state(&"stars_for_zaid") == QuestLog.State.READY, "the glass is gathered")
	GameState.complete_quest(_quest(&"the_clockmakers_wheels"))
	GameState.accept_quest(_quest(&"what_the_orrery_shows"))
	_gathers(world, &"orrery_drawing")[0].interact()
	GameState.hero.quests[&"what_the_orrery_shows"]["progress"]["1"] = 0
	QuestLog.record(GameState.hero, ObjectiveData.Type.TALK, &"edward")
	check(_state(&"what_the_orrery_shows") == QuestLog.State.READY, "Edward has seen it")
	GameState.complete_quest(_quest(&"what_the_orrery_shows"))
	check(DialogueScreen.greeting(Content.npcs[&"edward"])[0] == "NPC_EDWARD_ORRERY0", "and remembers")
	await close()


func test_summer_gear_is_a_set() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 11
	var plain: float = Stats.compute(hero)[&"crit_damage"]
	for id: StringName in [&"sun_blade", &"lion_mail"]:
		hero.add(id, 1)
		check(Equipment.equip(hero, id), "%s worn" % id)
	check_near(Stats.compute(hero)[&"crit_damage"] - plain, 0.25, 0.001, "two pieces")
	await close()
