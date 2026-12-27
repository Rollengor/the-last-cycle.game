class_name Prototype
extends Node2D
## The Phase 2 test map: a Springlands clearing with wolves. Real regions will be scenes made in the editor.

## . grass   , path   ~ water   T tree   R rock   B bush   W ruin wall   P player   w wolf
const LAYOUT: Array[String] = [
	"TTTTTTTTTTTTTTTTTTTTTTTTTT",
	"TTT.TT..T....TT..~~.T..TTT",
	"TT....B......,...~~....BTT",
	"T..........T.,...~~......T",
	"TT...WWW.....,...~~..T...T",
	"T....W.....R.,...~~.....TT",
	"T....W....w..,...~~..w...T",
	"T.B..........,...~~......T",
	"TT.......T...,...~~...R.TT",
	"T............,,,,,,,,,...T",
	"T..R.........,...~~..,...T",
	"TT.......B...,...~~..,..TT",
	"T............,...~~..,...T",
	"T....w.......P...~~..,.B.T",
	"TT.......T...,...~~..,...T",
	"T............,...~~..,..TT",
	"T.,,,,,,,,,,,,...~~..,...T",
	"T.,.......R......~~.w....T",
	"TT,...WW.........~~......T",
	"T.,...W....w..T..~~..T..TT",
	"T.,..............~~......T",
	"T....B...T......~~~....B.T",
	"TT..........R...~~~..T...T",
	"TTT..T.....T..B.~~~.....TT",
	"TTTT..TT..T..TT.~~~T.T.TTT",
	"TTTTTTTTTTTTTTTTTTTTTTTTTT",
]
const WOLF: EnemyData = preload("res://data/enemies/corrupted_wolf.tres")
const ART: String = "res://assets/placeholders/world/"
## Columns of ground.png. Flowers, the third, appear less often.
const GRASS_TILES: Array[int] = [0, 1, 0, 1, 2]
const PATH_TILE: int = 3
const WATER_TILE: int = 4
const RESPAWN_DELAY: float = 6.0
const NAVIGATION_MARGIN: float = 34.0
const EDGE_THICKNESS: float = 1.0

var player: Player
var camera: FollowCamera
var hud: Hud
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
	add_child(_build_ground())
	add_child(entities)
	_build_objects()
	_build_edges()
	_bake_navigation()
	projectiles = Projectiles.new()
	entities.add_child(projectiles)
	player = Player.new()
	player.ground_position = _start
	player.projectiles = projectiles
	entities.add_child(player)
	add_child(Feedback.new())
	camera = FollowCamera.new(player, map_size())
	add_child(camera)
	hud = Hud.new(player)
	add_child(hud)
	EventBus.combatant_died.connect(_on_combatant_died)
	if spawns_wolves:
		_spawn_pack()


func _physics_process(delta: float) -> void:
	if not spawns_wolves or not Combatant.members(Combatant.Team.ENEMY).is_empty() or not player.is_alive():
		return
	_respawn_left -= delta
	if _respawn_left <= 0.0:
		_spawn_pack()


func map_size() -> Vector2:
	return Vector2(LAYOUT[0].length(), LAYOUT.size())


func spawn_wolf(ground: Vector2) -> Enemy:
	var wolf: Enemy = Enemy.create(WOLF, ground)
	entities.add_child(wolf)
	return wolf


func _spawn_pack() -> void:
	_respawn_left = RESPAWN_DELAY
	for spawn: Vector2 in _wolf_spawns:
		if spawn.distance_to(player.ground_position) > WOLF.notice_range:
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
				",", "P":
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
				"P":
					_start = center
				"w":
					_wolf_spawns.append(center)


func _add_prop(art: String, ground: Vector2, collision: PackedVector2Array) -> void:
	var prop: Prop = Prop.new()
	prop.texture = load(ART + art + ".png")
	prop.position = Iso.to_screen(ground)
	prop.drop = Iso.HALF.y if art == "wall" else 0.0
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
