extends TestCase
## Crimson Ford: its people, their errands and what lies hidden around it.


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


func test_the_five_of_the_ford_are_there() -> void:
	var world: Zone = await open_world(false, &"crimson_ford")
	for id: StringName in [&"marta", &"osric", &"hanna", &"pete", &"nell"]:
		check(_npc(world, id) != null, "%s stands in the town" % id)
	await close()


func test_meeting_the_neighbours_opens_the_song() -> void:
	var world: Zone = await open_world(false, &"crimson_ford")
	check(Npc.marker(&"marta") == "!", "Marta has a task")
	check(_state(&"three_verses") == QuestLog.State.LOCKED, "one thing at a time")
	GameState.accept_quest(_quest(&"harvest_without_end"))
	for id: StringName in [&"osric", &"hanna", &"pete"]:
		_npc(world, id).interact()
		tree.paused = false
		world.menus.close_all()
	check(_state(&"harvest_without_end") == QuestLog.State.READY, "all three answered")
	GameState.complete_quest(_quest(&"harvest_without_end"))
	check(_state(&"three_verses") == QuestLog.State.AVAILABLE, "the song is next")
	await close()


func test_three_verses_and_the_ribbon_lie_in_the_fields() -> void:
	var world: Zone = await open_world(false, &"crimson_fields")
	var verses: Array[GatherNode] = _gathers(world, &"melody_fragment")
	var ribbons: Array[GatherNode] = _gathers(world, &"name_ribbon")
	check(verses.size() == 3 and ribbons.size() == 1, "three verses and one ribbon")
	GameState.hero.quests[&"harvest_without_end"] = {"done": true, "progress": {}}
	GameState.accept_quest(_quest(&"three_verses"))
	GameState.accept_quest(_quest(&"the_lost_name"))
	for node: GatherNode in verses + ribbons:
		node.interact()
	check(_state(&"three_verses") == QuestLog.State.READY and _state(&"the_lost_name") == QuestLog.State.READY, "gathered")
	GameState.complete_quest(_quest(&"three_verses"))
	check(GameState.hero.count(&"melody_fragment") == 0, "handed over")
	await close()


func test_harvest_gear_is_a_set() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 5
	var plain: float = Stats.compute(hero)[&"crit_chance"]
	for id: StringName in [&"harvest_coat", &"wicker_charm"]:
		hero.add(id, 1)
		check(Equipment.equip(hero, id), "%s worn" % id)
	check_near(Stats.compute(hero)[&"crit_chance"] - plain, 0.05, 0.001, "two pieces")
	await close()
