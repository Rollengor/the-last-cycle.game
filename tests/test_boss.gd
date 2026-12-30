extends TestCase
## The Ancient Root: its sleep, its phases, its armour and its end.

const AT: Vector2 = Vector2(28.5, 16.5)


func _meet(accepted: bool = true) -> Array:
	var world: Zone = await open_world(false, &"root_lair")
	if accepted:
		GameState.hero.quests[&"the_ancient_root"] = {"done": false, "progress": {}}
	world.player.max_health = 10000.0
	world.player.health = 10000.0
	world.player.ground_position = AT + Vector2(0.0, 5.0)
	return [world, world.spawn_enemy(&"ancient_root", AT)]


func _hit(target: Combatant, amount: int) -> void:
	var hit: HitInfo = HitInfo.new()
	hit.amount = amount
	target.receive_hit(hit)


func _break_nodes(boss: Boss) -> void:
	for node: Variant in boss.nodes:
		if is_instance_valid(node) and (node as Enemy).is_alive():
			_hit(node, 1000)


func test_sleeps_until_the_quest() -> void:
	var made: Array = await _meet(false)
	var boss: Boss = made[1]
	await steps(120)
	check(boss.state == Enemy.State.DORMANT and not boss.can_be_hit(), "asleep")
	GameState.accept_quest(Content.quests[&"the_first_seal"])
	GameState.hero.quests[&"the_ancient_root"] = {"done": false, "progress": {}}
	await steps(3)
	check(boss.can_be_hit() and (made[0] as Zone).hud.boss_bar.visible, "awake, with its bar")


func test_eruptions_warn_and_then_hit() -> void:
	var made: Array = await _meet()
	var world: Zone = made[0]
	check(await until(func() -> bool: return not world.hazards.active.is_empty(), 240), "a root is coming")
	var full: float = world.player.health
	await steps(20)
	check(world.player.health == full, "it warns first")
	check(await until(func() -> bool: return world.player.health < full, 90), "then it hits")


func test_phases_armour_and_nodes() -> void:
	var made: Array = await _meet()
	var boss: Boss = made[1]
	await steps(3)
	_hit(boss, 100000)
	check_near(boss.health, boss.max_health * 0.66, 1.0, "one blow stops at the next phase")
	await steps(3)
	check(boss.phase == 1 and boss.nodes.size() == 3 and boss.is_armoured(), "armoured with three nodes")
	var before: float = boss.health
	_hit(boss, 100)
	check_near(before - boss.health, 10.0, 0.1, "little gets through")
	for node: Enemy in boss.nodes:
		_hit(node, 1000)
	check(not boss.is_armoured(), "the armour falls with the nodes")
	_hit(boss, 100000)
	await steps(3)
	check(boss.phase == 2, "the last phase")


func test_rings_surround_it() -> void:
	var made: Array = await _meet()
	var world: Zone = made[0]
	var boss: Boss = made[1]
	await steps(3)
	for i: int in 2:
		_hit(boss, 100000)
		await steps(3)
		_break_nodes(boss)
	check(await until(func() -> bool: return world.hazards.active.size() >= 12, 1800), "a ring of roots")


func test_defeat_is_remembered_and_finishes_the_quest() -> void:
	var made: Array = await _meet()
	var world: Zone = made[0]
	var boss: Boss = made[1]
	await steps(3)
	for i: int in 3:
		_hit(boss, 100000)
		await steps(3)
		_break_nodes(boss)
	check(not boss.is_alive() and world.hazards.active.is_empty(), "fallen, and its roots with it")
	check(QuestLog.state(GameState.hero, Content.quests[&"the_ancient_root"]) == QuestLog.State.READY, "quest ready")
	check(HeroState.from_dict(GameState.hero.to_dict()).flags.get(&"defeated_ancient_root", false), "saved")
	check(await until(func() -> bool: return world.menus.top() is ReadScreen, 240), "it speaks")
	world.menus.close_all()
	await steps(3)
	check(Combatant.members(Combatant.Team.ENEMY).is_empty(), "nothing it grew is left")


func test_does_not_return() -> void:
	new_hero()
	GameState.hero.zone = &"root_lair"
	GameState.hero.flags[&"defeated_ancient_root"] = true
	var world: Zone = Zone.new()
	tree.root.add_child(world)
	_world = world
	await steps(3)
	check(Combatant.members(Combatant.Team.ENEMY).is_empty(), "the lair is quiet")
