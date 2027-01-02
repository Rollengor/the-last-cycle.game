extends TestCase
## The behaviour of each Ashlands enemy against a real player.

const OPEN: Vector2 = Vector2(8.5, 12.5)


func _face(id: StringName, distance: float) -> Array:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	world.player.max_health = 1000.0
	world.player.health = 1000.0
	return [world, world.spawn_enemy(id, OPEN + Vector2(distance, 0.0))]


func _lost(world: Zone) -> float:
	return world.player.max_health - world.player.health


func test_each_of_them_can_hurt() -> void:
	for made_of: Array in [[&"ash_hound", 3.0], [&"ember_spirit", 6.0], [&"cinder_husk", 2.0], [&"obsidian_guard", 2.5],
			[&"cinder_drake", 5.5]]:
		var made: Array = await _face(made_of[0], made_of[1])
		check(await until(func() -> bool: return _lost(made[0]) > 0.0, 500), "%s lands a blow" % made_of[0])
		await close()


func test_a_husk_bursts_where_it_falls() -> void:
	var made: Array = await _face(&"cinder_husk", 1.2)
	var world: Zone = made[0]
	var husk: Enemy = made[1]
	husk.set_physics_process(false)
	var hit: HitInfo = HitInfo.new()
	hit.amount = 1000
	husk.receive_hit(hit)
	check(_lost(world) == 0.0, "a warning first")
	await steps(80)
	check(_lost(world) > 30.0, "then it burns whoever stayed")
	await close()


func test_the_wastes_are_hunted_and_the_refuge_is_not() -> void:
	var wastes: String = "".join(Content.zones[&"ash_wastes"].layout)
	for letter: String in [";", "'", "|", "_", "`"]:
		check(letter in wastes, "%s lives in the wastes" % Zone.ENEMIES[letter])
	var refuge: String = "".join(Content.zones[&"last_refuge"].layout)
	for letter: String in Zone.ENEMIES:
		check(letter not in refuge, "no %s in the refuge" % Zone.ENEMIES[letter])
