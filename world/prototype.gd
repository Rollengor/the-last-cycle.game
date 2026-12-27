class_name Prototype
extends Node2D
## The test map: a Springlands clearing with wolves and a small Willowbrook to the south.
## Real regions will be scenes made in the editor.

## . grass   , path   ~ water   T tree   R rock   B bush   W ruin wall   H house   w wolf
## P clearing (on path)   S start in town   E M t L Npcs (Edward, Mira, Bran, Lina) and Z Tom
## x sword shard   m spores   s web   r old root   n fallen branch   (M and m differ)
const LAYOUT: Array[String] = [
	"TTTTTTTTTTTTTTTTTTTTTTTTTT",
	"TTT.TT..T....TT..~~.T..TTT",
	"TT....B.x....,...~~....BTT",
	"T.....m....T.,...~~......T",
	"TT...WWW.....,...~~..T...T",
	"T..x.W.....R.,...~~.....TT",
	"T....W....w..,...~~..wr..T",
	"T.B..........,...~~......T",
	"TT.......T...,...~~...R.TT",
	"T..m.........,,,,,,,,,...T",
	"T..R.........,...,,..,...T",
	"TT.......B...,...~~..,..TT",
	"T.....n......,...~~..,...T",
	"T....w.......P...~~..,.B.T",
	"TT.......T...,...~~..,s..T",
	"T............,...~~..,..TT",
	"T.,,,,,,,,,,,,...~~..,...T",
	"T.,.......R......~~.w....T",
	"TT,...WW.........~~....n.T",
	"T.,...W.x..w..T..~~..T..TT",
	"T.,..............~~......T",
	"T....B...T......~~~..s.B.T",
	"TT..r.......R...~~~..T...T",
	"TTT..T.....T.,,.~~~.....TT",
	"TTTT..TT..T..,,.~~~T.T.TTT",
	"TTTTTTTTTTTT,,,TTTTTTTTTTT",
	"T..........,,,,.......s..T",
	"T.HH......E.,......HH.s..T",
	"T.HH....Z...,...L..HH....T",
	"T...........,...........mT",
	"T.....B.,,,,S,,,,,,....m.T",
	"T.....M.,.........,..m..mT",
	"T.......,....t....,......T",
	"T.HH...,,.........,,..HH.T",
	"T.HH..B.,..........,..HH.T",
	"T.......,..........,.....T",
	"T..n...................n.T",
	"BBBBBBBBBBBBBBBBBBBBBBBBBB",
]
const WOLF: EnemyData = preload("res://data/enemies/corrupted_wolf.tres")
const ART: String = "res://assets/pilot/world/"
## Pixels each picture reaches below its ground position. Must match tools/art/render.py.
const DROPS: Dictionary[String, float] = {"tree_a": 26.0, "tree_b": 26.0, "bush": 20.0, "rock": 28.0, "wall": 32.0, "house": 32.0}
## Columns of ground.png. Flowers, the third, appear less often.
const GRASS_TILES: Array[int] = [0, 1, 0, 1, 2]
const PATH_TILE: int = 3
const WATER_TILE: int = 4
const RESPAWN_DELAY: float = 6.0
const NAVIGATION_MARGIN: float = 34.0
const EDGE_THICKNESS: float = 1.0
## The town, where wolves do not come.
const TOWN: Rect2 = Rect2(0.0, 26.0, 26.0, 13.0)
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
	return LAYOUT[cell.y][cell.x] not in ["T", "R", "W", "H", "~"]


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


func _build_ground() -> TileMapLayer:
	var tiles: TileSet = TileSet.new()
	tiles.tile_shape = TileSet.TILE_SHAPE_ISOMETRIC
	tiles.tile_layout = TileSet.TILE_LAYOUT_DIAMOND_DOWN
	tiles.tile_size = Vector2i(Iso.TILE)
	var source: TileSetAtlasSource = TileSetAtlasSource.new()
	source.texture = load(ART + "ground.png")
	source.texture_region_size = Vector2i(Iso.TILE)
	for column: int in WATER_TILE + 1:
		source.create_tile(Vector2i(column, 0))
	tiles.add_source(source)
	var layer: TileMapLayer = TileMapLayer.new()
	layer.tile_set = tiles
	layer.z_index = -10
	layer.position = Iso.to_screen(Vector2(0.5, 0.5)) - layer.map_to_local(Vector2i.ZERO)
	for y: int in LAYOUT.size():
		for x: int in LAYOUT[y].length():
			var column: int = GRASS_TILES[hash(Vector2i(x, y)) % GRASS_TILES.size()]
			match LAYOUT[y][x]:
				",", "P", "S":
					column = PATH_TILE
				"~":
					column = WATER_TILE
			layer.set_cell(Vector2i(x, y), 0, Vector2i(column, 0))
	return layer


func _build_objects() -> void:
	for y: int in LAYOUT.size():
		for x: int in LAYOUT[y].length():
			var center: Vector2 = Vector2(x + 0.5, y + 0.5)
			match LAYOUT[y][x]:
				"T":
					var variant: String = "tree_a" if (x * 3 + y * 5) % 4 != 0 else "tree_b"
					_add_prop(variant, center, Iso.circle_polygon(0.3))
				"R":
					_add_prop("rock", center, Iso.circle_polygon(0.48))
				"B":
					_add_prop("bush", center, PackedVector2Array())
				"W":
					_add_prop("wall", center, Iso.box_polygon(Vector2.ONE))
				"~":
					var water: StaticBody2D = _static_body(center, Iso.box_polygon(Vector2.ONE), Iso.PHYSICS_WATER)
					entities.add_child(water)
				"H":
					_add_prop("house", center, Iso.box_polygon(Vector2.ONE))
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
	prop.drop = DROPS[art]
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
