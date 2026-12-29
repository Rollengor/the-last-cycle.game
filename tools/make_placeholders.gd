extends SceneTree
## Generates the placeholder icons, effects and sounds. Needs a display. Run it through tools/make_placeholders.sh.

const OUT: String = "res://assets/placeholders/"

class Painter extends Node2D:
	var job: Callable

	func _draw() -> void:
		job.call(self)


var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _initialize() -> void:
	_run()


func _run() -> void:
	for folder: String in ["effects", "ui", "audio"]:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT + folder))
	await _interface()
	_sounds()
	print("Placeholders written to ", OUT)
	quit()


func _save(path: String, size: Vector2i, job: Callable) -> void:
	_rng.seed = hash(path)
	var viewport: SubViewport = SubViewport.new()
	viewport.size = size
	viewport.transparent_bg = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
	var painter: Painter = Painter.new()
	painter.job = job
	viewport.add_child(painter)
	root.add_child(viewport)
	await process_frame
	await RenderingServer.frame_post_draw
	var image: Image = viewport.get_texture().get_image()
	var error: Error = image.save_png(ProjectSettings.globalize_path(OUT + path + ".png"))
	if error != OK:
		push_error("Could not save %s: %s" % [path, error_string(error)])
	viewport.queue_free()


func _icon(path: String, shape: String, color: Color) -> void:
	await _save(path, Vector2i(128, 128), _draw_icon.bind(shape, color))


func _draw_icon(c: CanvasItem, shape: String, color: Color) -> void:
	var light: Color = color.lightened(0.45)
	match shape:
		"sword":
			c.draw_line(Vector2(36, 92), Vector2(104, 24), color, 16, true)
			c.draw_line(Vector2(30, 68), Vector2(60, 98), Color("c79a3e"), 11, true)
			c.draw_line(Vector2(22, 106), Vector2(42, 86), Color("7a5236"), 12, true)
		"armor":
			c.draw_colored_polygon(PackedVector2Array([Vector2(24, 28), Vector2(50, 18), Vector2(64, 34), Vector2(78, 18), Vector2(104, 28), Vector2(94, 58), Vector2(92, 110), Vector2(36, 110), Vector2(34, 58)]), color)
			c.draw_line(Vector2(64, 36), Vector2(64, 108), light, 5, true)
		"charm":
			c.draw_arc(Vector2(64, 48), 34, 0, TAU, 32, Color("7a5236"), 6, true)
			c.draw_circle(Vector2(64, 86), 24, color, true, -1.0, true)
			c.draw_circle(Vector2(56, 78), 7, light, true, -1.0, true)
		"potion":
			c.draw_rect(Rect2(52, 16, 24, 34), Color("cfdadd"))
			c.draw_rect(Rect2(48, 10, 32, 13), Color("8a5f3a"))
			c.draw_circle(Vector2(64, 78), 37, Color("cfdadd"), true, -1.0, true)
			c.draw_circle(Vector2(64, 80), 30, color, true, -1.0, true)
			c.draw_circle(Vector2(53, 69), 8, light, true, -1.0, true)
		"coin":
			for at: Vector2 in [Vector2(48, 82), Vector2(80, 76), Vector2(62, 48)]:
				c.draw_circle(at, 27, color.darkened(0.25), true, -1.0, true)
				c.draw_circle(at, 20, color, true, -1.0, true)
		"gem":
			c.draw_colored_polygon(PackedVector2Array([Vector2(64, 10), Vector2(106, 52), Vector2(64, 118), Vector2(22, 52)]), color)
			c.draw_colored_polygon(PackedVector2Array([Vector2(64, 10), Vector2(84, 52), Vector2(64, 118), Vector2(44, 52)]), light)
		"burst":
			for i: int in 8:
				var direction: Vector2 = Vector2.from_angle(TAU * i / 8.0)
				c.draw_line(Vector2(64, 64) + direction * 22, Vector2(64, 64) + direction * 54, color, 12, true)
			c.draw_circle(Vector2(64, 64), 24, light, true, -1.0, true)
		"ring":
			c.draw_arc(Vector2(64, 64), 42, 0.4, TAU, 40, color, 16, true)
			c.draw_arc(Vector2(64, 64), 20, PI, TAU + 2.0, 24, light, 10, true)
		"shield":
			c.draw_colored_polygon(PackedVector2Array([Vector2(24, 20), Vector2(104, 20), Vector2(96, 80), Vector2(64, 116), Vector2(32, 80)]), color)
			c.draw_line(Vector2(64, 28), Vector2(64, 104), light, 8, true)
		"arrow":
			for i: int in 3:
				var x: float = 22.0 + i * 30.0
				c.draw_polyline(PackedVector2Array([Vector2(x, 32), Vector2(x + 28, 64), Vector2(x, 96)]), color.lightened(i * 0.2), 12, true)


func _icons() -> void:
	var items: Dictionary[String, Array] = {
		"coin": ["coin", "e6b93c"], "poisonous_gland": ["gem", "7fae3e"], "mushroom_spores": ["burst", "c9743f"],
		"root_core": ["charm", "6fbf5a"], "sword_shard": ["gem", "aab4bd"], "mana_potion": ["potion", "3f7fc4"],
		"regrowth_tonic": ["potion", "58a85a"], "worn_sword": ["sword", "9a9a94"], "living_root_sword": ["sword", "7fae3e"],
		"living_root_sword_1": ["sword", "b8e05a"], "family_blade": ["sword", "c58bff"], "padded_vest": ["armor", "8a7a62"],
		"leather_armor": ["armor", "8a5f3a"], "wooden_shield": ["shield", "8a5f3a"], "iron_shield": ["shield", "9aa0ac"], "hunters_charm": ["charm", "d9d2c0"], "blossom_pendant": ["charm", "e79ab8"],
	}
	for id: String in items:
		await _icon("ui/" + id, items[id][0], Color(items[id][1] as String))
	var skills: Dictionary[String, Array] = {
		"powerful_strike": ["sword", "e2733a"], "whirlwind": ["ring", "e2733a"], "defensive_stance": ["shield", "c79a3e"],
		"critical_blow": ["burst", "d8483a"], "heavy_impact": ["gem", "b8562f"], "sure_guard": ["shield", "5fae7a"],
		"piercing_strike": ["sword", "5fae7a"], "improved_critical": ["burst", "7fc45a"], "swift_movement": ["arrow", "9ccc55"],
		"evasion_mastery": ["ring", "5fae7a"], "frost_nova": ["burst", "6cc0ee"], "arcane_explosion": ["burst", "a96cf0"],
		"mana_efficiency": ["potion", "6a7ff0"], "elemental_mastery": ["gem", "a96cf0"],
	}
	for id: String in skills:
		await _icon("ui/skill_" + id, skills[id][0], Color(skills[id][1] as String))
	await _icon("ui/interact", "gem", Color("e6b93c"))


func _interface() -> void:
	await _icons()
	await _save("effects/fireball", Vector2i(72, 48), func(c: CanvasItem) -> void:
		c.draw_colored_polygon(PackedVector2Array([Vector2(2, 24), Vector2(46, 7), Vector2(46, 41)]), Color(1.0, 0.45, 0.12, 0.75))
		c.draw_circle(Vector2(48, 24), 18, Color("ff7a26"), true, -1.0, true)
		c.draw_circle(Vector2(50, 23), 12, Color("ffc24a"), true, -1.0, true)
		c.draw_circle(Vector2(52, 22), 6, Color("fff4cf"), true, -1.0, true))
	await _save("ui/attack", Vector2i(128, 128), func(c: CanvasItem) -> void:
		c.draw_line(Vector2(38, 90), Vector2(102, 26), Color("dfe4e8"), 14, true)
		c.draw_line(Vector2(30, 68), Vector2(60, 98), Color("c79a3e"), 11, true)
		c.draw_line(Vector2(24, 104), Vector2(42, 86), Color("7a5236"), 12, true))
	await _save("ui/block", Vector2i(128, 128), func(c: CanvasItem) -> void:
		c.draw_colored_polygon(PackedVector2Array([Vector2(24, 22), Vector2(104, 22), Vector2(104, 66), Vector2(64, 114), Vector2(24, 66)]), Color("9aa0ac"))
		c.draw_colored_polygon(PackedVector2Array([Vector2(36, 34), Vector2(92, 34), Vector2(92, 62), Vector2(64, 96), Vector2(36, 62)]), Color("8a5f3a"))
		c.draw_circle(Vector2(64, 56), 11, Color("dfe4e8"), true, -1.0, true))
	await _save("ui/skill_fireball", Vector2i(128, 128), func(c: CanvasItem) -> void:
		c.draw_colored_polygon(PackedVector2Array([Vector2(64, 8), Vector2(96, 54), Vector2(92, 98), Vector2(64, 118), Vector2(34, 98), Vector2(32, 60), Vector2(48, 66)]), Color("f0642a"))
		c.draw_colored_polygon(PackedVector2Array([Vector2(66, 48), Vector2(82, 80), Vector2(64, 110), Vector2(46, 84)]), Color("ffcf56")))
	await _save("ui/health_potion", Vector2i(128, 128), func(c: CanvasItem) -> void:
		c.draw_rect(Rect2(52, 16, 24, 34), Color("cfdadd"))
		c.draw_rect(Rect2(48, 10, 32, 13), Color("8a5f3a"))
		c.draw_circle(Vector2(64, 78), 37, Color("cfdadd"), true, -1.0, true)
		c.draw_circle(Vector2(64, 80), 30, Color("c8453b"), true, -1.0, true)
		c.draw_circle(Vector2(53, 69), 8, Color("f2a097"), true, -1.0, true))
	await _save("ui/living_wood", Vector2i(128, 128), func(c: CanvasItem) -> void:
		c.draw_line(Vector2(24, 98), Vector2(98, 34), Color("5a4430"), 26, true)
		c.draw_line(Vector2(24, 92), Vector2(94, 32), Color("8d6b48"), 12, true)
		c.draw_circle(Vector2(98, 28), 15, Color("7fae3e"), true, -1.0, true)
		c.draw_circle(Vector2(62, 42), 11, Color("9ccc55"), true, -1.0, true))


func _sounds() -> void:
	# Each: length, start pitch, end pitch, noise share, volume.
	_sound("swing", 0.16, 500.0, 160.0, 0.95, 0.35)
	_sound("hit", 0.14, 190.0, 60.0, 0.45, 0.8)
	_sound("fireball", 0.35, 170.0, 420.0, 0.7, 0.5)
	_sound("burst", 0.45, 130.0, 35.0, 0.6, 0.9)
	_sound("wolf", 0.32, 210.0, 105.0, 0.35, 0.6)
	_sound("pickup", 0.18, 620.0, 1150.0, 0.0, 0.4)
	_sound("button", 0.22, 380.0, 640.0, 0.05, 0.4)
	_sound("hurt", 0.22, 260.0, 110.0, 0.3, 0.7)
	_sound("level", 0.6, 330.0, 990.0, 0.0, 0.6)


func _sound(sound: String, length: float, from: float, to: float, noise: float, volume: float) -> void:
	const RATE: int = 22050
	_rng.seed = hash(sound)
	var data: PackedByteArray = PackedByteArray()
	var count: int = int(length * RATE)
	data.resize(count * 2)
	var phase: float = 0.0
	var smooth: float = 0.0
	for i: int in count:
		var t: float = float(i) / count
		phase += TAU * lerpf(from, to, t) / RATE
		smooth = lerpf(smooth, _rng.randf_range(-1.0, 1.0), 0.35)
		var envelope: float = minf(t * 25.0, 1.0) * pow(1.0 - t, 2.0)
		var value: float = lerpf(sin(phase), smooth * 1.6, noise) * envelope * volume
		data.encode_s16(i * 2, int(clampf(value, -1.0, 1.0) * 32000.0))
	var wav: AudioStreamWAV = AudioStreamWAV.new()
	wav.format = AudioStreamWAV.FORMAT_16_BITS
	wav.mix_rate = RATE
	wav.data = data
	wav.save_to_wav(ProjectSettings.globalize_path(OUT + "audio/" + sound + ".wav"))
