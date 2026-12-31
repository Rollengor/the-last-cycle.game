extends TestCase
## The Scarecrow King, the song he leaves behind, and what Echo Sight opens.

const AT: Vector2 = Vector2(27.5, 14.5)
const WON: StringName = &"defeated_scarecrow_king"


func _meet() -> Array:
	var world: Zone = await open_world(false, &"scarecrow_field")
	GameState.hero.quests[&"the_kings_song"] = {"done": false, "progress": {}}
	world.player.max_health = 10000.0
	world.player.health = 10000.0
	world.player.ground_position = AT + Vector2(6.0, 0.0)
	return [world, world.spawn_enemy(&"scarecrow_king", AT)]


func _hit(target: Combatant, amount: int) -> void:
	var hit: HitInfo = HitInfo.new()
	hit.amount = amount
	target.receive_hit(hit)


func _break_posts(boss: Boss) -> void:
	for node: Variant in boss.nodes:
		if is_instance_valid(node) and (node as Enemy).is_alive():
			_hit(node, 1000)


func test_throws_a_fan_that_gets_past_its_own_body() -> void:
	var made: Array = await _meet()
	var world: Zone = made[0]
	check(await until(func() -> bool: return world.projectiles.active.size() == 3, 600), "three thrown")
	var full: float = world.player.health
	check(await until(func() -> bool: return world.player.health < full, 120), "and one arrives")


func test_posts_armour_and_crows_come() -> void:
	var made: Array = await _meet()
	var boss: Boss = made[1]
	await steps(3)
	_hit(boss, 100000)
	await steps(3)
	check(boss.phase == 1 and boss.nodes.size() == 3 and boss.is_armoured(), "three posts")
	check(Combatant.members(Combatant.Team.ENEMY).size() == 7, "and three crows")
	_break_posts(boss)
	check(not boss.is_armoured(), "the song is broken")
	_hit(boss, 100000)
	await steps(3)
	check(boss.phase == 2, "the last verse")
	var world: Zone = made[0]
	check(await until(func() -> bool: return world.hazards.active.size() >= 11, 1800), "rings close in")


## A blow that does not break a post must leave it standing still, without errors.
func test_a_struck_post_stays_put() -> void:
	var made: Array = await _meet()
	var boss: Boss = made[1]
	await steps(3)
	_hit(boss, 100000)
	await steps(3)
	var post: Enemy = boss.nodes[0]
	var from: Vector2 = post.ground_position
	_hit(post, 10)
	await steps(60)
	check(post.is_alive() and post.ground_position == from, "still there")


func test_the_song_is_taken_to_edward_only_after_the_king() -> void:
	new_hero()
	var quest: QuestData = Content.quests[&"the_kings_song"]
	GameState.hero.quests[quest.id] = {"done": false, "progress": {}}
	QuestLog.record(GameState.hero, ObjectiveData.Type.TALK, &"edward")
	check(QuestLog.progress(GameState.hero, quest, 1) == 0, "nothing to tell him yet")
	QuestLog.record(GameState.hero, ObjectiveData.Type.KILL, &"scarecrow_king")
	QuestLog.record(GameState.hero, ObjectiveData.Type.TALK, &"edward")
	check(QuestLog.state(GameState.hero, quest) == QuestLog.State.READY, "Marta waits to hear it")


func test_people_speak_of_the_new_year() -> void:
	new_hero()
	for id: StringName in [&"marta", &"osric", &"hanna", &"pete", &"nell", &"edward"]:
		var npc: NpcData = Content.npcs[id]
		GameState.hero.flags[WON] = true
		var lines: PackedStringArray = DialogueScreen.greeting(npc)
		GameState.hero.flags.erase(WON)
		var key: String = "NPC_EDWARD_SONG0" if id == &"edward" else "NPC_%s_HEALED" % str(id).to_upper()
		check(lines[0] == key, "%s: %s" % [id, lines])


func test_victory_heals_the_fields() -> void:
	var made: Array = await _meet()
	var world: Zone = made[0]
	var boss: Boss = made[1]
	check(world.find_children("*", "Blossom", true, false).is_empty(), "nothing grows yet")
	await steps(3)
	for i: int in 3:
		_hit(boss, 100000)
		await steps(3)
		_break_posts(boss)
	check(not boss.is_alive() and EchoWay.has_sight(), "fallen, and the sight is the hero's")
	check(not world.find_children("*", "Blossom", true, false).is_empty(), "shoots come up")
	check(await until(func() -> bool: return world.menus.top() is ReadScreen, 240), "it speaks")
	world.menus.close_all()


func _way() -> EchoWay:
	for node: Node in tree.get_nodes_in_group(Interactable.GROUP):
		if node is EchoWay:
			return node as EchoWay
	return null


func test_the_remembered_way_waits_for_the_sight() -> void:
	var world: Zone = await open_world(false, &"crimson_fields")
	await steps(5)
	var way: EchoWay = _way()
	check(way != null and way.can_interact(), "something shimmers")
	way.interact()
	check(not way.is_open(), "not heard yet")
	world.player.ground_position = Vector2(14.0, 20.0)
	for i: int in 90:
		world.player.move_ground(Vector2(-3.0, 0.0), 1.0 / 60.0)
		await tree.physics_frame
	check(world.player.ground_position.x > 12.5, "the way is shut, at %s" % world.player.ground_position)
	GameState.hero.flags[WON] = true
	way.interact()
	check(way.is_open() and not way.can_interact(), "opened")
	for i: int in 90:
		world.player.move_ground(Vector2(-3.0, 0.0), 1.0 / 60.0)
		await tree.physics_frame
	check(world.player.ground_position.x < 11.5, "inside, at %s" % world.player.ground_position)
	check(HeroState.from_dict(GameState.hero.to_dict()).flags.get(way.flag, false), "remembered")
