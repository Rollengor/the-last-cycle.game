class_name Zone
extends Node2D
## One place in the world, built from ZoneData: ground, things, people and enemies.

## The characters of ZoneData.layout:
## . grass   , path   ~ water   ^ chasm   = bridge   T tree   Y dead tree   R rock   B bush
## W ruin wall   H house   A arch   U altar   G grave   I lantern   F f fence   O barrel   S start
## N forest tree   Q well   V tent   k campfire   c crystals of the corruption   K roots that block a way
## C chest   j journal page   i old inscription
## People, things to gather and enemies are listed below.
const NPCS: Dictionary[String, StringName] = {
	"E": &"edward", "M": &"mira", "t": &"bran", "L": &"lina", "Z": &"tom", "h": &"rowan",
}
const GATHER: Dictionary[String, StringName] = {
	"x": &"sword_shard", "m": &"spore_patch", "s": &"spider_web", "r": &"old_root", "n": &"fallen_branch",
}
const ENEMIES: Dictionary[String, StringName] = {
	"w": &"corrupted_wolf", "u": &"mushroom_creature", "p": &"forest_spider", "g": &"root_golem", "X": &"thornhart",
}
## Layout characters that the hero cannot stand on.
const BLOCKED: String = "TNYRWHAUGIFfOQiCVcKk~^"
const ART: String = "res://assets/pilot/world/"
## Pixels each picture reaches below its ground position. Must match tools/art/map.py.
const DROPS: Dictionary[String, float] = {
	"tree": 48.0, "rock": 32.0, "bush": 24.0, "wall": 32.0, "house": 32.0, "arch": 40.0, "altar": 32.0, "grave": 22.0,
	"lantern": 24.0, "fence": 30.0, "barrel": 20.0, "well": 38.0, "tent": 42.0, "fire": 30.0, "crystal": 30.0,
	"roots": 40.0, "chest": 22.0, "journal": 15.0, "stone": 28.0,
}
const GROUND_PIECE: Vector2 = Vector2(1024.0, 800.0)
## Texture pixels per world pixel. The camera shows the world small enough for this to be sharp.
const GROUND_SCALE: float = 0.75
## Pale air towards the top of the screen.
const HAZE: Color = Color(0.69, 0.745, 0.737)
## Enemies only appear this far from the hero, in metres: out of sight.
const SPAWN_DISTANCE: float = 14.0
const NAVIGATION_MARGIN: float = 34.0
const EDGE_THICKNESS: float = 1.0


## A place where an enemy lives.
class Spawn:
	var id: StringName
	var ground: Vector2
	var enemy: Enemy
	var wait: float = 0.0


## Defaults to the zone the hero is in.
var data: ZoneData
var player: Player
var camera: FollowCamera
var hud: Hud
var menus: Menus
var entities: NavigationRegion2D
var projectiles: Projectiles
var hazards: Hazards
## Set to false to place enemies by hand, as the tests do.
var spawns_enemies: bool = true
var _spawns: Array[Spawn] = []
var _start: Vector2
## The closed exit the hero is standing in, so that it is explained only once.
var _refused: ZoneExit
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()


func _ready() -> void:
	if data == null:
		data = Content.zones[GameState.hero.zone]
	entities = NavigationRegion2D.new()
	entities.y_sort_enabled = true
	Enemy.safe_zone = data.safe_area
	add_child(_build_ground())
	add_child(entities)
	_build_objects()
	_build_edges()
	_bake_navigation()
	projectiles = Projectiles.new()
	entities.add_child(projectiles)
	hazards = Hazards.new()
	entities.add_child(hazards)
	player = Player.new()
	player.ground_position = GameState.hero.position if _is_walkable(GameState.hero.position) else _start
	player.projectiles = projectiles
	entities.add_child(player)
	add_child(Feedback.new())
	add_child(_build_haze())
	camera = FollowCamera.new(player, data.size())
	add_child(camera)
	menus = Menus.new(player)
	menus.zone = data
	add_child(menus)
	hud = Hud.new(player, menus)
	add_child(hud)
	Settings.changed.connect(_apply_settings)
	_apply_settings()
	EventBus.before_save.connect(_on_before_save)
	EventBus.combatant_died.connect(_on_combatant_died)
	if spawns_enemies:
		for spawn: Spawn in _spawns:
			if spawn.ground.distance_to(player.ground_position) > Content.enemies[spawn.id].notice_range:
				_fill(spawn)


func _physics_process(delta: float) -> void:
	if not player.is_alive() or Travel.busy:
		return
	for id: StringName in data.places:
		var place: Vector3 = data.places[id]
		if player.ground_position.distance_to(Vector2(place.x, place.y)) < place.z and _is_wanted(id):
			EventBus.place_reached.emit(id)
	_check_exits()
	if spawns_enemies:
		_refill(delta)


## True while an active quest waits for the hero to reach the place.
func _is_wanted(place: StringName) -> bool:
	for id: StringName in GameState.hero.quests:
		var quest: QuestData = Content.quests[id]
		for i: int in quest.objectives.size():
			var objective: ObjectiveData = quest.objectives[i]
			if objective.type == ObjectiveData.Type.REACH and objective.target == place \
					and not QuestLog.is_done(GameState.hero, id) and QuestLog.progress(GameState.hero, quest, i) < objective.count:
				return true
	return false


func _check_exits() -> void:
	for exit: ZoneExit in data.exits:
		if not exit.area.has_point(player.ground_position):
			continue
		if exit.is_open(GameState.hero):
			Travel.go(exit.zone, exit.arrival)
		elif _refused != exit:
			_refused = exit
			EventBus.notice.emit(tr("NOTICE_ROAD_CLOSED"))
		return
	_refused = null


func _refill(delta: float) -> void:
	for spawn: Spawn in _spawns:
		if is_instance_valid(spawn.enemy):
			continue
		spawn.wait -= delta
		if spawn.wait <= 0.0 and spawn.ground.distance_to(player.ground_position) > SPAWN_DISTANCE:
			_fill(spawn)


func _fill(spawn: Spawn) -> void:
	spawn.enemy = spawn_enemy(spawn.id, spawn.ground)
	spawn.wait = data.respawn if Content.enemies[spawn.id].respawns else INF


func _is_walkable(ground: Vector2) -> bool:
	var tile: String = data.tile(ground)
	return ground != Vector2.ZERO and tile != "" and not BLOCKED.contains(tile)


func _apply_settings() -> void:
	camera.shake_strength = Settings.value(&"screen_shake")
	hud.controls.sensitivity = Settings.value(&"stick_sensitivity")
	player.assist_degrees = Settings.value(&"aim_assist")


func _on_before_save() -> void:
	player_position_to_hero()


## A fallen hero continues from the start of the zone to retreat to.
func player_position_to_hero() -> void:
	if Travel.busy:
		return
	GameState.hero.zone = data.id if player.is_alive() else retreat()
	GameState.hero.position = player.ground_position if player.is_alive() else Vector2.ZERO


func retreat() -> StringName:
	return data.id if data.retreat == &"" else data.retreat


func spawn_enemy(id: StringName, ground: Vector2) -> Enemy:
	var enemy: Enemy = Enemy.create(Content.enemies[id], ground)
	enemy.projectiles = projectiles
	enemy.hazards = hazards
	entities.add_child(enemy)
	return enemy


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
	for y: int in data.ground_pieces.y:
		for x: int in data.ground_pieces.x:
			var piece: Sprite2D = Sprite2D.new()
			piece.texture = load(data.ground_path(x, y))
			piece.centered = false
			piece.position = data.ground_origin + Vector2(x, y) * GROUND_PIECE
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
	for y: int in data.layout.size():
		for x: int in data.layout[y].length():
			var center: Vector2 = Vector2(x + 0.5, y + 0.5)
			match data.layout[y][x]:
				# The variants match prop_names in tools/art/map.py, which draws the shadows.
				"T":
					_add_prop("tree_a%d" % ((x + y * 2) % 3), center, Iso.circle_polygon(0.3))
				"N":
					_add_prop("tree_c%d" % ((x * 3 + y) % 4), center, Iso.circle_polygon(0.3))
				"Q":
					_add_prop("well0", center, Iso.circle_polygon(0.46))
				"V":
					_add_prop("tent0", center, Iso.box_polygon(Vector2.ONE))
				"k":
					_add_prop("fire0", center, Iso.circle_polygon(0.3))
				"c":
					_add_prop("crystal%d" % (x % 2), center, Iso.circle_polygon(0.28))
				"K":
					_add_prop("roots0", center, Iso.box_polygon(Vector2.ONE))
				"C":
					_add_find(x, y, center, Iso.box_polygon(Vector2(0.6, 0.45)))
				"j":
					_add_find(x, y, center, PackedVector2Array())
				"i":
					_add_find(x, y, center, Iso.box_polygon(Vector2(0.7, 0.3)))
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
				var other:
					if NPCS.has(other):
						entities.add_child(Npc.create(Content.npcs[NPCS[other]], center))
						entities.add_child(_static_body(center, Iso.circle_polygon(0.35), Iso.PHYSICS_SOLID))
					elif GATHER.has(other):
						entities.add_child(GatherNode.create(Content.gathers[GATHER[other]], center, data.id))
					elif ENEMIES.has(other):
						var spawn: Spawn = Spawn.new()
						spawn.id = ENEMIES[other]
						spawn.ground = center
						_spawns.append(spawn)


func _add_find(x: int, y: int, ground: Vector2, collision: PackedVector2Array) -> void:
	entities.add_child(Find.create(Content.finds[data.finds[Vector2i(x, y)]], ground))
	if not collision.is_empty():
		entities.add_child(_static_body(ground, collision, Iso.PHYSICS_SOLID))


func _add_prop(art: String, ground: Vector2, collision: PackedVector2Array) -> void:
	var prop: Prop = Prop.new()
	prop.texture = load(ART + art + ".png")
	prop.position = Iso.to_screen(ground)
	prop.drop = DROPS[art.get_slice("_", 0).rstrip("0123456789")]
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
	var size: Vector2 = data.size()
	var half: float = EDGE_THICKNESS * 0.5
	var along_x: PackedVector2Array = Iso.box_polygon(Vector2(size.x, EDGE_THICKNESS))
	var along_y: PackedVector2Array = Iso.box_polygon(Vector2(EDGE_THICKNESS, size.y))
	add_child(_static_body(Vector2(size.x * 0.5, -half), along_x, Iso.PHYSICS_SOLID))
	add_child(_static_body(Vector2(size.x * 0.5, size.y + half), along_x, Iso.PHYSICS_SOLID))
	add_child(_static_body(Vector2(-half, size.y * 0.5), along_y, Iso.PHYSICS_SOLID))
	add_child(_static_body(Vector2(size.x + half, size.y * 0.5), along_y, Iso.PHYSICS_SOLID))


func _bake_navigation() -> void:
	var size: Vector2 = data.size()
	var mesh: NavigationPolygon = NavigationPolygon.new()
	mesh.agent_radius = NAVIGATION_MARGIN
	mesh.parsed_geometry_type = NavigationPolygon.PARSED_GEOMETRY_STATIC_COLLIDERS
	mesh.parsed_collision_mask = Iso.PHYSICS_SOLID | Iso.PHYSICS_WATER
	mesh.add_outline(PackedVector2Array([
		Vector2.ZERO, Iso.to_screen(Vector2(size.x, 0.0)), Iso.to_screen(size), Iso.to_screen(Vector2(0.0, size.y)),
	]))
	entities.navigation_polygon = mesh
	entities.bake_navigation_polygon(false)
