extends TestCase
## Skills in the running world, the town, its menus, and the whole loop from start to reload.

const OPEN: Vector2 = Vector2(8.5, 12.5)
const CLEARING: Vector2 = Vector2(13.5, 13.5)


func _wolf(world: Zone, at: Vector2) -> Enemy:
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", at)
	wolf.set_physics_process(false)
	wolf.max_health = 1000.0
	wolf.health = 1000.0
	return wolf


func _npc(world: Zone, id: StringName) -> Npc:
	for node: Node in world.entities.get_children():
		if node is Npc and (node as Npc).data.id == id:
			return node
	return null


## Walks up to someone (by teleporting) and presses interact.
func _use(world: Zone, target: Interactable, offset: Vector2 = Vector2(0.0, 0.9)) -> void:
	# Let an earlier interaction finish first.
	await steps(25)
	world.player.ground_position = WorldSpace.to_ground(target.position) + offset
	world.player.reset_physics_interpolation()
	await steps(3)
	world.player.intent.press(&"interact")
	world.player.intent.release(&"interact")
	await steps(3)


func _click(screen: Screen, name_of_button: String) -> bool:
	var button: Button = screen.find_child(name_of_button, true, false) as Button
	if button == null or button.disabled:
		return false
	button.pressed.emit()
	return true


## Reads to the last line, where the choices are.
func _read(screen: DialogueScreen) -> void:
	while screen.line < screen.lines.size() - 1:
		screen.advance()
		await steps(1)
	await steps(2)


func test_holding_attack_swings_heavily() -> void:
	var world: Zone = await open_world()
	world.player.ground_position = OPEN
	var wolf: Enemy = _wolf(world, OPEN + Vector2(1.3, 0.0))
	world.player.facing = Vector2.RIGHT
	var damage: Array[float] = []
	wolf.health_changed.connect(func(current: float, maximum: float) -> void: damage.append(maximum - current))
	world.player.intent.press(&"attack")
	await steps(5)
	check(world.player._runner.data == world.player.basic_attack, "the press is a quick slash")
	check(await until(func() -> bool: return world.player._runner.data == world.player.heavy_attack, 90), "held on, it turns heavy")
	await steps(60)
	check(damage.size() >= 2, "both hit")


func test_every_active_skill_works() -> void:
	var world: Zone = await open_world(false)
	var player: Player = world.player
	for skill: SkillData in Content.skills.values():
		if not skill.is_active():
			continue
		GameState.hero.skill_points = 1
		GameState.hero.skills.clear()
		GameState.hero.slots.fill(&"")
		Progression.learn(GameState.hero, skill.id)
		player.ground_position = OPEN
		player.facing = Vector2.RIGHT
		player.buffs.clear()
		player.refresh_stats()
		player.mana = player.max_mana
		var wolf: Enemy = _wolf(world, OPEN + Vector2(1.6, 0.0))
		player.intent.press(&"skill1")
		player.intent.release(&"skill1")
		await steps(70)
		if skill.kind == SkillData.Kind.BUFF:
			check(player.damage_taken < 1.0, "%s protects" % skill.id)
		else:
			check(wolf.health < 1000.0, "%s does damage" % skill.id)
		if skill.slow > 0.0:
			check(wolf.time_scale() < 1.0, "%s slows" % skill.id)
		check(player.mana < player.max_mana, "%s costs mana" % skill.id)
		wolf.free()


func test_town_is_safe_and_death_returns_there() -> void:
	var world: Zone = await open_world()
	check(world.data.safe_area.has_point(world.player.ground_position), "a new game starts in town")
	var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", world.player.ground_position + Vector2(3.0, 0.0))
	await steps(90)
	check(wolf.target == null, "wolves ignore a hero in town")
	var hit: HitInfo = HitInfo.new()
	hit.amount = 10000
	world.player.receive_hit(hit)
	world.player_position_to_hero()
	check(GameState.hero.position == Vector2.ZERO, "a fallen hero returns to the start")


func test_every_npc_and_resource_can_be_reached() -> void:
	var world: Zone = await open_world()
	await steps(5)
	var map: RID = world.get_world_2d().navigation_map
	var from: Vector2 = world.player.position
	var count: int = 0
	for node: Node in tree.get_nodes_in_group(Interactable.GROUP):
		var target: Interactable = node
		var path: PackedVector2Array = NavigationServer2D.map_get_path(map, from, target.position, true)
		var near: float = INF if path.is_empty() else WorldSpace.to_ground(path[-1]).distance_to(WorldSpace.to_ground(target.position))
		check(near <= target.reach, "%s at %s is out of reach" % [target.get_script().get_global_name(), WorldSpace.to_ground(target.position)])
		count += 1
	check(count >= 15, "found %d" % count)


func test_gathering_grows_back_and_shards_do_not() -> void:
	var world: Zone = await open_world()
	var spores: GatherNode
	var shard: GatherNode
	for node: Node in world.entities.get_children():
		if node is GatherNode:
			if (node as GatherNode).data.id == &"spore_patch":
				spores = node
			elif (node as GatherNode).data.id == &"sword_shard":
				shard = node
	await _use(world, spores)
	check(GameState.hero.count(&"mushroom_spores") == 1 and not spores.can_interact(), "gathered once")
	spores._process(100.0)
	check(spores.can_interact(), "grew back")
	var flag: StringName = shard.flag
	await _use(world, shard)
	check(GameState.hero.count(&"sword_shard") == 1, "took a shard")
	check(GameState.hero.flags.get(flag, false), "remembered")


func test_menus_pause_and_close() -> void:
	var world: Zone = await open_world()
	world.hud.menu_button.pressed.emit()
	await steps(2)
	check(world.menus.top() is PauseScreen and tree.paused, "paused")
	for screen: Screen in [CharacterScreen.new(), InventoryScreen.new(), SkillScreen.new(), JournalScreen.new(), SettingsScreen.new()]:
		world.menus.open(screen)
		await steps(2)
		var window: Rect2 = Rect2(Vector2.ZERO, world.hud.controls.get_viewport_rect().size)
		check(window.encloses(screen.get_global_rect()), "%s fits the screen: %s" % [screen.title_key, screen.get_global_rect()])
		world.menus.back()
	world.menus.close_all()
	check(not tree.paused and not world.menus.is_open(), "resumed")


func test_language_changes_at_once() -> void:
	var before: String = Settings.chosen_language
	Settings.set_language("en")
	var world: Zone = await open_world()
	world.menus.open(SettingsScreen.new())
	await steps(2)
	check(tr("MENU_PAUSE") == "Paused", "English first")
	check(_click(world.menus.top(), "language_uk"), "Ukrainian can be chosen")
	await steps(2)
	check(tr("MENU_PAUSE") == "Пауза" and world.hud._level.text == "Рів. 1", "switched: %s" % world.hud._level.text)
	check(not _click(world.menus.top(), "language_uk"), "the current language is not offered")
	world.menus.close_all()
	Settings.set_language(before)


func test_character_and_skill_screens_spend_points() -> void:
	var world: Zone = await open_world(false)
	GameState.hero.attribute_points = 1
	world.menus.open(CharacterScreen.new())
	await steps(2)
	check(_click(world.menus.top(), "vitality"), "plus button")
	await steps(2)
	check(world.player.max_health == 110.0, "health raised")
	world.menus.close_all()
	var screen: SkillScreen = SkillScreen.new()
	world.menus.open(screen)
	screen.choose(&"whirlwind")
	await steps(2)
	check(_click(screen, "Learn"), "learn button")
	check(GameState.hero.slots[0] == &"whirlwind", "learned and slotted")


func test_touching_the_menu_button_opens_the_menu() -> void:
	var world: Zone = await open_world()
	await steps(3)
	var at: Vector2 = world.hud.menu_button.get_global_rect().get_center()
	for pressed: bool in [true, false]:
		var event: InputEventScreenTouch = InputEventScreenTouch.new()
		event.position = tree.root.get_screen_transform() * at
		event.pressed = pressed
		Input.parse_input_event(event)
		await steps(3)
	check(world.menus.top() is PauseScreen, "a finger reaches the menus")


func test_main_menu_asks_before_replacing_a_save() -> void:
	new_hero()
	SaveService.write(GameState.save_path, GameState.hero)
	var menu: MainMenu = MainMenu.new()
	tree.root.add_child(menu)
	await steps(2)
	check(menu.buttons.has_node("MENU_CONTINUE"), "offers to continue")
	(menu.buttons.get_node("MENU_NEW") as Button).pressed.emit()
	await steps(3)
	check(menu.buttons.has_node("MENU_OVERWRITE_YES") and SaveService.exists(GameState.save_path), "asks first")
	menu.queue_free()


func test_full_loop_then_reload() -> void:
	var world: Zone = await open_world(false)
	GameState.autosave = true
	var hero: HeroState = GameState.hero

	# Choose a first skill.
	var skills: SkillScreen = SkillScreen.new()
	world.menus.open(skills)
	skills.choose(&"fireball")
	await steps(2)
	check(_click(skills, "Learn"), "learned Fireball")
	world.menus.close_all()

	# Take the quests in town.
	for pair: Array in [["edward", "heart_of_the_cycle"], ["tom", "wolves_at_the_door"]]:
		await _use(world, _npc(world, StringName(pair[0])))
		var talk: DialogueScreen = world.menus.top() as DialogueScreen
		check(talk != null, "%s talks" % pair[0])
		await _read(talk)
		check(_click(talk, "offer_" + pair[1]), "offered %s" % pair[1])
		await _read(talk)
		check(_click(talk, "Accept"), "accepted")
		await steps(2)
		world.menus.close_all()

	await _use(world, _npc(world, &"bran"))
	world.menus.close_all()
	await _use(world, _npc(world, &"edward"))
	var report: DialogueScreen = world.menus.top() as DialogueScreen
	await _read(report)
	check(_click(report, "report_heart_of_the_cycle"), "reported to Edward")
	await steps(2)
	world.menus.close_all()
	check(QuestLog.is_done(hero, &"heart_of_the_cycle"), "intro done")

	# Hunt in the clearing, collecting what drops.
	world.player.ground_position = CLEARING
	await steps(3)
	check(QuestLog.progress(hero, Content.quests[&"wolves_at_the_door"], 0) == 1, "found the clearing")
	for i: int in 5:
		var wolf: Enemy = world.spawn_enemy(&"corrupted_wolf", CLEARING + Vector2(1.5, 0.0))
		wolf.set_physics_process(false)
		var hit: HitInfo = HitInfo.new()
		hit.amount = 1000
		wolf.receive_hit(hit)
		await steps(60)
	check(QuestLog.state(hero, Content.quests[&"wolves_at_the_door"]) == QuestLog.State.READY, "five wolves")
	check(hero.coins > 15, "loot gave coins")
	await _use(world, _npc(world, &"tom"))
	var tom: DialogueScreen = world.menus.top() as DialogueScreen
	await _read(tom)
	check(_click(tom, "report_wolves_at_the_door"), "reported to Tom")
	await steps(2)
	world.menus.close_all()
	check(hero.count(&"hunters_charm") == 1 and hero.level >= 2, "charm and a level, level %d" % hero.level)

	# Craft and wear a sword.
	hero.add(&"living_wood", 2)
	hero.coins += 10
	await _use(world, _npc(world, &"bran"))
	var bran: DialogueScreen = world.menus.top() as DialogueScreen
	await _read(bran)
	check(_click(bran, "craft"), "opens crafting")
	await steps(2)
	check(_click(world.menus.top(), "make_worn_sword"), "crafted")
	await steps(2)
	world.menus.close_all()
	var power: float = world.player.stats[&"physical_power"]
	var bag: InventoryScreen = InventoryScreen.new()
	world.menus.open(bag)
	bag.choose(&"worn_sword", &"")
	await steps(2)
	bag._equip()
	await steps(2)
	world.menus.close_all()
	check(world.player.stats[&"physical_power"] > power, "equipment changes statistics")

	# Close the game and continue.
	await steps(3)
	world.player_position_to_hero()
	var expected: Dictionary = hero.to_dict()
	var stood: Vector2 = world.player.ground_position
	GameState.save_game()
	GameState.autosave = false
	world.queue_free()
	await tree.process_frame
	await tree.process_frame
	GameState.new_game()
	check(GameState.load_game(), "loaded")
	check(GameState.hero.to_dict() == expected, "same progress")
	var again: Zone = Zone.new()
	again.spawns_enemies = false
	tree.root.add_child(again)
	await steps(3)
	check(again.player.ground_position.distance_to(stood) < 0.2, "same place")
	check(again.player.stats[&"physical_power"] > 1.0, "same equipment")
	again.queue_free()
	_world = null


func test_the_pause_menu_saves_and_leaves_apart() -> void:
	var world: Zone = await open_world()
	world.menus.open(PauseScreen.new())
	await steps(2)
	(world.menus.top().find_child("MENU_SAVE", true, false) as Button).pressed.emit()
	await steps(2)
	check(SaveService.exists(GameState.save_path), "written")
	check(world.menus.top() is PauseScreen and world.menus.top().find_child("MENU_SAVED", true, false) != null,
			"says so, and the game stays")
	(world.menus.top().find_child("MENU_TO_TITLE", true, false) as Button).pressed.emit()
	check(await until(func() -> bool: return tree.current_scene is MainMenu, 120), "the title screen opens")
	if tree.current_scene != null:
		tree.current_scene.queue_free()
	await tree.process_frame
	await close()


func test_waystones_join_the_towns_whose_roads_are_open() -> void:
	new_hero()
	check(Waystone.destinations(&"willowbrook").is_empty(), "nowhere at first")
	GameState.hero.flags[&"defeated_ancient_root"] = true
	check(Waystone.destinations(&"willowbrook") == ([&"crimson_ford"] as Array[StringName]), "the Ford once its road opens")
	for town: StringName in Waystone.TOWNS:
		GameState.hero.flags[Waystone.TOWNS[town]] = true
		check(Content.zones[town].waystone != Vector2.ZERO, "%s has a stone" % town)
	Travel.go(&"sunhaven", Vector2.ZERO)
	await until(func() -> bool: return not Travel.busy, 20000)
	await steps(3)
	for to: StringName in [&"willowbrook", &"crimson_ford", &"frosthaven", &"last_refuge", &"sunhaven"]:
		var world: Zone = tree.current_scene as Zone
		var stone: Waystone = tree.get_nodes_in_group(Interactable.GROUP).filter(func(n: Node) -> bool: return n is Waystone)[0]
		stone.interact()
		await steps(2)
		(world.menus.top().find_child(to, true, false) as Button).pressed.emit()
		await until(func() -> bool: return not Travel.busy, 20000)
		await steps(3)
		world = tree.current_scene as Zone
		check(GameState.hero.zone == to, "stepped to %s" % to)
		var at: Vector2 = Content.zones[to].waystone + Waystone.ARRIVAL
		check(world.player.ground_position.distance_to(at) < 0.3, "and stands beside the stone in %s" % to)
	tree.current_scene.queue_free()
	await tree.process_frame
	await close()
