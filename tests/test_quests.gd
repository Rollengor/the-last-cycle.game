extends TestCase
## Finds, the map, and the roads that quests open.


func _find(id: StringName) -> Find:
	for node: Node in tree.get_nodes_in_group(Interactable.GROUP):
		if node is Find and (node as Find).data.id == id:
			return node
	return null


func test_a_chest_opens_once() -> void:
	var world: Zone = await open_world(false, &"old_forest")
	var chest: Find = _find(&"glade_chest")
	chest.interact()
	chest.interact()
	check(GameState.hero.coins == 60 and GameState.hero.count(&"root_core") == 2, "given once")
	check(not chest.can_interact(), "stays open")
	check(world.menus.stack.is_empty(), "nothing to read")


func test_pages_and_inscriptions_are_read_and_kept() -> void:
	var world: Zone = await open_world(false, &"old_forest")
	var page: Find = _find(&"page_chapel")
	page.interact()
	check(world.menus.top() is ReadScreen, "opens")
	check(not page.visible, "taken along")
	world.menus.close_all()
	var stone: Find = _find(&"inscription_chapel")
	stone.interact()
	world.menus.close_all()
	check(stone.can_interact(), "an inscription can be read again")
	var journal: JournalScreen = JournalScreen.new()
	world.menus.open(journal)
	await steps(2)
	check(journal.find_child("read_page_chapel", true, false) != null, "listed in the journal")
	world.menus.close_all()


func test_the_first_seal_opens_the_road_and_is_reached_at_the_gate() -> void:
	var world: Zone = await open_world(false, &"old_forest")
	var hero: HeroState = GameState.hero
	var north: ZoneExit = world.data.exits[1]
	check(not north.is_open(hero), "closed at first")
	QuestLog.accept(hero, Content.quests[&"heart_of_the_cycle"])
	hero.quests[&"heart_of_the_cycle"]["done"] = true
	GameState.accept_quest(Content.quests[&"the_first_seal"])
	check(north.is_open(hero), "open with the quest")
	check(MapView.wanted_places(world.data).size() == 1, "marked on the map")
	world.player.ground_position = Vector2(20.0, 28.5)
	await steps(5)
	check(QuestLog.state(hero, Content.quests[&"the_first_seal"]) == QuestLog.State.READY, "found the gate")
	check(MapView.wanted_places(world.data).is_empty(), "no longer marked")


func test_the_map_shows_the_hero_where_the_world_does() -> void:
	var world: Zone = await open_world(false, &"willowbrook")
	check(world.hud.minimap != null, "there is a minimap")
	var view: MapView = world.hud.minimap.get_child(0)
	var here: Vector2 = world.player.ground_position
	check(view.to_map(here).distance_to(view.size * 0.5) < 2.0, "the hero is in the middle")
	check(view.to_map(here + Vector2(1.0, -1.0)).x > view.to_map(here).x, "east on screen is east on the map")
	world.hud.minimap.pressed.emit()
	await steps(3)
	check(world.menus.top() is MapScreen, "a touch opens the whole map")
	world.menus.close_all()
