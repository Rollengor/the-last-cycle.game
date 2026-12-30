extends TestCase
## What changes once the Ancient Root is at rest: Nature's Grasp, the crossing and the healed region.

const WON: StringName = &"defeated_ancient_root"


func _crossing() -> RootCrossing:
	for node: Node in tree.get_nodes_in_group(Interactable.GROUP):
		if node is RootCrossing:
			return node as RootCrossing
	return null


## True if the mesh leads from the start of the zone to the chest on the island.
func _island_reached(world: Zone) -> bool:
	var chest: Vector2 = WorldSpace.to_screen(Vector2(33.5, 4.5))
	var path: PackedVector2Array = NavigationServer2D.map_get_path(world.get_world_2d().navigation_map, world.player.position, chest, true)
	return not path.is_empty() and path[-1].distance_to(chest) < 80.0


func test_roots_wait_for_the_grasp() -> void:
	var world: Zone = await open_world(false, &"willowbrook")
	await steps(5)
	var crossing: RootCrossing = _crossing()
	check(crossing != null and crossing.can_interact(), "a knot of roots is there")
	check(not _island_reached(world), "the island is cut off")
	var notices: Array[String] = []
	var listen: Callable = func(text: String) -> void: notices.append(text)
	EventBus.notice.connect(listen)
	crossing.interact()
	EventBus.notice.disconnect(listen)
	check(not crossing.is_grown() and notices.size() == 1, "hands cannot loosen it, got %s" % [notices])
	GameState.hero.flags[WON] = true
	crossing.interact()
	check(crossing.is_grown() and not crossing.can_interact(), "grown")
	# The mesh follows a few frames later.
	check(await until(_island_reached.bind(world), 300), "the bridge leads to the island")
	var saved: HeroState = HeroState.from_dict(GameState.hero.to_dict())
	check(saved.flags.get(crossing.flag, false), "remembered")
	# A hero who saved on the bridge continues there.
	GameState.hero.position = Vector2(38.0, 5.5)
	check(world._is_walkable(GameState.hero.position), "the bridge is ground now")
	await close()


func test_the_hero_can_walk_onto_the_bridge() -> void:
	var world: Zone = await open_world(false, &"willowbrook")
	GameState.hero.flags[WON] = true
	_crossing().interact()
	await steps(5)
	world.player.ground_position = Vector2(40.4, 5.5)
	for i: int in 120:
		world.player.move_ground(Vector2(-3.0, 0.0), 1.0 / 60.0)
		await tree.physics_frame
	check(world.player.ground_position.x < 36.5, "across the water, at %s" % world.player.ground_position)
	await close()


func _enemies_of(world: Zone) -> Array[StringName]:
	var result: Array[StringName] = []
	for spawn: Zone.Spawn in world._spawns:
		if spawn.id not in result:
			result.append(spawn.id)
	return result


func test_a_healed_town_is_left_in_peace() -> void:
	var world: Zone = await open_world(false, &"willowbrook")
	check(&"corrupted_wolf" in _enemies_of(world) and &"mushroom_creature" in _enemies_of(world), "hunted before")
	check(not world.is_healed(), "not healed yet")
	await close()
	for quest_left: bool in [false, true]:
		new_hero()
		GameState.hero.zone = &"willowbrook"
		GameState.hero.flags[WON] = true
		if not quest_left:
			for quest: QuestData in Content.quests.values():
				GameState.hero.quests[quest.id] = {"done": true, "progress": {}}
		var healed: Zone = Zone.new()
		healed.spawns_enemies = false
		tree.root.add_child(healed)
		await steps(3)
		check(healed.is_healed(), "healed")
		if quest_left:
			check(_enemies_of(healed) == [&"corrupted_wolf"], "only what a quest asks for stays, got %s" % [_enemies_of(healed)])
		else:
			check(_enemies_of(healed).is_empty(), "nothing hunts near town, got %s" % [_enemies_of(healed)])
		_world = healed
		await close()


func test_people_speak_of_the_spring() -> void:
	new_hero()
	# The people of Springlands; the Ford waits for its own keeper to fall.
	for id: StringName in [&"edward", &"mira", &"bran", &"lina", &"tom", &"rowan"]:
		var npc: NpcData = Content.npcs[id]
		var before: PackedStringArray = DialogueScreen.greeting(npc)
		GameState.hero.flags[WON] = true
		var after: PackedStringArray = DialogueScreen.greeting(npc)
		GameState.hero.flags.erase(WON)
		check(after != before and after == PackedStringArray(["NPC_%s_HEALED" % str(npc.id).to_upper()]), "%s: %s" % [npc.id, after])


func test_victory_gives_the_seal_and_the_flowers() -> void:
	var world: Zone = await open_world(false, &"root_lair")
	var read: Array[String] = []
	var listen: Callable = func(find: FindData) -> void: read.append(find.text_key)
	EventBus.reading_requested.connect(listen)
	check(world.find_children("*", "Blossom", true, false).is_empty(), "nothing flowers yet")
	GameState.hero.quests[&"the_ancient_root"] = {"done": false, "progress": {}}
	world.player.ground_position = Vector2(28.5, 21.5)
	var boss: Boss = world.spawn_enemy(&"ancient_root", Vector2(28.5, 16.5)) as Boss
	await steps(3)
	boss.health = 1.0
	boss.phase = boss.boss.phases.size() - 1
	var hit: HitInfo = HitInfo.new()
	hit.amount = 50
	boss.receive_hit(hit)
	check(await until(func() -> bool: return read.size() == 2, 600), "two things to read, got %s" % [read])
	EventBus.reading_requested.disconnect(listen)
	# The last screen opened is on top.
	check(read == (["SEAL_LIFE_TEXT", "ANCIENT_ROOT_WORDS"] as Array[String]), "its words are read first, got %s" % [read])
	check(not world.find_children("*", "Blossom", true, false).is_empty(), "flowers come up")
	check(RootCrossing.has_grasp(), "the grasp is the hero's")
	var journal: JournalScreen = JournalScreen.new()
	world.menus.open(journal)
	await steps(2)
	check(journal.find_child("seal_ancient_root", true, false) != null, "the seal stays in the journal")
	await close()
