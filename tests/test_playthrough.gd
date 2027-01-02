extends TestCase
## The main road of Springlands, from a new game to the talk with Edward after the Root, travelling
## by its exits.


func _zone() -> Zone:
	return tree.current_scene as Zone


func _go_through(to: StringName) -> void:
	for exit: ZoneExit in _zone().data.exits:
		if exit.zone == to:
			_zone().player.ground_position = exit.area.get_center()
	check(await until(func() -> bool: return Travel.busy, 120), "the road to %s is open" % to)
	await until(func() -> bool: return not Travel.busy, 20000)
	await steps(3)
	check(GameState.hero.zone == to and _zone() != null, "arrived in %s" % to)


func _talk(npc: StringName) -> void:
	EventBus.npc_talked.emit(npc)


func _reach(place: StringName) -> void:
	var at: Vector3 = _zone().data.places[place]
	_zone().player.ground_position = Vector2(at.x, at.y)
	await steps(3)


func _quest(id: StringName) -> QuestLog.State:
	return QuestLog.state(GameState.hero, Content.quests[id])


func test_from_a_new_game_to_the_end_of_the_region() -> void:
	new_hero()
	Travel.go(&"willowbrook", Vector2.ZERO)
	await until(func() -> bool: return not Travel.busy, 20000)
	await steps(3)

	GameState.accept_quest(Content.quests[&"heart_of_the_cycle"])
	_talk(&"bran")
	check(_quest(&"heart_of_the_cycle") == QuestLog.State.READY, "Bran was found")
	GameState.complete_quest(Content.quests[&"heart_of_the_cycle"])
	GameState.accept_quest(Content.quests[&"the_first_seal"])

	await _go_through(&"old_forest")
	await _reach(&"root_gate")
	check(_quest(&"the_first_seal") == QuestLog.State.READY, "the lair was found")
	await _go_through(&"willowbrook")
	GameState.complete_quest(Content.quests[&"the_first_seal"])
	GameState.accept_quest(Content.quests[&"the_ancient_root"])

	await _go_through(&"old_forest")
	await _go_through(&"root_lair")
	var world: Zone = _zone()
	world.player.max_health = 10000.0
	world.player.health = 10000.0
	var boss: Boss = null
	await until(func() -> bool: return not Combatant.members(Combatant.Team.ENEMY).is_empty(), 120)
	for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY):
		if enemy is Boss:
			boss = enemy as Boss
	check(boss != null, "the Root is at home")
	if boss != null:
		world.player.ground_position = boss.ground_position + Vector2(0.0, 5.0)
		await steps(5)
		for i: int in 600:
			if not boss.is_alive():
				break
			for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY).duplicate():
				var hit: HitInfo = HitInfo.new()
				hit.amount = 500
				enemy.receive_hit(hit)
			await tree.physics_frame
		check(not boss.is_alive(), "the Root is at rest")
		await steps(120)
		while world.menus.is_open():
			world.menus.back()
		check(_quest(&"the_ancient_root") == QuestLog.State.READY, "Edward waits to hear it")
		await _go_through(&"old_forest")
		await _go_through(&"willowbrook")
		GameState.complete_quest(Content.quests[&"the_ancient_root"])
		check(_quest(&"the_ancient_root") == QuestLog.State.DONE and _zone().is_healed(), "the region is healed")
		check(RootCrossing.has_grasp(), "and Nature's Grasp is the hero's")
	tree.current_scene.queue_free()
	await tree.process_frame
	await close()


func test_the_kings_song_from_the_ford_and_back() -> void:
	new_hero()
	for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end", &"three_verses"]:
		GameState.hero.quests[id] = {"done": true, "progress": {}}
	GameState.hero.flags[&"defeated_ancient_root"] = true
	Travel.go(&"crimson_ford", Vector2.ZERO)
	await until(func() -> bool: return not Travel.busy, 20000)
	await steps(3)
	GameState.accept_quest(Content.quests[&"the_kings_song"])

	await _go_through(&"scarecrow_field")
	var world: Zone = _zone()
	world.player.max_health = 10000.0
	world.player.health = 10000.0
	var boss: Boss = null
	await until(func() -> bool: return not Combatant.members(Combatant.Team.ENEMY).is_empty(), 120)
	for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY):
		if enemy is Boss:
			boss = enemy as Boss
	check(boss != null, "the King is in his field")
	if boss != null:
		world.player.ground_position = boss.ground_position + Vector2(6.0, 0.0)
		await steps(5)
		for i: int in 600:
			if not boss.is_alive():
				break
			for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY).duplicate():
				var hit: HitInfo = HitInfo.new()
				hit.amount = 500
				enemy.receive_hit(hit)
			await tree.physics_frame
		check(not boss.is_alive(), "the song has stopped")
		await steps(120)
		while world.menus.is_open():
			world.menus.back()
		await _go_through(&"crimson_ford")
		await _go_through(&"willowbrook")
		_talk(&"edward")
		check(_quest(&"the_kings_song") == QuestLog.State.READY, "Edward has heard it")
		await _go_through(&"crimson_ford")
		GameState.complete_quest(Content.quests[&"the_kings_song"])
		check(_quest(&"the_kings_song") == QuestLog.State.DONE and _zone().is_healed(), "the Ford is healed")
	tree.current_scene.queue_free()
	await tree.process_frame
	await close()


func _take(item: StringName) -> void:
	for node: Node in _zone().entities.get_children():
		if node is GatherNode and (node as GatherNode).data.item == item:
			(node as GatherNode).interact()


func _do(id: StringName) -> void:
	GameState.complete_quest(Content.quests[id])
	check(_quest(id) == QuestLog.State.DONE, "%s is done" % id)


func test_the_silverlands_from_the_fields_to_the_thaw() -> void:
	new_hero()
	for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end",
			&"three_verses", &"the_kings_song"]:
		GameState.hero.quests[id] = {"done": true, "progress": {}}
	GameState.hero.flags[&"defeated_ancient_root"] = true
	GameState.hero.flags[&"defeated_scarecrow_king"] = true
	Travel.go(&"crimson_fields", Vector2.ZERO)
	await until(func() -> bool: return not Travel.busy, 20000)
	await steps(3)

	await _go_through(&"frosthaven")
	GameState.accept_quest(Content.quests[&"a_town_that_does_not_age"])
	for id: StringName in [&"torvald", &"sigrun", &"liv"]:
		_talk(id)
	_do(&"a_town_that_does_not_age")
	GameState.accept_quest(Content.quests[&"what_the_ruins_remember"])
	await _go_through(&"frozen_lake")
	_take(&"tablet_shard")
	await _go_through(&"frosthaven")
	_do(&"what_the_ruins_remember")
	GameState.accept_quest(Content.quests[&"the_keeper_of_winter"])

	await _go_through(&"ice_ring")
	var world: Zone = _zone()
	world.player.max_health = 10000.0
	world.player.health = 10000.0
	var boss: Boss = null
	await until(func() -> bool: return not Combatant.members(Combatant.Team.ENEMY).is_empty(), 120)
	for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY):
		if enemy is Boss:
			boss = enemy as Boss
	check(boss != null, "the King is in his ring")
	if boss != null:
		world.player.ground_position = boss.ground_position + Vector2(0.0, 5.0)
		await steps(5)
		for i: int in 600:
			if not boss.is_alive():
				break
			for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY).duplicate():
				var hit: HitInfo = HitInfo.new()
				hit.amount = 500
				enemy.receive_hit(hit)
			await tree.physics_frame
		check(not boss.is_alive(), "he is relieved")
		await steps(120)
		while world.menus.is_open():
			world.menus.back()
		for to: StringName in [&"frosthaven", &"crimson_fields", &"crimson_ford", &"willowbrook"]:
			await _go_through(to)
		_talk(&"edward")
		for to: StringName in [&"crimson_ford", &"crimson_fields", &"frosthaven"]:
			await _go_through(to)
		_do(&"the_keeper_of_winter")
		check(_zone().is_healed() and FrostStep.has_step(), "the thaw, and Frost Step")
	tree.current_scene.queue_free()
	await tree.process_frame
	await close()


func test_emeraldlands_from_the_thaw_to_the_rain() -> void:
	new_hero()
	for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end",
			&"three_verses", &"the_kings_song", &"a_town_that_does_not_age", &"what_the_ruins_remember",
			&"the_keeper_of_winter"]:
		GameState.hero.quests[id] = {"done": true, "progress": {}}
	for flag: StringName in [&"defeated_ancient_root", &"defeated_scarecrow_king", &"defeated_ice_king"]:
		GameState.hero.flags[flag] = true
	Travel.go(&"frosthaven", Vector2.ZERO)
	await until(func() -> bool: return not Travel.busy, 20000)
	await steps(3)

	await _go_through(&"sunhaven")
	GameState.accept_quest(Content.quests[&"the_day_that_stays"])
	for id: StringName in [&"idris", &"nura", &"yusuf"]:
		_talk(id)
	_do(&"the_day_that_stays")
	GameState.accept_quest(Content.quests[&"the_clockmakers_wheels"])
	await _go_through(&"sun_gardens")
	_take(&"brass_gear")
	await _go_through(&"sunhaven")
	_do(&"the_clockmakers_wheels")
	GameState.accept_quest(Content.quests[&"what_the_orrery_shows"])
	await _go_through(&"sun_gardens")
	_take(&"orrery_drawing")
	# Edward reads it at home, three regions away.
	for to: StringName in [&"sunhaven", &"frosthaven", &"crimson_fields", &"crimson_ford", &"willowbrook"]:
		await _go_through(to)
	_talk(&"edward")
	for to: StringName in [&"crimson_ford", &"crimson_fields", &"frosthaven", &"sunhaven"]:
		await _go_through(to)
	_do(&"what_the_orrery_shows")
	GameState.accept_quest(Content.quests[&"the_unsetting_sun"])

	await _go_through(&"sun_court")
	var world: Zone = _zone()
	world.player.max_health = 10000.0
	world.player.health = 10000.0
	var boss: Boss = null
	await until(func() -> bool: return not Combatant.members(Combatant.Team.ENEMY).is_empty(), 120)
	for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY):
		if enemy is Boss:
			boss = enemy as Boss
	check(boss != null, "the Colossus is in his court")
	if boss != null:
		world.player.ground_position = boss.ground_position + Vector2(0.0, 5.0)
		await steps(5)
		for i: int in 600:
			if not boss.is_alive():
				break
			for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY).duplicate():
				var hit: HitInfo = HitInfo.new()
				hit.amount = 500
				enemy.receive_hit(hit)
			await tree.physics_frame
		check(not boss.is_alive(), "he may rest")
		await steps(120)
		while world.menus.is_open():
			world.menus.back()
		await _go_through(&"sunhaven")
		_do(&"the_unsetting_sun")
		check(_zone().is_healed() and SunWay.has_burst(), "the rain, and Sunburst")
	tree.current_scene.queue_free()
	await tree.process_frame
	await close()


func test_the_ashlands_from_the_rain_to_the_new_dawn() -> void:
	new_hero()
	for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end",
			&"three_verses", &"the_kings_song", &"a_town_that_does_not_age", &"what_the_ruins_remember",
			&"the_keeper_of_winter", &"the_day_that_stays", &"the_clockmakers_wheels", &"what_the_orrery_shows",
			&"the_unsetting_sun"]:
		GameState.hero.quests[id] = {"done": true, "progress": {}}
	for flag: StringName in [&"defeated_ancient_root", &"defeated_scarecrow_king", &"defeated_ice_king",
			&"defeated_solar_colossus"]:
		GameState.hero.flags[flag] = true
	Travel.go(&"sunhaven", Vector2.ZERO)
	await until(func() -> bool: return not Travel.busy, 20000)
	await steps(3)

	await _go_through(&"last_refuge")
	GameState.accept_quest(Content.quests[&"the_one_who_stayed"])
	# Edward is at the other end of the world: the waystones carry the hero there and back.
	await _carry_to(&"willowbrook")
	_talk(&"edward")
	await _carry_to(&"last_refuge")
	_do(&"the_one_who_stayed")
	GameState.accept_quest(Content.quests[&"what_was_given"])
	await _go_through(&"ash_wastes")
	_take(&"tree_shard")
	await _go_through(&"last_refuge")
	_do(&"what_was_given")
	GameState.accept_quest(Content.quests[&"the_fifth_seal"])

	await _go_through(&"ash_wastes")
	await _go_through(&"aurex_hall")
	var world: Zone = _zone()
	world.player.max_health = 10000.0
	world.player.health = 10000.0
	var boss: Boss = null
	await until(func() -> bool: return not Combatant.members(Combatant.Team.ENEMY).is_empty(), 120)
	for enemy: Combatant in Combatant.members(Combatant.Team.ENEMY):
		if enemy is Boss:
			boss = enemy as Boss
	check(boss != null, "Aurex is in his hall")
	if boss != null:
		world.player.ground_position = boss.ground_position + Vector2(0.0, 5.0)
		await steps(5)
		for i: int in 600:
			if not boss.is_alive():
				break
			var hit: HitInfo = HitInfo.new()
			hit.amount = 500
			boss.receive_hit(hit)
			await tree.physics_frame
		check(not boss.is_alive(), "the trial is passed")
		await steps(120)
		while world.menus.is_open():
			world.menus.back()
		TimeTree.choose(TimeTree.DAWN)
		await _go_through(&"ash_wastes")
		await _go_through(&"last_refuge")
		_do(&"the_fifth_seal")
		check(_zone().is_healed(), "the rain reaches the ash")
	tree.current_scene.queue_free()
	await tree.process_frame
	await close()


func _carry_to(zone: StringName) -> void:
	var from: StringName = GameState.hero.zone
	check(zone in Waystone.destinations(from), "a stone leads to %s" % zone)
	Waystone.travel(zone)
	await until(func() -> bool: return not Travel.busy, 20000)
	await steps(3)
	check(GameState.hero.zone == zone, "carried to %s" % zone)
