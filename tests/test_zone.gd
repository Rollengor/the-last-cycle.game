extends TestCase
## Travelling between zones, and what a zone keeps and forgets.


func _current() -> Zone:
	return tree.current_scene as Zone


## Frees the scene that Travel opened.
func _leave() -> void:
	if tree.current_scene != null:
		tree.current_scene.queue_free()
		await tree.process_frame
		await tree.process_frame


func test_travel_opens_the_zone_at_the_arrival() -> void:
	new_hero()
	Travel.go(&"test_valley", Vector2(8.5, 12.5))
	check(Travel.busy, "on the way")
	Travel.go(&"test_valley", Vector2(1.0, 1.0))
	check(await until(func() -> bool: return not Travel.busy, 600), "arrived")
	check(_current() != null and not tree.paused, "the zone is open and running")
	check(_current().player.ground_position.distance_to(Vector2(8.5, 12.5)) < 0.3, "at the arrival, and only the first journey counts")
	check(GameState.hero.zone == &"test_valley", "remembered")
	await _leave()


func test_a_road_can_be_closed_until_a_quest() -> void:
	var world: Zone = await open_world()
	var exit: ZoneExit = ZoneExit.new()
	exit.area = Rect2(8.0, 12.0, 1.0, 1.0)
	exit.zone = &"test_valley"
	exit.arrival = Vector2(12.5, 30.5)
	exit.quest = &"wolves_at_the_door"
	world.data = world.data.duplicate()
	world.data.exits = [exit] as Array[ZoneExit]
	var notices: Array[String] = []
	var listen: Callable = func(text: String) -> void: notices.append(text)
	EventBus.notice.connect(listen)
	world.player.ground_position = Vector2(8.5, 12.5)
	await steps(10)
	EventBus.notice.disconnect(listen)
	check(notices.size() == 1 and not Travel.busy, "refused once, got %s" % [notices])
	QuestLog.accept(GameState.hero, Content.quests[&"wolves_at_the_door"])
	await steps(2)
	check(Travel.busy, "open now")
	await close()
	await until(func() -> bool: return not Travel.busy, 600)
	check(_current().player.ground_position.distance_to(exit.arrival) < 0.3, "arrived")
	await _leave()


func test_saves_from_before_zones_keep_progress() -> void:
	new_hero()
	GameState.hero.level = 4
	var old: Dictionary = GameState.hero.to_dict()
	old.erase("zone")
	old["position"] = [8.5, 12.5]
	var hero: HeroState = HeroState.from_dict(old)
	check(hero.level == 4 and hero.zone == HeroState.START_ZONE, "progress stays, in the first zone")
	check(hero.position == Vector2.ZERO, "an old position means nothing there")
	old["zone"] = "nowhere"
	check(HeroState.from_dict(old).zone == HeroState.START_ZONE, "an unknown zone is replaced")


func test_enemies_come_back_only_out_of_sight() -> void:
	var world: Zone = await open_world()
	world.spawns_enemies = true
	world.player.ground_position = Vector2(8.5, 12.5)
	await steps(5)
	var enemies: Array[Combatant] = Combatant.members(Combatant.Team.ENEMY)
	check(not enemies.is_empty(), "the far ones appear")
	for enemy: Combatant in enemies:
		check(enemy.ground_position.distance_to(world.player.ground_position) > Zone.SPAWN_DISTANCE - 1.0, "%s is in sight" % enemy.ground_position)


func test_every_exit_leads_somewhere() -> void:
	for zone: ZoneData in Content.zones.values():
		check(zone.retreat == &"" or Content.zones.has(zone.retreat), "%s: unknown retreat" % zone.id)
		check("S" in "".join(zone.layout), "%s: no start" % zone.id)
		for path: String in zone.ground_paths():
			check(ResourceLoader.exists(path), "%s: no picture %s" % [zone.id, path])
		for exit: ZoneExit in zone.exits:
			check(Content.zones.has(exit.zone), "%s: exit to unknown %s" % [zone.id, exit.zone])
			check(exit.quest == &"" or Content.quests.has(exit.quest), "%s: unknown quest %s" % [zone.id, exit.quest])
			if not Content.zones.has(exit.zone):
				continue
			var there: ZoneData = Content.zones[exit.zone]
			var tile: String = there.tile(exit.arrival)
			check(tile != "" and not Zone.BLOCKED.contains(tile), "%s: arrives inside something in %s" % [zone.id, there.id])
			for back: ZoneExit in there.exits:
				check(not back.area.grow(0.5).has_point(exit.arrival), "%s: arrives in an exit of %s" % [zone.id, there.id])
