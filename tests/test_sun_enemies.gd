extends TestCase
## The behaviour of each Emeraldlands enemy against a real player.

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


func test_panther_strikes_twice() -> void:
	var made: Array = await _face(&"sand_panther", 3.0)
	var world: Zone = made[0]
	var panther: Enemy = made[1]
	var swiped: Array[bool] = [false]
	check(await until(func() -> bool:
		swiped[0] = swiped[0] or (panther.state == Enemy.State.ATTACK and panther._runner.data == panther.data.follow_up)
		return swiped[0] and _lost(world) > 0.0, 400), "a pounce and then a swipe")
	await close()


func test_sunflower_warns_with_a_ray_that_can_be_stepped_out_of() -> void:
	var made: Array = await _face(&"sunflower", 6.0)
	var world: Zone = made[0]
	var flower: Enemy = made[1]
	var from: Vector2 = flower.ground_position
	check(await until(func() -> bool: return flower.state == Enemy.State.ATTACK and flower._runner.aim_is_locked(), 400), "it aims")
	world.player.ground_position = OPEN + Vector2(0.0, 2.0)
	await steps(90)
	check(_lost(world) == 0.0, "the ray passes by")
	world.player.ground_position = OPEN
	check(await until(func() -> bool: return _lost(world) > 0.0, 500), "and hits whoever stays")
	check(flower.ground_position.distance_to(from) < 0.05, "it never moves")
	await close()


func test_scarab_is_shut_ahead_and_open_while_it_charges() -> void:
	var made: Array = await _face(&"bronze_scarab", 4.0)
	var scarab: Enemy = made[1]
	await steps(2)
	check_near(_strike(scarab, scarab.ground_position + scarab.facing), 8.0, 0.5, "the shell takes most of it")
	check(await until(func() -> bool: return scarab.state == Enemy.State.ATTACK, 400), "it charges")
	check_near(_strike(scarab, scarab.ground_position + scarab.facing), 40.0, 0.5, "open while it does")
	await close()


func test_light_bearer_shields_the_others_until_it_falls() -> void:
	var made: Array = await _face(&"light_bearer", 6.0)
	var world: Zone = made[0]
	var bearer: Enemy = made[1]
	var near: Enemy = world.spawn_enemy(&"sand_panther", bearer.ground_position + Vector2(0.0, 2.0))
	var far: Enemy = world.spawn_enemy(&"sand_panther", bearer.ground_position + Vector2(0.0, 7.0))
	await steps(1)
	check_near(_strike(near, near.ground_position + Vector2.LEFT), 12.0, 0.5, "shielded")
	check_near(_strike(far, far.ground_position + Vector2.LEFT), 40.0, 0.5, "out of the light")
	check_near(_strike(bearer, bearer.ground_position + Vector2.LEFT), 40.0, 0.5, "it does not shield itself")
	bearer.health = 1.0
	_strike(bearer, bearer.ground_position + Vector2.LEFT)
	check_near(_strike(near, near.ground_position + Vector2.LEFT), 40.0, 0.5, "and no longer once it falls")
	await close()


func test_lion_charges_from_afar() -> void:
	var made: Array = await _face(&"golden_lion", 5.5)
	check(await until(func() -> bool: return _lost(made[0]) > 0.0, 400), "the charge landed")
	await close()


func test_the_gardens_are_hunted_and_the_town_is_not() -> void:
	var gardens: String = "".join(Content.zones[&"sun_gardens"].layout)
	for letter: String in ["$", "%", "*", "-", ":"]:
		check(letter in gardens, "%s lives in the gardens" % Zone.ENEMIES[letter])
	var town: String = "".join(Content.zones[&"sunhaven"].layout)
	for letter: String in Zone.ENEMIES:
		check(letter not in town, "no %s in town" % Zone.ENEMIES[letter])
