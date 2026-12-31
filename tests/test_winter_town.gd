extends TestCase
## Frosthaven: its people, their errands and what lies by the lake.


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


func test_the_five_of_frosthaven_answer() -> void:
	var world: Zone = await open_world(false, &"frosthaven")
	for id: StringName in [&"ingrid", &"torvald", &"sigrun", &"eirik", &"liv"]:
		check(_npc(world, id) != null, "%s stands in the town" % id)
	check(Npc.marker(&"ingrid") == "!", "Ingrid has a task")
	GameState.accept_quest(_quest(&"a_town_that_does_not_age"))
	for id: StringName in [&"torvald", &"sigrun", &"liv"]:
		_npc(world, id).interact()
		tree.paused = false
		world.menus.close_all()
	check(_state(&"a_town_that_does_not_age") == QuestLog.State.READY, "all three answered")
	GameState.complete_quest(_quest(&"a_town_that_does_not_age"))
	check(_state(&"what_the_ruins_remember") == QuestLog.State.AVAILABLE, "the ruins are next")
	await close()


func test_the_tablet_and_the_doll_lie_by_the_lake() -> void:
	var world: Zone = await open_world(false, &"frozen_lake")
	var pieces: Array[GatherNode] = _gathers(world, &"tablet_shard")
	var dolls: Array[GatherNode] = _gathers(world, &"frozen_doll")
	check(pieces.size() == 3 and dolls.size() == 1, "three pieces and one doll")
	GameState.hero.quests[&"a_town_that_does_not_age"] = {"done": true, "progress": {}}
	GameState.accept_quest(_quest(&"what_the_ruins_remember"))
	GameState.accept_quest(_quest(&"a_doll_in_the_ice"))
	for node: GatherNode in pieces + dolls:
		node.interact()
	check(_state(&"what_the_ruins_remember") == QuestLog.State.READY and _state(&"a_doll_in_the_ice") == QuestLog.State.READY, "gathered")
	GameState.complete_quest(_quest(&"what_the_ruins_remember"))
	check(DialogueScreen.greeting(Content.npcs[&"edward"])[0] == "NPC_EDWARD_TABLET0", "Edward has something to say")
	await close()


func test_winter_gear_is_a_set() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 8
	var plain: float = Stats.compute(hero)[&"heavy_power"]
	for id: StringName in [&"frost_blade", &"pelt_coat"]:
		hero.add(id, 1)
		check(Equipment.equip(hero, id), "%s worn" % id)
	check_near(Stats.compute(hero)[&"heavy_power"] - plain, 0.15, 0.001, "two pieces")
	await close()
