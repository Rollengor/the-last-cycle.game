extends TestCase
## The behaviour of each Silverlands enemy against a real player.

const OPEN: Vector2 = Vector2(8.5, 12.5)


func _face(id: StringName, distance: float) -> Array:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	world.player.max_health = 1000.0
	world.player.health = 1000.0
	return [world, world.spawn_enemy(id, OPEN + Vector2(distance, 0.0))]


func _lost(world: Zone) -> float:
	return world.player.max_health - world.player.health


func _strike(enemy: Enemy, from: Vector2) -> float:
	var hit: HitInfo = HitInfo.new()
	hit.amount = 40
	hit.direction = (enemy.ground_position - from).normalized()
	var before: float = enemy.health
	enemy.receive_hit(hit)
	return before - enemy.health


func test_frost_wolf_lunges() -> void:
	var made: Array = await _face(&"frost_wolf", 3.0)
	check(await until(func() -> bool: return _lost(made[0]) > 0.0, 300), "it lunged")
	await close()


func test_snow_spirit_shoots_and_slows() -> void:
	var made: Array = await _face(&"snow_spirit", 6.0)
	var world: Zone = made[0]
	check(await until(func() -> bool: return _lost(world) > 0.0, 400), "a shard arrived")
	check(world.player.time_scale() < 1.0, "and chills")
	await close()


func test_knight_stops_blows_from_ahead() -> void:
	var made: Array = await _face(&"frozen_knight", 5.0)
	var knight: Enemy = made[1]
	await steps(30)
	var ahead: float = _strike(knight, knight.ground_position + knight.facing)
	var behind: float = _strike(knight, knight.ground_position - knight.facing)
	check_near(ahead, 10.0, 0.5, "the shield takes most of it")
	check_near(behind, 40.0, 0.5, "nothing guards its back")
	check(await until(func() -> bool: return knight.state == Enemy.State.ATTACK, 400), "it swings")
	check_near(_strike(knight, knight.ground_position + knight.facing), 40.0, 0.5, "open while it swings")
	await close()


func test_icicles_warn_then_break_on_whoever_is_near() -> void:
	var made: Array = await _face(&"icicle_trap", 4.0)
	var world: Zone = made[0]
	var trap: Enemy = made[1]
	await steps(60)
	check(trap.state == Enemy.State.DORMANT and trap.is_alive(), "it only hangs there")
	world.player.ground_position = trap.ground_position + Vector2(-1.4, 0.0)
	await steps(30)
	check(_lost(world) == 0.0, "it shakes first")
	var from: Vector2 = trap.ground_position
	check(await until(func() -> bool: return _lost(world) > 0.0, 120), "then falls")
	check(not trap.is_alive() and trap.ground_position == from, "and is spent where it was")
	await close()


func test_bear_charges_from_afar() -> void:
	var made: Array = await _face(&"white_bear", 5.5)
	check(await until(func() -> bool: return _lost(made[0]) > 0.0, 400), "the charge landed")
	await close()


func test_the_lake_is_hunted_and_the_town_is_not() -> void:
	var lake: String = "".join(Content.zones[&"frozen_lake"].layout)
	for letter: String in ["v", "e", "l", "b", "P"]:
		check(letter in lake, "%s lives by the lake" % Zone.ENEMIES[letter])
	var town: String = "".join(Content.zones[&"frosthaven"].layout)
	for letter: String in Zone.ENEMIES:
		check(letter not in town, "no %s in town" % Zone.ENEMIES[letter])
