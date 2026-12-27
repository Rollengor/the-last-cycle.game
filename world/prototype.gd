class_name Prototype
extends Node2D
## The test map: a Springlands clearing with wolves and a small Willowbrook to the south.
## Real regions will be scenes made in the editor.

## Written by tools/art/map_plan.py; change the map there.
## . grass   , path   ~ water   ^ chasm   = bridge   T tree   Y dead tree   R rock   B bush   w wolf
## W ruin wall   H house   A arch   U altar   G grave   I lantern   F f fence   O barrel
## P clearing   S start in town   E M t L Npcs (Edward, Mira, Bran, Lina) and Z Tom
## x sword shard   m spores   s web   r old root   n fallen branch   (M and m differ)
const LAYOUT: Array[String] = [
	"T...YB...RTT.,,YB~~.RTT...YB...RTT",
	"B............,,..~~...T..........B",
	"T...T.B.T....,,.~~~..f.WW...W....T",
	"Y.....m...Y.R,.Y~~~..f.O..A..W...Y",
	"R....WWW.....,..~~~.TfW.........RR",
	"...T.W.......,..~~~...W...U...W...",
	".....W......w,...~~...wr.,....W...",
	"..B..........,...~~...I.,,........",
	".........T...,.I.~~...,,.....Y.T..",
	"...m.........,,,=====,R.........n.",
	"...R.........,,,=====,,,...w......",
	"T..........B.,...~~~..B.,,,......T",
	"B.....n......,...~~~...B...,,..R.Y",
	"T..Y.w.......P...~~~~~~.B....,...T",
	"YR...........,...~~~~~~~~~...,...Y",
	"R.T......T...,...~~....~~~~BI,...R",
	".............,..~~~..s...~~~~==...",
	"...FF.....R..,..~~~w.TwY...~~==~~~",
	".....T.W....,,...~~.....R....==~~~",
	"......WWx.w.,,...~~..........==...",
	"...R.........,...~~.....T....==...",
	"..B^^^.r.....,.f.~~..Bs......,....",
	"^^^^^^^..R.Y.,.f~~~.......,,,,..wT",
	"^^^^^^.......,..~~~.T....==......B",
	"^^^..........,...~~~~....==~~....T",
	"Y.........B..,....~~~~~~~==~~~~~~~",
	"R...T.Y......,..T..~~~~~~==~~~~~~~",
	"..HH.......E,,.....HH.~~.==....~~~",
	"..HH....Z...,,.L...HH..sI==.....BT",
	"....O,,,,,.I,........Osm,m........",
	".,,,,.....,,S,,,,,,,,,,....FFF.FF.",
	",.....M....,,..I.....mm.m..f.G.G.G",
	"..........t,...............f......",
	"T.....B..O.,...FFF.T.....T..G.G.GT",
	"B.HH...B..,..........HH...Yf.....B",
	"T.HH......,..........HH....f.G.G.T",
	"Y.....n..T....T........n.........Y",
	"RTT...YB.,.RTT...YB...RTT...YB...Y",
]
const WOLF: EnemyData = preload("res://data/enemies/corrupted_wolf.tres")
const ART: String = "res://assets/pilot/world/"
## Pixels each picture reaches below its ground position. Must match tools/art/map.py.
const DROPS: Dictionary[String, float] = {
	"tree": 48.0, "rock": 32.0, "bush": 24.0, "wall": 32.0, "house": 32.0, "arch": 40.0, "altar": 32.0, "grave": 22.0,
	"lantern": 24.0, "fence": 30.0, "barrel": 20.0,
}
## Layout characters that the hero cannot stand on.
const BLOCKED: String = "TYRWHAUGIFfO~^"
## The rendered ground: its top left corner on screen, and the size and number of its pieces.
const GROUND_ART: String = "res://assets/pilot/map/ground_%d_%d.webp"
const GROUND_ORIGIN: Vector2 = Vector2(-3712.0, -480.0)
const GROUND_PIECE: Vector2 = Vector2(1024.0, 800.0)
const GROUND_PIECES: Vector2i = Vector2i(7, 4)
## Texture pixels per world pixel. The camera shows the world small enough for this to be sharp.
const GROUND_SCALE: float = 0.75
## Pale air towards the top of the screen.
const HAZE: Color = Color(0.69, 0.745, 0.737)
const RESPAWN_DELAY: float = 6.0
const NAVIGATION_MARGIN: float = 34.0
const EDGE_THICKNESS: float = 1.0
## The town, where wolves do not come.
const TOWN: Rect2 = Rect2(0.0, 27.0, 26.0, 11.0)
const CLEARING: Vector2 = Vector2(13.5, 13.5)
const CLEARING_RADIUS: float = 4.0
const NPCS: Dictionary[String, StringName] = {"E": &"edward", "M": &"mira", "t": &"bran", "L": &"lina", "Z": &"tom"}
const GATHER: Dictionary[String, StringName] = {
	"x": &"sword_shard", "m": &"spore_patch", "s": &"spider_web", "r": &"old_root", "n": &"fallen_branch",
}

var player: Player
var camera: FollowCamera
var hud: Hud
var menus: Menus
var entities: NavigationRegion2D
var projectiles: Projectiles
## Set to false to place enemies by hand, as the tests do.
var spawns_wolves: bool = true
var _wolf_spawns: Array[Vector2] = []
var _start: Vector2
var _respawn_left: float = 0.0
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	entities = NavigationRegion2D.new()
	entities.y_sort_enabled = true
	Enemy.safe_zone = TOWN
	add_child(_build_ground())
	add_child(entities)
	_build_objects()
	_build_edges()
	_bake_navigation()
	projectiles = Projectiles.new()
	entities.add_child(projectiles)
	player = Player.new()
	player.ground_position = GameState.hero.position if _is_walkable(GameState.hero.position) else _start
	player.projectiles = projectiles
	entities.add_child(player)
	add_child(Feedback.new())
	add_child(_build_haze())
	camera = FollowCamera.new(player, map_size())
	add_child(camera)
	menus = Menus.new(player)
	add_child(menus)
	hud = Hud.new(player, menus)
	add_child(hud)
	Settings.changed.connect(_apply_settings)
	_apply_settings()
	EventBus.before_save.connect(_on_before_save)
	EventBus.combatant_died.connect(_on_combatant_died)
	if spawns_wolves:
		_spawn_pack()


func _physics_process(delta: float) -> void:
	if player.ground_position.distance_to(CLEARING) < CLEARING_RADIUS:
		var reached: bool = GameState.hero.flags.get(&"at_clearing", false)
		if not reached or _needs_clearing():
			GameState.hero.flags[&"at_clearing"] = true
			EventBus.place_reached.emit(&"wolf_clearing")
	if not spawns_wolves or not Combatant.members(Combatant.Team.ENEMY).is_empty() or not player.is_alive():
		return
	_respawn_left -= delta
	if _respawn_left <= 0.0:
		_spawn_pack()


func _needs_clearing() -> bool:
	for quest: QuestData in Content.quests.values():
		if QuestLog.state(GameState.hero, quest) != QuestLog.State.ACTIVE:
			continue
		for i: int in quest.objectives.size():
			var objective: ObjectiveData = quest.objectives[i]
			if objective.type == ObjectiveData.Type.REACH and QuestLog.progress(GameState.hero, quest, i) < objective.count:
				return true
	return false


func _is_walkable(ground: Vector2) -> bool:
	var cell: Vector2i = Vector2i(ground.floor())
	if ground == Vector2.ZERO or cell.y < 0 or cell.y >= LAYOUT.size() or cell.x < 0 or cell.x >= LAYOUT[0].length():
		return false
	return not BLOCKED.contains(LAYOUT[cell.y][cell.x])


func _apply_settings() -> void:
	camera.shake_strength = Settings.value(&"screen_shake")
	hud.controls.sensitivity = Settings.value(&"stick_sensitivity")
	player.assist_degrees = Settings.value(&"aim_assist")


func _on_before_save() -> void:
	player_position_to_hero()


func player_position_to_hero() -> void:
	GameState.hero.position = player.ground_position if player.is_alive() else Vector2.ZERO


func map_size() -> Vector2:
	return Vector2(LAYOUT[0].length(), LAYOUT.size())


func spawn_wolf(ground: Vector2) -> Enemy:
	var wolf: Enemy = Enemy.create(WOLF, ground)
	entities.add_child(wolf)
	return wolf


func _spawn_pack() -> void:
	_respawn_left = RESPAWN_DELAY
	for spawn: Vector2 in _wolf_spawns:
		if spawn.distance_to(player.ground_position) > WOLF.notice_range and not TOWN.has_point(spawn):
			spawn_wolf(spawn)


func _on_combatant_died(combatant: Combatant) -> void:
	var enemy: Enemy = combatant as Enemy
	if enemy == null:
		return
	var drops: Dictionary[ItemData, int] = enemy.data.loot.roll(_rng)
	for item: ItemData in drops:
		var scatter: Vector2 = Vector2.from_angle(_rng.randf() * TAU) * 0.35
		entities.add_child(Pickup.create(item, drops[item], enemy.ground_position + scatter))


## The ground is pictures of the whole map, drawn below everything.
func _build_ground() -> Node2D:
	var ground: Node2D = Node2D.new()
	ground.name = "Ground"
	ground.z_index = -10
	for y: int in GROUND_PIECES.y:
		for x: int in GROUND_PIECES.x:
			var piece: Sprite2D = Sprite2D.new()
			piece.texture = load(GROUND_ART % [x, y])
			piece.centered = false
			piece.position = GROUND_ORIGIN + Vector2(x, y) * GROUND_PIECE
			piece.scale = Vector2.ONE / GROUND_SCALE
			ground.add_child(piece)
	return ground


func _build_haze() -> CanvasLayer:
	var layer: CanvasLayer = CanvasLayer.new()
	layer.layer = 0
	var gradient: Gradient = Gradient.new()
	gradient.colors = PackedColorArray([Color(HAZE, 0.32), Color(HAZE, 0.0)])
	var texture: GradientTexture2D = GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill_to = Vector2(0.0, 1.0)
	texture.width = 4
	texture.height = 64
	var haze: TextureRect = TextureRect.new()
	haze.texture = texture
	haze.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	haze.mouse_filter = Control.MOUSE_FILTER_IGNORE
	haze.set_anchors_preset(Control.PRESET_TOP_WIDE)
	haze.offset_bottom = 300.0
	layer.add_child(haze)
	return layer


func _build_objects() -> void:
	for y: int in LAYOUT.size():
		for x: int in LAYOUT[y].length():
			var center: Vector2 = Vector2(x + 0.5, y + 0.5)
			match LAYOUT[y][x]:
				# The variants match prop_names in tools/art/map.py, which draws the shadows.
				"T":
					_add_prop("tree_a%d" % ((x + y * 2) % 3), center, Iso.circle_polygon(0.3))
				"Y":
					_add_prop("tree_b%d" % (x % 2), center, Iso.circle_polygon(0.3))
				"R":
					_add_prop("rock%d" % ((x + y) % 2), center, Iso.circle_polygon(0.48))
				"B":
					_add_prop("bush0", center, PackedVector2Array())
				"W":
					_add_prop("wall%d" % ((x + y) % 2), center, Iso.box_polygon(Vector2.ONE))
				"H":
					_add_prop("house0", center, Iso.box_polygon(Vector2.ONE))
				"A":
					_add_prop("arch0", center, PackedVector2Array())
					# Only the two pillars block; the way through stays open.
					for side: float in [-0.67, 0.67]:
						entities.add_child(_static_body(center + Vector2(side, -side), Iso.circle_polygon(0.3), Iso.PHYSICS_SOLID))
				"U":
					_add_prop("altar0", center, Iso.box_polygon(Vector2(0.9, 0.9)))
				"G":
					_add_prop("grave%d" % ((x >> 1) % 2), center, Iso.circle_polygon(0.25))
				"I":
					_add_prop("lantern0", center, Iso.circle_polygon(0.18))
				"F":
					_add_prop("fence0", center, Iso.box_polygon(Vector2(1.0, 0.2)))
				"f":
					_add_prop("fence1", center, Iso.box_polygon(Vector2(0.2, 1.0)))
				"O":
					_add_prop("barrel0", center, Iso.circle_polygon(0.3))
				"~", "^":
					entities.add_child(_static_body(center, Iso.box_polygon(Vector2.ONE), Iso.PHYSICS_WATER))
				"S":
					_start = center
				"w":
					_wolf_spawns.append(center)
				var other:
					if NPCS.has(other):
						entities.add_child(Npc.create(Content.npcs[NPCS[other]], center))
						entities.add_child(_static_body(center, Iso.circle_polygon(0.35), Iso.PHYSICS_SOLID))
					elif GATHER.has(other):
						entities.add_child(GatherNode.create(Content.gathers[GATHER[other]], center))


func _add_prop(art: String, ground: Vector2, collision: PackedVector2Array) -> void:
	var prop: Prop = Prop.new()
	prop.texture = load(ART + art + ".png")
	prop.position = Iso.to_screen(ground)
	prop.drop = DROPS[art.rstrip("0123456789").trim_suffix("_a").trim_suffix("_b")]
	entities.add_child(prop)
	if not collision.is_empty():
		entities.add_child(_static_body(ground, collision, Iso.PHYSICS_SOLID))


func _static_body(ground: Vector2, polygon: PackedVector2Array, layer: int) -> StaticBody2D:
	var body: StaticBody2D = StaticBody2D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	body.position = Iso.to_screen(ground)
	var shape: CollisionPolygon2D = CollisionPolygon2D.new()
	shape.polygon = polygon
	body.add_child(shape)
	return body


func _build_edges() -> void:
	var size: Vector2 = map_size()
	var half: float = EDGE_THICKNESS * 0.5
	var along_x: PackedVector2Array = Iso.box_polygon(Vector2(size.x, EDGE_THICKNESS))
	var along_y: PackedVector2Array = Iso.box_polygon(Vector2(EDGE_THICKNESS, size.y))
	add_child(_static_body(Vector2(size.x * 0.5, -half), along_x, Iso.PHYSICS_SOLID))
	add_child(_static_body(Vector2(size.x * 0.5, size.y + half), along_x, Iso.PHYSICS_SOLID))
	add_child(_static_body(Vector2(-half, size.y * 0.5), along_y, Iso.PHYSICS_SOLID))
	add_child(_static_body(Vector2(size.x + half, size.y * 0.5), along_y, Iso.PHYSICS_SOLID))


func _bake_navigation() -> void:
	var size: Vector2 = map_size()
	var mesh: NavigationPolygon = NavigationPolygon.new()
	mesh.agent_radius = NAVIGATION_MARGIN
	mesh.parsed_geometry_type = NavigationPolygon.PARSED_GEOMETRY_STATIC_COLLIDERS
	mesh.parsed_collision_mask = Iso.PHYSICS_SOLID | Iso.PHYSICS_WATER
	mesh.add_outline(PackedVector2Array([
		Vector2.ZERO, Iso.to_screen(Vector2(size.x, 0.0)), Iso.to_screen(size), Iso.to_screen(Vector2(0.0, size.y)),
	]))
	entities.navigation_polygon = mesh
	entities.bake_navigation_polygon(false)
