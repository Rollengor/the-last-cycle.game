extends TestCase
## The behaviour of each Springlands enemy against a real player.

const OPEN: Vector2 = Vector2(8.5, 12.5)


func _face(id: StringName, distance: float) -> Array:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	world.player.max_health = 1000.0
	world.player.health = 1000.0
	return [world, world.spawn_enemy(id, OPEN + Vector2(distance, 0.0))]


func _hurt(world: Zone) -> bool:
	return world.player.health < world.player.max_health


func test_mushroom_bursts_around_itself_and_leaves_a_patch() -> void:
	var made: Array = await _face(&"mushroom_creature", 1.2)
	var world: Zone = made[0]
	var mushroom: Enemy = made[1]
	check(await until(func() -> bool: return _hurt(world), 240), "the cloud hit")
	var hit: HitInfo = HitInfo.new()
	hit.amount = 1000
	mushroom.receive_hit(hit)
	check(world.hazards.active.size() == 1, "a patch is left")
	world.player.immunity_left = 0.0
	var before: float = world.player.health
	await steps(20)
	check(world.player.health == before, "the patch warns first")
	check(await until(func() -> bool: return world.player.health < before, 90), "then it bites")
	check(world.player.state != Player.State.HIT, "without stopping the hero")
	check(await until(func() -> bool: return world.hazards.active.is_empty(), 300), "and it goes away")


func test_spider_keeps_away_and_its_web_slows() -> void:
	var made: Array = await _face(&"forest_spider", 5.0)
	var world: Zone = made[0]
	var spider: Enemy = made[1]
	check(await until(func() -> bool: return _hurt(world), 240), "the web hit")
	check(world.player.slow_amount > 0.0, "and it slows")
	check(spider.ground_position.distance_to(world.player.ground_position) > 3.0, "from afar")
	world.player.ground_position = spider.ground_position + Vector2(-1.5, 0.0)
	await steps(150)
	check(spider.ground_position.distance_to(world.player.ground_position) > 2.5, "it backs away, at %s" % spider.ground_position.distance_to(world.player.ground_position))


func test_web_lands_after_the_spider_is_gone() -> void:
	var made: Array = await _face(&"forest_spider", 6.0)
	var world: Zone = made[0]
	var spider: Enemy = made[1]
	check(await until(func() -> bool: return not world.projectiles.active.is_empty(), 240), "spat")
	spider.free()
	check(await until(func() -> bool: return _hurt(world), 120), "still lands")


func test_golem_cannot_be_interrupted() -> void:
	var made: Array = await _face(&"root_golem", 2.5)
	var world: Zone = made[0]
	var golem: Enemy = made[1]
	check(await until(func() -> bool: return golem.state == Enemy.State.ATTACK, 240), "attacks")
	var at: Vector2 = golem.ground_position
	var hit: HitInfo = HitInfo.new()
	hit.amount = 5
	hit.knockback = 6.0
	hit.direction = Vector2.RIGHT
	hit.staggers = true
	golem.receive_hit(hit)
	await steps(5)
	check(golem.state == Enemy.State.ATTACK, "keeps attacking")
	check(golem.ground_position.distance_to(at) < 0.05, "and is not pushed")
	check(await until(func() -> bool: return _hurt(world), 120), "the root struck along the line")


## Seen from above: one drawing, which faces down, is turned to where the boar looks.
func test_boar_drawing_is_turned() -> void:
	var made: Array = await _face(&"corrupted_wolf", 5.0)
	var boar: Enemy = made[1]
	boar.sprite.face(Vector2.LEFT)
	check(is_equal_approx(boar.sprite.rotation, PI * 0.5), "turned a quarter, is %s" % boar.sprite.rotation)
	check(boar.sprite.row == 0, "from its only row")


func test_golem_lies_as_a_heap_until_approached() -> void:
	var made: Array = await _face(&"root_golem", 6.0)
	var world: Zone = made[0]
	var golem: Enemy = made[1]
	await steps(60)
	check(golem.state == Enemy.State.DORMANT, "sleeps at a distance")
	var hit: HitInfo = HitInfo.new()
	hit.amount = 5
	check(not golem.receive_hit(hit), "a heap cannot be hurt")
	world.player.ground_position = golem.ground_position + Vector2(-3.0, 0.0)
	check(await until(func() -> bool: return golem.state == Enemy.State.RISING, 60), "wakes")
	check(not golem.can_be_hit(), "nor while it rises")
	check(await until(func() -> bool: return golem.state != Enemy.State.RISING, 150), "stands up")
	check(golem.receive_hit(hit), "and can be hurt")


func test_thornhart_charges_from_afar_and_sweeps_up_close() -> void:
	var made: Array = await _face(&"thornhart", 6.0)
	var world: Zone = made[0]
	var stag: Enemy = made[1]
	check(await until(func() -> bool: return stag.state == Enemy.State.ATTACK, 240), "attacks")
	check(stag._runner.data == stag.data.attack, "with a charge")
	check(await until(func() -> bool: return _hurt(world), 150), "that reaches")
	await until(func() -> bool: return stag.state != Enemy.State.ATTACK, 150)
	world.player.ground_position = stag.ground_position + Vector2(-1.4, 0.0)
	check(await until(func() -> bool: return stag.state == Enemy.State.ATTACK, 300), "attacks again")
	check(stag._runner.data == stag.data.close_attack, "with its antlers")


## The warning on the ground and the area that hurts must be the same.
func test_warnings_cover_what_they_hit() -> void:
	new_hero()
	var telegraph: Telegraph = Telegraph.new()
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 3
	for enemy: EnemyData in Content.enemies.values():
		for attack: AttackData in [enemy.attack, enemy.close_attack]:
			if attack == null or attack.lunge_speed > 0.0:
				continue
			var aim: Vector2 = Vector2(0.6, 0.8)
			var area: PackedVector2Array = telegraph._area(attack, aim, 1.0)
			var wrong: int = 0
			for i: int in 600:
				var point: Vector2 = Vector2(rng.randf_range(-8.0, 8.0), rng.randf_range(-8.0, 8.0))
				var shown: bool = Geometry2D.is_point_in_polygon(WorldSpace.to_screen(point), area)
				var hit: bool = HitShape.touches(attack, Vector2.ZERO, aim, point, 0.0)
				# A line also reaches half its width past both ends.
				if shown != hit and (attack.shape != AttackData.Shape.LINE or shown):
					wrong += 1
			check(wrong <= 3, "%s: %d points differ" % [attack.id, wrong])
	telegraph.free()
