extends TestCase
## The behaviour of each Crimsonlands enemy against a real player.

const OPEN: Vector2 = Vector2(8.5, 12.5)


func _face(id: StringName, distance: float) -> Array:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	world.player.max_health = 1000.0
	world.player.health = 1000.0
	return [world, world.spawn_enemy(id, OPEN + Vector2(distance, 0.0))]


func _lost(world: Zone) -> float:
	return world.player.max_health - world.player.health


func test_crow_draws_back_after_its_swoop() -> void:
	var made: Array = await _face(&"field_crow", 3.0)
	var world: Zone = made[0]
	var crow: Enemy = made[1]
	check(await until(func() -> bool: return _lost(world) > 0.0, 240), "it swooped")
	await until(func() -> bool: return crow.state == Enemy.State.CHASE, 60)
	var near: float = crow.ground_position.distance_to(world.player.ground_position)
	await steps(30)
	check(crow.ground_position.distance_to(world.player.ground_position) > near + 1.0, "and drew back")
	await close()


func test_strawman_is_a_scarecrow_until_approached() -> void:
	var made: Array = await _face(&"strawman", 6.0)
	var world: Zone = made[0]
	var strawman: Enemy = made[1]
	await steps(60)
	check(strawman.state == Enemy.State.DORMANT and not strawman.can_be_hit(), "only a scarecrow")
	world.player.ground_position = strawman.ground_position + Vector2(-2.0, 0.0)
	check(await until(func() -> bool: return strawman.state == Enemy.State.RISING, 60), "it wakes")
	check(await until(func() -> bool: return _lost(world) > 0.0, 300), "and flails")
	await close()


func test_pumpkin_bursts_and_gives_nothing() -> void:
	var made: Array = await _face(&"pumpkin_hopper", 1.2)
	var world: Zone = made[0]
	var pumpkin: Enemy = made[1]
	var experience: int = GameState.hero.experience
	check(await until(func() -> bool: return _lost(world) > 0.0, 240), "it burst")
	check(not pumpkin.is_alive() and Combatant.members(Combatant.Team.ENEMY).is_empty(), "and is gone")
	check(GameState.hero.experience == experience, "with no experience")
	await close()


func test_pumpkin_beaten_first_gives_experience() -> void:
	var made: Array = await _face(&"pumpkin_hopper", 3.0)
	var experience: int = GameState.hero.experience
	var hit: HitInfo = HitInfo.new()
	hit.amount = 1000
	(made[1] as Enemy).receive_hit(hit)
	check(GameState.hero.experience > experience, "experience")
	await close()


func test_reaper_swings_twice() -> void:
	var made: Array = await _face(&"reaper", 2.2)
	var world: Zone = made[0]
	check(await until(func() -> bool: return _lost(world) > 0.0, 240), "the first swing")
	var first: float = _lost(world)
	world.player.immunity_left = 0.0
	check(await until(func() -> bool: return _lost(world) > first, 90), "the return swing follows at once")
	await close()


func test_each_waits_within_its_reach() -> void:
	for id: StringName in [&"field_crow", &"strawman", &"pumpkin_hopper", &"reaper", &"wicker_bull"]:
		var data: EnemyData = Content.enemies[id]
		check(data.circle_range < data.attack_range, "%s waits out of reach" % id)


func test_bull_charges_from_afar() -> void:
	var made: Array = await _face(&"wicker_bull", 6.0)
	var world: Zone = made[0]
	var bull: Enemy = made[1]
	check(await until(func() -> bool: return _lost(world) > 0.0, 300), "the charge landed")
	check(bull.ground_position.distance_to(OPEN) < 5.0, "after a run")
	await close()
