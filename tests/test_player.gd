extends TestCase
## Player movement and combat in a running world.

const OPEN: Vector2 = Vector2(8.5, 12.5)


func _place(world: Zone) -> Player:
	world.player.ground_position = OPEN
	world.player.reset_physics_interpolation()
	return world.player


func test_runs_at_the_same_ground_speed_in_every_direction() -> void:
	var world: Zone = await open_world()
	for stick: Vector2 in [Vector2.RIGHT, Vector2.DOWN, Vector2(-1, -1).normalized()]:
		var player: Player = _place(world)
		await steps(2)
		player.intent.touch_move = stick
		await steps(2)
		var from: Vector2 = player.ground_position
		await steps(30)
		player.intent.touch_move = Vector2.ZERO
		check_near(from.distance_to(player.ground_position), player.run_speed * 0.5, 0.12, "distance for %s" % stick)
		await steps(2)


func test_ground_pictures_cover_the_view() -> void:
	var world: Zone = await open_world()
	var pieces: Array[Node] = world.get_node("Ground").get_children()
	var covered: Rect2 = Rect2((pieces[0] as Sprite2D).position, Vector2.ZERO)
	for piece: Sprite2D in pieces:
		check(piece.texture.get_size() == Zone.GROUND_PIECE * Zone.GROUND_SCALE, "size of %s" % piece.texture.resource_path)
		covered = covered.merge(Rect2(piece.position, piece.texture.get_size() * piece.scale))
	# The furthest the camera can see on a 20:9 screen.
	var half: Vector2 = Vector2(1600.0, 720.0) * 0.5 / FollowCamera.ZOOM
	var size: Vector2 = world.data.size()
	for x: float in [FollowCamera.EDGE, size.x - FollowCamera.EDGE]:
		for y: float in [FollowCamera.EDGE, size.y - FollowCamera.EDGE]:
			var middle: Vector2 = Iso.to_screen(Vector2(x, y)) + Vector2(0.0, -40.0)
			check(covered.encloses(Rect2(middle - half, half * 2.0)), "camera at %s, %s" % [x, y])


func test_walls_and_water_block() -> void:
	var world: Zone = await open_world()
	var player: Player = world.player
	player.ground_position = Vector2(16.0, 12.5)
	await steps(2)
	player.intent.touch_move = Iso.to_screen(Vector2.RIGHT).normalized()
	await steps(90)
	check(player.ground_position.x < 17.0, "water stops the player, got %s" % player.ground_position)
	check_near(player.ground_position.y, 12.5, 0.05, "no sideways drift when walking straight at the bank")
	player.intent.touch_move = Iso.to_screen(Vector2(1.0, -1.0)).normalized()
	await steps(20)
	check(player.ground_position.y < 12.0, "slides along the bank when walking at an angle")
	player.ground_position = Vector2(12.0, 3.0)
	player.intent.touch_move = Iso.to_screen(Vector2.UP).normalized()
	await steps(120)
	check(player.ground_position.y > 0.0, "the edge of the map stops the player, got %s" % player.ground_position)


func test_one_hit_per_swing() -> void:
	var world: Zone = await open_world()
	var player: Player = _place(world)
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", OPEN + Vector2(1.2, 0.0))
	wolf.set_physics_process(false)
	player.facing = Vector2.RIGHT
	var hits: Array[int] = [0]
	wolf.health_changed.connect(func(_c: float, _m: float) -> void: hits[0] += 1)
	player.intent.press(&"attack")
	player.intent.release(&"attack")
	await steps(40)
	check(hits[0] == 1, "expected 1 hit, got %d" % hits[0])
	check(player.state == Player.State.MOVE, "returned to moving")


func test_basic_attack_kills_a_wolf_in_three_to_five_hits() -> void:
	var world: Zone = await open_world()
	var player: Player = _place(world)
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", OPEN + Vector2(1.2, 0.0))
	wolf.set_physics_process(false)
	player.facing = Vector2.RIGHT
	var hits: Array[int] = [0]
	wolf.health_changed.connect(func(_c: float, _m: float) -> void: hits[0] += 1)
	var died: bool = false
	for i: int in 8:
		player.intent.press(&"attack")
		player.intent.release(&"attack")
		await steps(30)
		died = not wolf.is_alive()
		if died:
			break
	check(died, "slashes kill the wolf")
	check(hits[0] >= 3 and hits[0] <= 5, "took %d hits" % hits[0])


## A hit of 100 from a ground angle around a player who faces right; returns the health it took.
func _struck_from(player: Player, degrees: float) -> float:
	player.health = player.max_health
	player.immunity_left = 0.0
	var hit: HitInfo = HitInfo.new()
	hit.amount = 50
	hit.direction = -Vector2.from_angle(deg_to_rad(degrees))
	player.receive_hit(hit)
	return player.max_health - player.health


func test_shield_blocks_ahead_but_not_the_sides_or_back() -> void:
	var world: Zone = await open_world()
	var player: Player = _place(world)
	player.facing = Vector2.RIGHT
	check(_struck_from(player, 0.0) == 50.0, "nothing is blocked with the shield down")
	player.intent.press(&"block")
	await steps(30)
	check(player.state == Player.State.BLOCK, "held up")
	var passed: float = roundf(50.0 * (1.0 - player.stats[&"block"]))
	for degrees: float in [0.0, 45.0, -45.0]:
		check(_struck_from(player, degrees) == passed, "blocked from %d degrees" % int(degrees))
	for degrees: float in [90.0, -90.0, 135.0, 180.0]:
		check(_struck_from(player, degrees) == 50.0, "open from %d degrees" % int(degrees))
	player.intent.release(&"block")
	await steps(3)
	check(player.state == Player.State.MOVE, "lowered on release")


func test_block_cancels_an_attack_windup_and_needs_a_shield() -> void:
	var world: Zone = await open_world()
	var player: Player = _place(world)
	player.intent.press(&"attack")
	await steps(3)
	check(player.state == Player.State.ATTACK, "attacking")
	player.intent.press(&"block")
	await steps(2)
	check(player.state == Player.State.BLOCK, "block took over")
	player.intent.release(&"block")
	player.intent.release(&"attack")
	await steps(60)
	Equipment.unequip(GameState.hero, &"shield")
	player.intent.press(&"block")
	await steps(3)
	check(player.state == Player.State.MOVE, "no shield, no block")


func test_fireball_costs_mana_cools_down_and_hurts() -> void:
	var world: Zone = await open_world()
	var player: Player = _place(world)
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", OPEN + Vector2(4.0, 0.0))
	wolf.set_physics_process(false)
	player.facing = Vector2.RIGHT
	player.intent.press(&"skill1")
	await steps(3)
	check(player.mana < player.max_mana - player.skill_in(0).mana_cost + 1.0, "mana was spent")
	check(player.skill_cooldowns[&"fireball"] > 1.0, "cooldown started")
	check(await until(func() -> bool: return wolf.health < wolf.max_health, 90), "the wolf was burned")
	await steps(5)
	check(world.projectiles.active.is_empty(), "projectile was recycled")
	var mana: float = player.mana
	player.intent.press(&"skill1")
	await steps(3)
	check(player.mana >= mana, "cannot cast during the cooldown")


func test_projectiles_reuse_nodes() -> void:
	var world: Zone = await open_world()
	var player: Player = _place(world)
	var before: int = world.projectiles.pool.created
	for i: int in 20:
		world.projectiles.fire(player.skill_in(0), player, Vector2.RIGHT)
		await until(func() -> bool: return world.projectiles.active.is_empty(), 120)
	check(world.projectiles.pool.created == before, "no new nodes were made")


func test_potion_heals_once() -> void:
	var world: Zone = await open_world()
	var player: Player = _place(world)
	player.health = 30.0
	player.intent.press(&"health_potion")
	await steps(20)
	check_near(player.health, 70.0, 0.5, "healed")
	check(GameState.hero.count(&"health_potion") == 2, "one potion used")


func test_pickup_is_collected() -> void:
	var world: Zone = await open_world()
	var player: Player = _place(world)
	var wood: ItemData = load("res://data/items/living_wood.tres")
	world.entities.add_child(Pickup.create(wood, 2, OPEN + Vector2(1.0, 0.0)))
	await steps(90)
	check(GameState.hero.count(&"living_wood") == 2, "items: %s" % GameState.hero.items)
