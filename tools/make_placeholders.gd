extends SceneTree
## Generates every placeholder image and sound. Needs a display. Run it through tools/make_placeholders.sh.

const OUT: String = "res://assets/placeholders/"
const FRAME: int = 192
const FEET: Vector2 = Vector2(96.0, 153.6)
const HERO: Dictionary[String, int] = {
	"idle": 4, "walk": 8, "run": 8, "attack": 6, "heavy": 6, "skill": 6, "interact": 4, "dodge": 5, "hit": 3, "death": 6,
}
## Name to clothes, cloak, hair and height.
const NPCS: Dictionary[String, Array] = {
	"edward": ["8a8f9c", "4a4e68", "e8e6e0", 0.95], "mira": ["7b9e5a", "8c5a9c", "b5502f", 0.94],
	"bran": ["6b5a4c", "3f3530", "2b211c", 1.06], "lina": ["b98a4a", "6e4b2c", "d9b45c", 0.96], "tom": ["5d7047", "4a5436", "6b4a2c", 1.0],
}
const WOLF: Dictionary[String, int] = {"idle": 4, "walk": 8, "run": 8, "attack": 6, "hit": 3, "death": 6}


## Draws rounded limbs given in metres (x forward, y to the character's right, z up), sorted by depth.
class Puppet:
	var canvas: CanvasItem
	var origin: Vector2
	var yaw: float
	var parts: Array[Array] = []

	func at(p: Vector3) -> Vector2:
		var g: Vector2 = Vector2(p.x, p.y).rotated(yaw)
		return origin + Vector2((g.x - g.y) * 64.0, (g.x + g.y) * 32.0 - p.z * 78.0)

	func depth(p: Vector3) -> float:
		var g: Vector2 = Vector2(p.x, p.y).rotated(yaw)
		return g.x + g.y + p.z * 0.35

	func limb(a: Vector3, b: Vector3, ra: float, rb: float, color: Color) -> void:
		parts.append([(depth(a) + depth(b)) * 0.5, a, b, ra, rb, color])

	func flush() -> void:
		parts.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
		for p: Array in parts:
			var color: Color = p[5]
			for layer: Array in [[0.0, 1.0, color.darkened(0.42)], [0.12, 0.84, color], [0.36, 0.42, color.lightened(0.22)]]:
				var ra: float = p[3] * 78.0
				var rb: float = p[4] * 78.0
				var shift: Vector2 = Vector2(-0.7, -0.7) * layer[0]
				_capsule(at(p[1]) + shift * ra, at(p[2]) + shift * rb, ra * layer[1], rb * layer[1], layer[2])
		parts.clear()

	func _capsule(a: Vector2, b: Vector2, ra: float, rb: float, color: Color) -> void:
		canvas.draw_circle(a, ra, color, true, -1.0, true)
		canvas.draw_circle(b, rb, color, true, -1.0, true)
		if a.distance_to(b) < 0.5:
			return
		var side: Vector2 = (b - a).normalized().orthogonal()
		canvas.draw_colored_polygon(PackedVector2Array([a + side * ra, b + side * rb, b - side * rb, a - side * ra]), color)


class Painter extends Node2D:
	var job: Callable

	func _draw() -> void:
		job.call(self)


## Top left of the tile being drawn in the atlas.
var _corner: Vector2 = Vector2.ZERO
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _initialize() -> void:
	_run()


func _run() -> void:
	for folder: String in ["hero", "wolf", "npc", "world", "effects", "ui", "audio"]:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT + folder))
	for anim: String in HERO:
		await _sheet("hero/hero_" + anim, HERO[anim], _hero.bind(anim))
	for anim: String in WOLF:
		await _sheet("wolf/wolf_" + anim, WOLF[anim], _wolf.bind(anim))
	for npc: String in NPCS:
		await _sheet("npc/%s_idle" % npc, 4, _npc.bind(npc))
	await _world()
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


func _sheet(path: String, frames: int, pose: Callable) -> void:
	await _save(path, Vector2i(FRAME * frames, FRAME * 8), func(canvas: CanvasItem) -> void:
		for row: int in 8:
			for i: int in frames:
				var puppet: Puppet = Puppet.new()
				puppet.canvas = canvas
				puppet.origin = Vector2(i * FRAME, row * FRAME) + FEET
				puppet.yaw = row * PI / 4.0 - PI / 4.0
				pose.call(puppet, i, frames)
				puppet.flush())


func _npc(p: Puppet, i: int, frames: int, npc: String) -> void:
	var look: Array = NPCS[npc]
	_hero(p, i, frames, "idle", Color(look[0] as String), Color(look[1] as String), Color(look[2] as String), look[3], false)


func _hero(p: Puppet, i: int, frames: int, anim: String, cloth: Color = Color("4b7f8c"),
		cloak: Color = Color("b5503c"), hair: Color = Color("5c3a22"), height: float = 1.0, armed: bool = true) -> void:
	var t: float = float(i) / frames
	var end: float = float(i) / maxf(1.0, frames - 1)
	var stride: float = {"walk": 0.2, "run": 0.36}.get(anim, 0.0) * sin(TAU * t)
	var bob: float = {"idle": 0.012, "walk": 0.02, "run": 0.045}.get(anim, 0.0) * sin(TAU * t * (1.0 if anim == "idle" else 2.0))
	var lean: float = {"run": 0.16, "walk": 0.05}.get(anim, 0.0)
	var crouch: float = 0.0
	# Sword arm: horizontal swing angle, and how far the hand is raised.
	var swing: float = 0.5
	var raise: float = 0.0
	var off_hand: Vector3 = Vector3(0.12 - stride, -0.32, 0.78)
	match anim:
		"attack":
			swing = [1.7, 2.1, 0.7, -0.7, -1.1, -0.4][i]
			raise = [0.25, 0.4, 0.2, 0.05, 0.0, 0.0][i]
			lean = [-0.06, -0.1, 0.16, 0.2, 0.14, 0.05][i]
		"heavy":
			swing = [2.2, 2.8, 0.9, -1.2, -1.7, -0.8][i]
			raise = [0.5, 0.75, 0.3, 0.0, 0.0, 0.0][i]
			lean = [-0.1, -0.18, 0.22, 0.3, 0.2, 0.08][i]
		"interact":
			off_hand = Vector3([0.3, 0.55, 0.55, 0.3][i], -0.2, [0.8, 0.72, 0.72, 0.8][i])
			lean = [0.06, 0.18, 0.18, 0.06][i]
		"skill":
			off_hand = Vector3([0.05, -0.05, 0.6, 0.62, 0.45, 0.25][i], -0.24, [0.95, 1.1, 1.12, 1.12, 1.0, 0.85][i])
			lean = [-0.05, -0.1, 0.12, 0.14, 0.08, 0.02][i]
		"dodge":
			crouch = sin(PI * (0.15 + 0.7 * end)) * 0.36
			lean = 0.42
			stride = 0.34
			swing = 2.4
		"hit":
			lean = [-0.24, -0.18, -0.08][i]
			crouch = 0.06
	var fall: float = end if anim == "death" else 0.0
	var tip: Callable = func(v: Vector3) -> Vector3:
		if fall == 0.0:
			return v
		var angle: float = fall * fall * 1.45
		return Vector3(v.x * cos(angle) - v.z * sin(angle), v.y, maxf(0.09, v.x * sin(angle) + v.z * cos(angle)))
	var hip: Vector3 = Vector3(0.0, 0.0, (0.78 - crouch + bob) * height)
	var chest: Vector3 = Vector3(lean, 0.0, (1.2 - crouch * 1.4 + bob) * height)
	var head: Vector3 = Vector3(lean * 1.45, 0.0, (1.53 - crouch * 1.7 + bob) * height)
	var leather: Color = Color("7a5236")
	var skin: Color = Color("e0ac7e")
	for side: float in [-1.0, 1.0]:
		var step: float = stride * side
		var knee: Vector3 = Vector3(step * 0.6 + crouch * 0.5, side * 0.12, 0.42 - crouch * 0.4)
		var foot: Vector3 = Vector3(step, side * 0.12, 0.07 + maxf(0.0, -step) * 0.35)
		p.limb(tip.call(hip + Vector3(0.0, side * 0.1, 0.0)), tip.call(knee), 0.095, 0.08, leather.darkened(0.2))
		p.limb(tip.call(knee), tip.call(foot), 0.08, 0.07, leather)
	p.limb(tip.call(hip), tip.call(chest), 0.16, 0.2, cloth)
	p.limb(tip.call(chest + Vector3(-0.13, 0.0, 0.08)), tip.call(hip + Vector3(-0.26 - absf(stride) * 0.5 - lean * 0.6, 0.0, -0.22)), 0.15, 0.2, cloak)
	p.limb(tip.call(head), tip.call(head + Vector3(0.02, 0.0, 0.02)), 0.15, 0.15, skin)
	p.limb(tip.call(head + Vector3(-0.05, 0.0, 0.06)), tip.call(head + Vector3(-0.03, 0.0, 0.1)), 0.16, 0.13, hair)
	var left_shoulder: Vector3 = chest + Vector3(0.0, -0.22, 0.06)
	p.limb(tip.call(left_shoulder), tip.call(Vector3(off_hand.x + lean, off_hand.y, off_hand.z - crouch)), 0.075, 0.06, cloth.lightened(0.1))
	var shoulder: Vector3 = chest + Vector3(0.0, 0.22, 0.06)
	var pointing: Vector3 = Vector3(cos(swing), sin(swing), 0.0)
	var hand: Vector3 = shoulder + pointing * 0.36 + Vector3(stride * 0.4, 0.0, raise - 0.28)
	var blade: Vector3 = pointing * 0.6 + Vector3(0.0, 0.0, 0.32 if anim not in ["attack", "heavy"] else 0.12)
	p.limb(tip.call(shoulder), tip.call(hand), 0.075, 0.06, cloth.lightened(0.1))
	if armed:
		p.limb(tip.call(hand), tip.call(hand + blade), 0.035, 0.02, Color("d9dde2"))
		p.limb(tip.call(hand), tip.call(hand + blade * 0.08), 0.06, 0.06, Color("c79a3e"))


func _wolf(p: Puppet, i: int, frames: int, anim: String) -> void:
	var t: float = float(i) / frames
	var end: float = float(i) / maxf(1.0, frames - 1)
	var stride: float = {"walk": 0.12, "run": 0.27}.get(anim, 0.0) * sin(TAU * t)
	var body: float = 0.52 + {"idle": 0.012, "walk": 0.015, "run": 0.06}.get(anim, 0.0) * sin(TAU * t)
	var pitch: float = {"run": 0.05}.get(anim, 0.0) * cos(TAU * t)
	var reach: float = 0.0
	var shift: float = 0.0
	match anim:
		"attack":
			body = [0.42, 0.34, 0.66, 0.6, 0.42, 0.5][i]
			pitch = [-0.1, -0.14, 0.16, 0.02, -0.08, 0.0][i]
			reach = [0.0, -0.05, 0.3, 0.3, 0.08, 0.0][i]
			shift = [-0.08, -0.16, 0.05, 0.05, 0.0, 0.0][i]
		"hit":
			shift = [-0.16, -0.1, -0.04][i]
			pitch = 0.1
		"death":
			body = lerpf(0.5, 0.17, end)
	var side_fall: float = end * 0.28 if anim == "death" else 0.0
	var fur: Color = Color("6d6672")
	var rot: Color = Color("7fae3e")
	var rear: Vector3 = Vector3(-0.36 + shift, side_fall, body - pitch)
	var front: Vector3 = Vector3(0.3 + shift, side_fall, body + 0.05 + pitch)
	var head: Vector3 = front + Vector3(0.32 + reach * 0.3, 0.0, 0.14 + pitch * 0.5)
	for side: float in [-1.0, 1.0]:
		var spread: Vector3 = Vector3(0.0, side * 0.13, -0.06)
		var front_foot: Vector3 = Vector3(front.x + stride * side + reach, side * 0.14 + side_fall * 1.8, 0.05 + maxf(0.0, reach) * 0.9)
		var rear_foot: Vector3 = Vector3(rear.x - stride * side - reach * 0.7, side * 0.14 + side_fall * 1.8, 0.05 + maxf(0.0, reach) * 0.3)
		p.limb(front + spread, front_foot, 0.085, 0.05, fur.darkened(0.15))
		p.limb(rear + spread, rear_foot, 0.1, 0.05, fur.darkened(0.15))
		p.limb(head + Vector3(-0.06, side * 0.08, 0.1), head + Vector3(-0.09, side * 0.1, 0.22), 0.05, 0.02, fur.darkened(0.25))
		p.limb(head + Vector3(0.1, side * 0.075, 0.05), head + Vector3(0.11, side * 0.075, 0.05), 0.024, 0.024, Color("ffd04a"))
	p.limb(rear, front, 0.18, 0.22, fur)
	p.limb(front, head, 0.17, 0.12, fur.lightened(0.06))
	p.limb(head, head + Vector3(0.22, 0.0, -0.06), 0.12, 0.055, fur.lightened(0.12))
	p.limb(rear, rear + Vector3(-0.36, 0.0, 0.1 + stride * 0.3), 0.08, 0.04, fur)
	for spike: float in [0.1, 0.45, 0.8]:
		var base: Vector3 = rear.lerp(front, spike) + Vector3(0.0, 0.0, 0.15)
		p.limb(base, base + Vector3(-0.09, 0.0, 0.22), 0.05, 0.012, rot)


func _diamond(canvas: CanvasItem, color: Color) -> void:
	canvas.draw_set_transform(_corner)
	canvas.draw_colored_polygon(PackedVector2Array([Vector2(63, 0), Vector2(65, 0), Vector2(128, 31.5), Vector2(128, 32.5), Vector2(65, 64), Vector2(63, 64), Vector2(0, 32.5), Vector2(0, 31.5)]), color)
	canvas.draw_set_transform(Vector2.ZERO)


func _inside_diamond() -> Vector2:
	var g: Vector2 = Vector2(_rng.randf_range(0.08, 0.92), _rng.randf_range(0.08, 0.92))
	return _corner + Vector2(64.0 + (g.x - g.y) * 64.0, (g.x + g.y) * 32.0)


func _grass(c: CanvasItem, flowers: bool) -> void:
	_diamond(c, Color("557d42"))
	for i: int in 26:
		var at: Vector2 = _inside_diamond()
		var shade: Color = Color("6d9a4e") if i % 2 else Color("496f3b")
		c.draw_line(at, at + Vector2(_rng.randf_range(-3, 3), _rng.randf_range(-7, -3)), shade, 1.6, true)
	if flowers:
		for i: int in 3:
			c.draw_circle(_inside_diamond(), 2.2, Color("f2d7e2"))


func _path(c: CanvasItem) -> void:
	_diamond(c, Color("94795a"))
	for i: int in 16:
		c.draw_set_transform(_inside_diamond(), 0.0, Vector2(1.0, 0.5))
		c.draw_circle(Vector2.ZERO, _rng.randf_range(2, 6), Color("a78c69") if i % 2 else Color("80674b"))
	c.draw_set_transform(Vector2.ZERO)


func _water(c: CanvasItem) -> void:
	_diamond(c, Color("3d7f93"))
	for i: int in 7:
		var at: Vector2 = _inside_diamond()
		c.draw_line(at - Vector2(9, 0), at + Vector2(9, 0), Color(0.65, 0.88, 0.92, 0.45), 1.8, true)


func _world() -> void:
	# One atlas for all ground tiles, so that the whole ground is drawn in a few calls.
	await _save("world/ground", Vector2i(128 * 5, 64), func(c: CanvasItem) -> void:
		for i: int in 5:
			_corner = Vector2(i * 128.0, 0.0)
			if i < 3:
				_grass(c, i == 2)
			elif i == 3:
				_path(c)
			else:
				_water(c))
	await _save("world/tree_a", Vector2i(190, 270), _tree.bind(Color("4f8a45"), 95.0))
	await _save("world/tree_b", Vector2i(190, 270), _tree.bind(Color("d59db4"), 95.0))
	await _save("world/bush", Vector2i(110, 80), func(c: CanvasItem) -> void:
		_leaves(c, Vector2(55, 48), Vector2(34, 18), 16.0, 14, Color("4c7d40")))
	await _save("world/rock", Vector2i(130, 100), func(c: CanvasItem) -> void:
		var base: PackedVector2Array = PackedVector2Array([Vector2(8, 74), Vector2(24, 34), Vector2(58, 10), Vector2(98, 24), Vector2(122, 66), Vector2(92, 94), Vector2(40, 96)])
		c.draw_colored_polygon(base, Color("5d6167"))
		c.draw_colored_polygon(PackedVector2Array([Vector2(24, 34), Vector2(58, 10), Vector2(98, 24), Vector2(66, 48)]), Color("a3a8a6"))
		c.draw_colored_polygon(PackedVector2Array([Vector2(8, 74), Vector2(24, 34), Vector2(66, 48), Vector2(56, 95), Vector2(40, 96)]), Color("7f858a"))
		for i: int in 9:
			c.draw_circle(Vector2(_rng.randf_range(28, 84), _rng.randf_range(24, 44)), _rng.randf_range(3, 6), Color(0.42, 0.58, 0.3, 0.7)))
	await _save("world/wall", Vector2i(128, 152), _wall)
	await _save("world/house", Vector2i(128, 176), _house)
	await _save("world/spores", Vector2i(72, 56), func(c: CanvasItem) -> void:
		for at: Vector2 in [Vector2(20, 34), Vector2(40, 24), Vector2(52, 40)]:
			c.draw_line(at, at + Vector2(0, 16), Color("e8dcc0"), 6, true)
			c.draw_circle(at, 12, Color("c9743f"), true, -1.0, true)
			c.draw_circle(at + Vector2(-3, -3), 3, Color("ffe9b0"), true, -1.0, true))
	await _save("world/web", Vector2i(80, 70), func(c: CanvasItem) -> void:
		var middle: Vector2 = Vector2(40, 35)
		for i: int in 8:
			c.draw_line(middle, middle + Vector2.from_angle(TAU * i / 8.0) * 32.0, Color(0.92, 0.94, 0.96, 0.85), 1.5, true)
		for ring: float in [10.0, 19.0, 28.0]:
			c.draw_arc(middle, ring, 0, TAU, 9, Color(0.92, 0.94, 0.96, 0.8), 1.5, true)
		c.draw_circle(middle, 7, Color("7fae3e"), true, -1.0, true))
	await _save("world/root", Vector2i(80, 60), func(c: CanvasItem) -> void:
		for end: Vector2 in [Vector2(6, 50), Vector2(30, 56), Vector2(74, 46), Vector2(62, 14)]:
			c.draw_line(Vector2(40, 34), end, Color("6b4c30"), 9, true)
		c.draw_circle(Vector2(40, 32), 13, Color("8d6b48"), true, -1.0, true)
		c.draw_circle(Vector2(40, 30), 7, Color("9fe070"), true, -1.0, true))
	await _save("world/shard", Vector2i(56, 56), func(c: CanvasItem) -> void:
		c.draw_circle(Vector2(28, 28), 22, Color(1.0, 0.95, 0.6, 0.25), true, -1.0, true)
		c.draw_colored_polygon(PackedVector2Array([Vector2(14, 44), Vector2(36, 8), Vector2(42, 30), Vector2(24, 46)]), Color("cfd6dc")))
	await _save("world/branch", Vector2i(88, 48), func(c: CanvasItem) -> void:
		c.draw_line(Vector2(8, 34), Vector2(78, 18), Color("8d6b48"), 9, true)
		c.draw_line(Vector2(34, 28), Vector2(46, 8), Color("8d6b48"), 6, true)
		c.draw_circle(Vector2(46, 9), 7, Color("9ccc55"), true, -1.0, true))


func _leaves(c: CanvasItem, center: Vector2, spread: Vector2, size: float, count: int, color: Color) -> void:
	for layer: int in 3:
		for i: int in count:
			var at: Vector2 = center + Vector2.from_angle(TAU * i / count + layer) * spread * _rng.randf_range(0.35, 1.0)
			var tone: Color = [color.darkened(0.35), color, color.lightened(0.16)][layer]
			c.draw_circle(at + Vector2(-6, -7) * layer, size * [1.0, 0.8, 0.42][layer], tone, true, -1.0, true)


func _tree(c: CanvasItem, color: Color, x: float) -> void:
	c.draw_colored_polygon(PackedVector2Array([Vector2(x - 9, 120), Vector2(x + 9, 120), Vector2(x + 13, 246), Vector2(x + 28, 262), Vector2(x, 268), Vector2(x - 28, 262), Vector2(x - 13, 246)]), Color("5a4430"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(x - 8, 120), Vector2(x - 1, 120), Vector2(x - 2, 250), Vector2(x - 12, 250)]), Color("7a6248"))
	_leaves(c, Vector2(x, 92), Vector2(52, 52), 34.0, 16, color)


## One solid block of ruined wall: the front corner of its base is at the bottom centre, half a tile low.
func _wall(c: CanvasItem) -> void:
	# The prop stands on the tile centre, so the base reaches 32 px lower; the art is raised to match.
	var top: float = 56.0
	c.draw_colored_polygon(PackedVector2Array([Vector2(0, top), Vector2(64, top + 32), Vector2(64, 152), Vector2(0, 120)]), Color("8b8877"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(128, top), Vector2(64, top + 32), Vector2(64, 152), Vector2(128, 120)]), Color("66655b"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(64, top - 32), Vector2(128, top), Vector2(64, top + 32), Vector2(0, top)]), Color("a9a690"))
	for row: int in 3:
		var y: float = top + 20.0 * (row + 1)
		c.draw_line(Vector2(0, y), Vector2(64, y + 32), Color(0.25, 0.24, 0.2, 0.55), 2.0, true)
		c.draw_line(Vector2(128, y), Vector2(64, y + 32), Color(0.2, 0.19, 0.17, 0.55), 2.0, true)
	for i: int in 12:
		c.draw_circle(Vector2(64, top) + Vector2(_rng.randf_range(-34, 34), _rng.randf_range(-12, 12)), _rng.randf_range(3, 7), Color(0.42, 0.58, 0.3, 0.75), true, -1.0, true)


func _house(c: CanvasItem) -> void:
	var top: float = 88.0
	c.draw_colored_polygon(PackedVector2Array([Vector2(0, top), Vector2(64, top + 32), Vector2(64, 176), Vector2(0, 144)]), Color("c9b08a"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(128, top), Vector2(64, top + 32), Vector2(64, 176), Vector2(128, 144)]), Color("a38a68"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(0, top), Vector2(64, top + 32), Vector2(64, 24), Vector2(24, 40)]), Color("a2503c"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(128, top), Vector2(64, top + 32), Vector2(64, 24), Vector2(104, 40)]), Color("7e3b2f"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(24, 40), Vector2(64, 24), Vector2(104, 40), Vector2(64, 56)]), Color("b9634b"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(20, 132), Vector2(38, 141), Vector2(38, 162), Vector2(20, 153)]), Color("5a4430"))


## Flat icons: a shape and a color for each item and skill, until they are painted.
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
