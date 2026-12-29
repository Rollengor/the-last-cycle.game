extends TestCase
## Wolf behaviour against a real player.

const OPEN: Vector2 = Vector2(8.5, 12.5)


func test_notices_warns_and_hits_a_still_player() -> void:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", OPEN + Vector2(5.0, 0.0))
	check(await until(func() -> bool: return wolf.state == Enemy.State.ATTACK, 240), "attacked")
	var ticks: Array[int] = [0]
	var hurt: bool = await until(func() -> bool:
		ticks[0] += 1
		return world.player.health < world.player.max_health, 120)
	check(hurt, "the lunge landed")
	check(ticks[0] >= 27, "warning lasted %d ticks, at least 27 are needed" % ticks[0])


func test_ignores_a_distant_player() -> void:
	var world: Zone = await open_world()
	world.player.ground_position = Vector2(8.5, 12.5)
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", Vector2(8.5, 3.0))
	await steps(120)
	check(wolf.state == Enemy.State.ROAM and wolf.target == null, "still roaming")


func test_lunge_can_be_blocked_facing_it() -> void:
	var world: Zone = await open_world()
	var player: Player = world.player
	player.ground_position = OPEN
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", OPEN + Vector2(4.0, 0.0))
	await until(func() -> bool: return wolf.state == Enemy.State.ATTACK, 240)
	var struck: Array[HitInfo] = []
	EventBus.hit_landed.connect(func(_target: Combatant, hit: HitInfo) -> void: struck.append(hit))
	player.intent.touch_move = WorldSpace.to_screen(wolf.ground_position - player.ground_position).normalized() * 0.2
	player.intent.press(&"block")
	await until(func() -> bool: return wolf.state != Enemy.State.ATTACK, 120)
	check(struck.size() == 1 and struck[0].blocked, "the lunge met the shield")
	check(player.health < player.max_health and player.state == Player.State.BLOCK, "part got through, the guard held")


func test_walks_around_a_wall() -> void:
	var world: Zone = await open_world()
	# The ruin's corner is between them.
	world.player.ground_position = Vector2(7.0, 5.6)
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", Vector2(4.0, 5.6))
	wolf.target = world.player
	wolf.state = Enemy.State.CHASE
	var reached: bool = await until(func() -> bool:
		return wolf.state == Enemy.State.ATTACK, 480)
	check(reached, "reached the player, wolf at %s" % wolf.ground_position)


func test_at_most_two_attack_at_once() -> void:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	world.player.max_health = 10000.0
	world.player.health = 10000.0
	var wolves: Array[Enemy] = []
	for i: int in 6:
		wolves.append(world.spawn_enemy(&"corrupted_wolf", OPEN + Vector2.from_angle(TAU * i / 6.0) * 4.0))
	var most: int = 0
	for i: int in 400:
		await tree.physics_frame
		var attacking: int = wolves.filter(func(w: Enemy) -> bool: return w.state == Enemy.State.ATTACK).size()
		most = maxi(most, attacking)
	check(most == Enemy.MAX_ATTACKERS, "most at once: %d" % most)


func test_hit_interrupts_windup_and_death_frees_the_slot() -> void:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", OPEN + Vector2(2.5, 0.0))
	await until(func() -> bool: return wolf.state == Enemy.State.ATTACK, 240)
	var hit: HitInfo = HitInfo.new()
	hit.amount = 5
	hit.staggers = true
	wolf.receive_hit(hit)
	check(wolf.state == Enemy.State.HIT, "staggered out of the wind-up")
	check(Enemy._attackers.is_empty(), "slot freed by the stagger")
	hit.amount = 1000
	wolf.receive_hit(hit)
	check(wolf.state == Enemy.State.DEAD, "dead")
	check(Combatant.members(Combatant.Team.ENEMY).is_empty(), "no longer a target")
	await steps(110)
	check(not is_instance_valid(wolf), "removed after fading")


func test_death_and_restart() -> void:
	var world: Zone = await open_world()
	var hit: HitInfo = HitInfo.new()
	hit.amount = 1000
	world.player.receive_hit(hit)
	await steps(2)
	check(world.player.state == Player.State.DEAD, "dead")
	check(world.hud.restart_button.is_visible_in_tree(), "restart button is shown")
	await close()
	check(Combatant.members(Combatant.Team.PLAYER).is_empty(), "nothing is left behind")
	var again: Zone = await open_world()
	check(again.player.health == again.player.max_health, "a new run starts healthy")
