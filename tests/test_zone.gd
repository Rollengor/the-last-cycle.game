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
	check(await until(func() -> bool: return not Travel.busy, 20000), "arrived")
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
	await until(func() -> bool: return not Travel.busy, 20000)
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
		check(ResourceLoader.exists(zone.ground), "%s: no picture %s" % [zone.id, zone.ground])
		for exit: ZoneExit in zone.exits:
			if exit.zone == &"":
				continue
			check(Content.zones.has(exit.zone), "%s: exit to unknown %s" % [zone.id, exit.zone])
			check(exit.quest == &"" or Content.quests.has(exit.quest), "%s: unknown quest %s" % [zone.id, exit.quest])
			if not Content.zones.has(exit.zone):
				continue
			var there: ZoneData = Content.zones[exit.zone]
			var tile: String = there.tile(exit.arrival)
			check(tile != "" and not Zone.BLOCKED.contains(tile), "%s: arrives inside something in %s" % [zone.id, there.id])
			for back: ZoneExit in there.exits:
				check(not back.area.grow(0.5).has_point(exit.arrival), "%s: arrives in an exit of %s" % [zone.id, there.id])


## Walks the navigation mesh, which is what enemies use, from the start of each zone.
func test_everything_in_every_zone_can_be_walked_to() -> void:
	for id: StringName in [&"willowbrook", &"old_forest", &"root_lair", &"crimson_ford", &"crimson_fields", &"scarecrow_field",
			&"frosthaven", &"frozen_lake", &"ice_ring", &"sunhaven", &"sun_gardens", &"sun_court",
			&"last_refuge", &"ash_wastes", &"aurex_hall"]:
		var world: Zone = await open_world(false, id)
		# With every crossing grown, once the first mesh is in place: a change made sooner is lost.
		await steps(30)
		GameState.hero.flags[&"defeated_ancient_root"] = true
		GameState.hero.flags[&"defeated_scarecrow_king"] = true
		GameState.hero.flags[&"defeated_solar_colossus"] = true
		GameState.hero.flags[&"defeated_aurex"] = true
		for node: Node in tree.get_nodes_in_group(Interactable.GROUP):
			if node is RootCrossing:
				(node as RootCrossing).interact()
			elif node is EchoWay:
				(node as EchoWay).interact()
			elif node is SunWay:
				(node as SunWay).interact()
		# The mesh follows a grown crossing a few frames later.
		await steps(30)
		var map: RID = world.get_world_2d().navigation_map
		var from: Vector2 = world.player.position
		# What lies over a gap is walked to from where Frost Step sets the hero down.
		var starts: Array[Vector2] = [from]
		for leap: Vector4 in world.data.leaps:
			starts.append(WorldSpace.to_screen(Vector2(leap.z, leap.w)))
		for node: Node in tree.get_nodes_in_group(Interactable.GROUP):
			var target: Interactable = node
			var ground: Vector2 = WorldSpace.to_ground(target.position)
			var near: float = INF
			for start: Vector2 in starts:
				var path: PackedVector2Array = NavigationServer2D.map_get_path(map, start, target.position, true)
				if not path.is_empty():
					near = minf(near, WorldSpace.to_ground(path[-1]).distance_to(ground))
			check(near <= target.reach, "%s: nothing leads to %s" % [id, ground])
		# Nor is an enemy's ground cut off.
		for y: int in world.data.layout.size():
			for x: int in world.data.layout[y].length():
				if Zone.ENEMIES.has(world.data.layout[y][x]):
					var home: Vector2 = WorldSpace.to_screen(Vector2(x + 0.5, y + 0.5))
					var short: float = INF
					for start: Vector2 in starts:
						var way: PackedVector2Array = NavigationServer2D.map_get_path(map, start, home, true)
						if not way.is_empty():
							short = minf(short, WorldSpace.to_ground(way[-1] - home).length())
					check(short <= 1.5, "%s: the enemy at %d,%d is cut off" % [id, x, y])
		for exit: ZoneExit in world.data.exits:
			var middle: Vector2 = WorldSpace.to_screen(exit.area.get_center())
			var path: PackedVector2Array = NavigationServer2D.map_get_path(map, from, middle, true)
			check(not path.is_empty() and path[-1].distance_to(middle) < 64.0, "%s: the exit to %s is cut off" % [id, exit.zone])
		await close()


func test_the_road_east_waits_for_the_root() -> void:
	new_hero()
	var road: ZoneExit = null
	for exit: ZoneExit in Content.zones[&"willowbrook"].exits:
		if exit.zone == &"crimson_ford":
			road = exit
	check(road != null and not road.is_open(GameState.hero), "closed at first")
	GameState.hero.flags[&"defeated_ancient_root"] = true
	check(road != null and road.is_open(GameState.hero), "open once the Root is at rest")


func test_the_road_north_waits_for_the_king() -> void:
	new_hero()
	var north: ZoneExit = null
	for exit: ZoneExit in Content.zones[&"crimson_fields"].exits:
		if exit.zone == &"frosthaven":
			north = exit
	check(north != null and not north.is_open(GameState.hero), "closed at first")
	GameState.hero.flags[&"defeated_scarecrow_king"] = true
	check(north.is_open(GameState.hero), "open once he is at rest")
	await close()


func test_the_road_to_sunhaven_waits_for_the_thaw() -> void:
	new_hero()
	var road: ZoneExit = null
	for exit: ZoneExit in Content.zones[&"frosthaven"].exits:
		if exit.zone == &"sunhaven":
			road = exit
	check(road != null and not road.is_open(GameState.hero), "closed at first")
	GameState.hero.flags[&"defeated_ice_king"] = true
	check(road != null and road.is_open(GameState.hero), "open once the winter is over")
	await close()


func test_the_road_to_the_refuge_waits_for_the_colossus() -> void:
	new_hero()
	var road: ZoneExit = null
	for exit: ZoneExit in Content.zones[&"sunhaven"].exits:
		if exit.zone == &"last_refuge":
			road = exit
	check(road != null and not road.is_open(GameState.hero), "closed at first")
	GameState.hero.flags[&"defeated_solar_colossus"] = true
	check(road != null and road.is_open(GameState.hero), "open once he rests")
	await close()


func test_the_eastern_sand_of_the_gardens_has_a_near_way_in() -> void:
	var world: Zone = await open_world(false, &"sun_gardens")
	await steps(5)
	var from: Vector2 = WorldSpace.to_screen(Vector2(53.0, 19.0))
	var to: Vector2 = WorldSpace.to_screen(Vector2(50.5, 13.5))
	var path: PackedVector2Array = NavigationServer2D.map_get_path(world.get_world_2d().navigation_map, from, to, true)
	var length: float = 0.0
	for i: int in path.size() - 1:
		length += WorldSpace.to_ground(path[i + 1] - path[i]).length()
	check(path[path.size() - 1].distance_to(to) < 60.0 and length < 14.0, "over the new bridge, %.1f m" % length)
	await close()


func test_the_sun_court_waits_for_its_quest() -> void:
	new_hero()
	for exit: ZoneExit in Content.zones[&"sunhaven"].exits:
		if exit.zone != &"sun_court":
			continue
		check(not exit.is_open(GameState.hero), "closed before Samira asks")
		GameState.hero.quests[&"the_unsetting_sun"] = {"done": false, "progress": {}}
		check(exit.is_open(GameState.hero), "and open after")
	await close()
