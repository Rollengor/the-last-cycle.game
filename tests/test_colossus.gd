extends TestCase
## The Solar Colossus: its waves, ray and noon, what falls, what it gives and what heals after it.

const MIDDLE: Vector2 = Vector2(28.5, 15.5)


func _court() -> Array:
	var world: Zone = await open_world(false, &"sun_court")
	var colossus: Boss = world.spawn_enemy(&"solar_colossus", MIDDLE) as Boss
	world.player.max_health = 2000.0
	world.player.health = 2000.0
	await steps(3)
	return [world, colossus]


func _move(colossus: Boss, kind: BossMove.Kind) -> BossMove:
	for stage: BossPhase in colossus.boss.phases:
		for move: BossMove in stage.moves:
			if move.kind == kind:
				return move
	return null


## Awake and doing the first move of this kind, with the hero standing at a place.
func _begin(colossus: Boss, world: Zone, kind: BossMove.Kind, at: Vector2) -> void:
	world.player.ground_position = at
	await steps(3)
	colossus.target = world.player
	var stage: BossPhase = colossus.boss.phases[0].duplicate()
	stage.moves = [_move(colossus, kind)] as Array[BossMove]
	var phases: Array[BossPhase] = [stage]
	colossus.boss = colossus.boss.duplicate()
	colossus.boss.phases = phases
	colossus.state = Enemy.State.CHASE
	colossus._pause_left = 0.0


func _lost(world: Zone) -> float:
	return world.player.max_health - world.player.health


## A place behind the pillar that stands north-west of the middle.
func _behind_a_pillar(world: Zone) -> Vector2:
	var pillar: Vector3 = world.data.pillars[0]
	var at: Vector2 = Vector2(pillar.x, pillar.y)
	return at + (at - MIDDLE).normalized() * 2.4


func test_noon_burns_in_the_open_and_not_behind_a_pillar() -> void:
	for shelter: bool in [false, true]:
		var made: Array = await _court()
		var world: Zone = made[0]
		await _begin(made[1], world, BossMove.Kind.NOON, _behind_a_pillar(world) if shelter else MIDDLE + Vector2(0.0, 6.0))
		await steps(280)
		if shelter:
			check(_lost(world) == 0.0, "the stone takes it, lost %s" % _lost(world))
		else:
			check(_lost(world) > 100.0, "the open court burns")
		await close()


func test_the_ray_comes_round_to_the_hero() -> void:
	var made: Array = await _court()
	var world: Zone = made[0]
	await _begin(made[1], world, BossMove.Kind.BEAM, MIDDLE + Vector2(0.0, 6.0))
	await steps(60)
	check(_lost(world) == 0.0, "a warning first")
	check(await until(func() -> bool: return _lost(world) > 0.0, 300), "then it arrives")
	var once: float = _lost(world)
	await steps(20)
	check(_lost(world) == once, "and burns only once")
	await close()


func test_a_wave_leaves_a_way_through() -> void:
	var made: Array = await _court()
	var world: Zone = made[0]
	var colossus: Boss = made[1]
	await _begin(colossus, world, BossMove.Kind.WAVE, MIDDLE + Vector2(0.0, 6.0))
	await steps(3)
	world.player.ground_position = MIDDLE + colossus._beam_start * 5.7
	await steps(200)
	check(_lost(world) == 0.0, "the gap is safe, lost %s" % _lost(world))
	await close()


func test_pillars_fall_in_the_last_phase() -> void:
	var made: Array = await _court()
	var world: Zone = made[0]
	var colossus: Boss = made[1]
	check(tree.get_nodes_in_group(CourtPillar.GROUP).size() == 8, "eight pillars")
	world.player.ground_position = MIDDLE + Vector2(0.0, 8.0)
	GameState.hero.quests[&"the_unsetting_sun"] = {"done": false, "progress": {}}
	await steps(5)
	var hit: HitInfo = HitInfo.new()
	for i: int in 2:
		hit.amount = 100000
		colossus.receive_hit(hit)
		await steps(3)
	check(colossus.phase == 2 and tree.get_nodes_in_group(CourtPillar.GROUP).size() == 5, "three are down")
	hit.amount = 100
	var before: float = colossus.health
	colossus.receive_hit(hit)
	check_near(before - colossus.health, 120.0, 1.0, "and its core is bare")
	hit.amount = 100000
	colossus.receive_hit(hit)
	await steps(3)
	check(SunWay.has_burst() and world.is_healed(), "Sunburst is won and the rain comes")
	await close()


func test_sun_crystals_wait_for_the_colossus() -> void:
	var world: Zone = await open_world(false, &"sun_gardens")
	var ways: Array[SunWay] = []
	for node: Node in world.entities.get_children():
		if node is SunWay:
			ways.append(node)
	check(ways.size() == 2, "a bridge and a vault")
	var vault: SunWay = ways[1]
	check(vault.hidden_things.size() == 1, "the chest is under the slab")
	vault.interact()
	check(not vault.is_open() and not vault.hidden_things[0].is_in_group(Interactable.GROUP), "the crystal is dead")
	GameState.hero.flags[&"defeated_solar_colossus"] = true
	for way: SunWay in ways:
		way.interact()
	check(vault.is_open() and vault.hidden_things[0].is_in_group(Interactable.GROUP), "and then it is not")
	await close()
