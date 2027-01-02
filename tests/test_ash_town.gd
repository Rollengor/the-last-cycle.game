extends TestCase
## The Last Refuge: its people, their errands and what lies in the wastes.


func _quest(id: StringName) -> QuestData:
	return Content.quests[id]


func _state(id: StringName) -> QuestLog.State:
	return QuestLog.state(GameState.hero, _quest(id))


func _npc(world: Zone, id: StringName) -> Npc:
	for node: Node in world.entities.get_children():
		if node is Npc and (node as Npc).data.id == id:
			return node
	return null


func test_the_four_of_the_refuge_answer() -> void:
	var world: Zone = await open_world(false, &"last_refuge")
	for id: StringName in [&"cyrus", &"hesta", &"vesper", &"taya"]:
		check(_npc(world, id) != null, "%s stands in the refuge" % id)
	check(Npc.marker(&"cyrus") == "!", "Cyrus has a question")
	GameState.accept_quest(_quest(&"the_one_who_stayed"))
	QuestLog.record(GameState.hero, ObjectiveData.Type.TALK, &"edward")
	check(_state(&"the_one_who_stayed") == QuestLog.State.READY, "Edward has been asked")
	GameState.complete_quest(_quest(&"the_one_who_stayed"))
	check(DialogueScreen.greeting(Content.npcs[&"edward"])[0] == "NPC_EDWARD_CYRUS0", "and remembers him")
	check(_state(&"what_was_given") == QuestLog.State.AVAILABLE, "then the splinters")
	await close()


func test_the_splinters_and_the_lantern_are_gathered() -> void:
	var world: Zone = await open_world(false, &"ash_wastes")
	GameState.hero.quests[&"the_one_who_stayed"] = {"done": true, "progress": {}}
	GameState.accept_quest(_quest(&"what_was_given"))
	GameState.accept_quest(_quest(&"ilvas_lantern"))
	for node: Node in world.entities.get_children():
		if node is GatherNode:
			(node as GatherNode).interact()
	check(_state(&"what_was_given") == QuestLog.State.READY, "three splinters")
	check(_state(&"ilvas_lantern") == QuestLog.State.READY, "and the lantern")
	await close()


func test_ember_gear_is_a_set() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 14
	var plain: float = Stats.compute(hero)[&"physical_power"]
	for id: StringName in [&"ash_blade", &"drake_mail"]:
		hero.add(id, 1)
		check(Equipment.equip(hero, id), "%s worn" % id)
	check_near(Stats.compute(hero)[&"physical_power"] - plain, 1.15, 0.001, "the blade and the pair")
	await close()
