extends TestCase
## The Ice King: his floor, walls and held shards, what he gives, and what thaws after him.

const OPEN: Vector2 = Vector2(8.5, 12.5)


func _hazard(name: String) -> HazardData:
	for phase: BossPhase in (Content.enemies[&"ice_king"] as BossData).phases:
		for move: BossMove in phase.moves:
			if move.hazard != null and (move.hazard.wall != Vector2.ZERO) == (name == "wall") \
					and (move.hazard.slow > 0.0) == (name == "floor"):
				return move.hazard
	return null


func _place() -> Zone:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	return world


func test_frozen_floor_slows_without_harm() -> void:
	var world: Zone = await _place()
	world.hazards.add(_hazard("floor"), OPEN, Combatant.Team.ENEMY)
	await steps(30)
	check(world.player.time_scale() == 1.0, "only a warning at first")
	await steps(50)
	check(world.player.time_scale() < 1.0 and world.player.health == world.player.max_health, "slowed and unhurt")
	await close()


func test_a_wall_rises_and_stops_shots() -> void:
	var world: Zone = await _place()
	var wall: HazardData = _hazard("wall")
	world.hazards.add(wall, OPEN + Vector2(2.0, 0.0), Combatant.Team.ENEMY, Vector2.DOWN)
	await steps(90)
	var hazard: Hazard = world.hazards.active[0]
	check(hazard.is_standing(), "it stands")
	var ray: PhysicsRayQueryParameters2D = PhysicsRayQueryParameters2D.create(
			WorldSpace.to_screen(OPEN), WorldSpace.to_screen(OPEN + Vector2(4.0, 0.0)), WorldSpace.PHYSICS_SOLID)
	check(not world.get_world_2d().direct_space_state.intersect_ray(ray).is_empty(), "and is solid")
	await steps(500)
	check(world.hazards.active.is_empty(), "then it is gone")
	await steps(2)
	check(world.get_world_2d().direct_space_state.intersect_ray(ray).is_empty(), "and the way is open")
	await close()


func test_a_wall_does_not_shut_in_whoever_it_strikes() -> void:
	var world: Zone = await _place()
	world.hazards.add(_hazard("wall"), OPEN, Combatant.Team.ENEMY)
	await steps(90)
	check(world.player.health < world.player.max_health, "struck")
	check(world.hazards.active.is_empty(), "and no wall where the hero stands")
	await close()


func test_held_shards_hang_and_then_come() -> void:
	var world: Zone = await _place()
	var king: Enemy = world.spawn_enemy(&"ice_king", OPEN + Vector2(8.0, 0.0))
	var move: BossMove = (king.data as BossData).phases[2].moves[0]
	var shot: Projectile = world.projectiles.fire(move.shot, king, Vector2.UP, 1.0, 0.0, HitInfo.CRITICAL_MULTIPLIER, 1.5)
	shot.halt_after = move.halt
	shot.hang_left = move.hang
	await steps(45)
	var held: Vector2 = shot.ground_position
	await steps(15)
	check(shot.ground_position == held, "it hangs")
	check(await until(func() -> bool: return world.player.health < world.player.max_health, 240), "then finds the hero")
	await close()


func test_frost_step_waits_for_the_king() -> void:
	var world: Zone = await open_world(false, &"frozen_lake")
	var steps_at: Array[FrostStep] = []
	for node: Node in tree.get_nodes_in_group(Interactable.GROUP):
		if node is FrostStep:
			steps_at.append(node)
	check(steps_at.size() == 4, "two gaps, two sides each")
	var south: FrostStep = steps_at[0]
	world.player.ground_position = WorldSpace.to_ground(south.position)
	await steps(5)
	south.interact()
	await steps(40)
	check(world.player.ground_position.distance_to(south.target) > 1.0, "too wide")
	GameState.hero.flags[&"defeated_ice_king"] = true
	south.interact()
	await steps(40)
	check_near(world.player.ground_position.distance_to(south.target), 0.0, 0.3, "over it")
	await close()


func test_the_king_gives_way_and_the_winter_ends() -> void:
	var world: Zone = await open_world(false, &"ice_ring")
	var king: Boss = world.spawn_enemy(&"ice_king", Vector2(23.5, 16.5)) as Boss
	GameState.hero.quests[&"the_keeper_of_winter"] = {"done": false, "progress": {}}
	world.player.ground_position = Vector2(23.5, 21.5)
	await steps(5)
	check(not world.is_healed(), "still winter")
	var hit: HitInfo = HitInfo.new()
	for i: int in 3:
		hit.amount = 100000
		king.receive_hit(hit)
		await steps(2)
	check(not king.is_alive(), "relieved")
	check(FrostStep.has_step() and world.is_healed(), "the step is won and the snow thaws")
	await close()
