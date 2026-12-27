extends SceneTree
## Plays a short scripted fight and saves screenshots. Needs a display:
##   godot --path . --resolution 1600x720 -s tools/capture.gd -- --out=/some/folder
## Add --lang=uk for Ukrainian. With --stress, measures frame times with 15 wolves instead.

const STRESS_WOLVES: int = 15
const STRESS_FRAMES: int = 1200


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	var out: String = OS.get_user_data_dir()
	var stress: bool = false
	var language: String = "en"
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("--out="):
			out = argument.trim_prefix("--out=")
		stress = stress or argument == "--stress"
		if argument.begins_with("--lang="):
			language = argument.trim_prefix("--lang=")
	TranslationServer.set_locale(language)
	# A sample hero. Nothing is saved: autosave stays off.
	var state: Node = root.get_node("GameState")
	var progression: GDScript = load("res://systems/progression.gd")
	state.call("new_game")
	var hero: RefCounted = state.get("hero")
	hero.set("zone", &"test_valley")
	hero.set("level", 3)
	hero.set("skill_points", 5)
	hero.set("attribute_points", 3)
	hero.set("coins", 140)
	for id: StringName in [&"fireball", &"whirlwind", &"frost_nova"]:
		progression.call("learn", hero, id)
	for id: StringName in [&"worn_sword", &"leather_armor", &"living_wood", &"mushroom_spores", &"root_core", &"poisonous_gland"]:
		hero.call("add", id, 6 if id in [&"living_wood", &"mushroom_spores"] else 2)
	# Loaded by path, because this script is compiled before the autoloads exist.
	var world: Node = (load("res://world/zone.gd") as GDScript).new()
	world.set("spawns_enemies", false)
	root.add_child(world)
	if stress:
		await _stress(world)
	else:
		await _tour(world, out)
		await _menus(world, out)
	quit()


func _tour(world: Node, out: String) -> void:
	var player: Node = world.get("player")
	var intent: RefCounted = player.get("intent")
	await _wait(20)
	await _shot(out, "0_town")
	player.set("ground_position", Vector2(8.5, 12.5))
	await _wait(60)
	await _shot(out, "1_start")
	player.set("facing", Vector2.RIGHT)
	intent.call("press", &"attack")
	intent.call("release", &"attack")
	await _wait(9)
	await _shot(out, "1b_swing")
	await _wait(30)
	for offset: Vector2 in [Vector2(2.6, 0.0), Vector2(1.2, 1.0), Vector2(0.0, 3.5)]:
		world.call("spawn_enemy", &"corrupted_wolf", Vector2(8.5, 12.5) + offset)
	player.set("ground_position", Vector2(8.5, 12.5))
	player.set("facing", Vector2.RIGHT)
	await _wait(50)
	await _shot(out, "2_warning")
	intent.call("press", &"attack")
	await _wait(9)
	await _shot(out, "3_fight")
	intent.call("release", &"attack")
	await _wait(25)
	intent.call("press", &"skill1")
	await _wait(20)
	await _shot(out, "4_fireball")
	await _wait(9)
	await _shot(out, "5_burst")
	for wolf: Node in player.call("opponents").duplicate():
		wolf.queue_free()
	player.set("ground_position", Vector2(6.6, 3.4))
	await _wait(70)
	await _shot(out, "6_behind_wall")
	player.set("ground_position", Vector2(16.9, 9.5))
	await _wait(80)
	await _shot(out, "7_bridge")


func _menus(world: Node, out: String) -> void:
	var menus: Node = world.get("menus")
	var npcs: Dictionary = root.get_node("Content").get("npcs")
	var screens: Dictionary[String, Array] = {
		"m1_pause": ["pause_screen"], "m2_character": ["character_screen"], "m3_inventory": ["inventory_screen"],
		"m4_skills": ["skill_screen"], "m5_journal": ["journal_screen"], "m6_dialogue": ["dialogue_screen", &"mira"],
		"m7_shop": ["shop_screen", &"mira"], "m8_craft": ["craft_screen", &"lina"], "m9_settings": ["settings_screen"],
	}
	var state: Node = root.get_node("GameState")
	var quests: Dictionary = root.get_node("Content").get("quests")
	state.call("accept_quest", quests[&"wolves_at_the_door"])
	for title: String in screens:
		var spec: Array = screens[title]
		var script: GDScript = load("res://ui/screens/%s.gd" % spec[0])
		var screen: Node = script.new(npcs[spec[1]]) if spec.size() > 1 else script.new()
		menus.call("open", screen)
		if title == "m3_inventory":
			screen.call("choose", &"leather_armor", &"")
		if title == "m4_skills":
			screen.call("choose", &"whirlwind")
		await _frames(6)
		await _shot(out, title)
		menus.call("close_all")
		await _frames(2)
	var menu: Node = (load("res://ui/main_menu.gd") as GDScript).new()
	world.queue_free()
	await _frames(2)
	root.add_child(menu)
	await _frames(6)
	await _shot(out, "m0_title")


func _frames(count: int) -> void:
	for i: int in count:
		await process_frame


func _stress(world: Node) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var player: Node = world.get("player")
	player.set("max_health", 1.0e9)
	player.set("health", 1.0e9)
	player.set("max_mana", 1.0e9)
	player.set("ground_position", Vector2(8.5, 12.5))
	for i: int in STRESS_WOLVES:
		var wolf: Node = world.call("spawn_enemy", &"corrupted_wolf", Vector2(8.5, 12.5) + Vector2.from_angle(TAU * i / STRESS_WOLVES) * 4.0)
		wolf.set("max_health", 1.0e9)
		wolf.set("health", 1.0e9)
	var intent: RefCounted = player.get("intent")
	intent.call("press", &"attack")
	var times: PackedFloat32Array = PackedFloat32Array()
	var last: int = Time.get_ticks_usec()
	for i: int in STRESS_FRAMES + 60:
		if i % 30 == 0:
			(player.get("skill_cooldowns") as Dictionary).clear()
			intent.call("press", &"skill1")
		await process_frame
		var now: int = Time.get_ticks_usec()
		if i >= 60:
			times.append((now - last) / 1000.0)
		last = now
	times.sort()
	print("Desktop only, not a phone. %d wolves, %d frames." % [STRESS_WOLVES, times.size()])
	print("Median %.2f ms, 99%% %.2f ms, worst %.2f ms, draw calls %d" % [
		times[times.size() / 2], times[int(times.size() * 0.99)], times[-1],
		Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)])


func _wait(ticks: int) -> void:
	for i: int in ticks:
		await physics_frame


func _shot(out: String, title: String) -> void:
	await RenderingServer.frame_post_draw
	var path: String = out.path_join(title + ".png")
	var error: Error = root.get_texture().get_image().save_png(path)
	if error != OK:
		push_error("Could not save %s: %s" % [path, error_string(error)])
