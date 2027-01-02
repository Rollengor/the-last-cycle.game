class_name Zone
extends Node2D
## One place in the world, built from ZoneData: ground, things, people and enemies.

## The characters of ZoneData.layout:
## . grass   , path   ~ water   ^ chasm   = bridge   T tree   Y dead tree   R rock   B bush
## W ruin wall   H house   A arch   U altar   G grave   I lantern   F f fence   O barrel   S start
## N forest tree   Q well   V tent   k campfire   c crystals of the corruption   K roots that block a way
## o a scarecrow that is only a scarecrow
## C chest   j journal page   i old inscription   # blocked in a painted picture
## People, things to gather and enemies are listed below.
const NPCS: Dictionary[String, StringName] = {
	"E": &"edward", "M": &"mira", "t": &"bran", "L": &"lina", "Z": &"tom", "h": &"rowan",
	"1": &"marta", "2": &"osric", "3": &"hanna", "4": &"pete", "5": &"nell",
	"8": &"ingrid", "9": &"torvald", "0": &"sigrun", "@": &"eirik", "&": &"liv",
	"(": &"samira", ")": &"idris", "<": &"nura", ">": &"yusuf", "{": &"zaid",
	"α": &"cyrus", "β": &"hesta", "γ": &"vesper", "δ": &"taya",
}
const GATHER: Dictionary[String, StringName] = {
	"x": &"sword_shard", "m": &"spore_patch", "s": &"spider_web", "r": &"old_root", "n": &"fallen_branch",
	"6": &"melody_verse", "7": &"name_ribbon",
	"!": &"tablet_piece", "?": &"doll_in_ice",
	"}": &"gear_wheel", "]": &"engine_sheet", "[": &"star_pane",
	"ε": &"tree_splinter", "ζ": &"old_lantern",
}
const ENEMIES: Dictionary[String, StringName] = {
	"w": &"corrupted_wolf", "u": &"mushroom_creature", "p": &"forest_spider", "g": &"root_golem", "X": &"thornhart", "D": &"ancient_root",
	"d": &"scarecrow_king", "v": &"frost_wolf", "e": &"snow_spirit", "l": &"frozen_knight",
		"b": &"icicle_trap", "P": &"white_bear", "+": &"ice_king", "a": &"field_crow", "q": &"strawman", "y": &"pumpkin_hopper", "z": &"reaper", "J": &"wicker_bull",
	"$": &"sand_panther", "%": &"sunflower", "*": &"bronze_scarab", "-": &"light_bearer", ":": &"golden_lion", "/": &"solar_colossus",
	";": &"ash_hound", "'": &"ember_spirit", "|": &"cinder_husk", "_": &"obsidian_guard", "`": &"cinder_drake", "ω": &"aurex",
}
## Layout characters that the hero cannot stand on.
const BLOCKED: String = "TNYRWHAUGIFfOQiCVcKko~^#"
## World pixels per pixel of the ground picture.
const GROUND_SCALE: float = 2.0
## Radius of a trunk in a painted picture, in metres.
const TRUNK: float = 0.33
## Enemies only appear this far from the hero, in metres: out of sight.
const SPAWN_DISTANCE: float = 17.0
const NAVIGATION_MARGIN: float = 20.0
const EDGE_THICKNESS: float = 1.0
## Multiplies the picture of a zone healed with rain: the sun has moved on.
const EVENING: Color = Color(0.76, 0.8, 0.98)
## Added to the picture of a healed zone: warmer light.
const WARMTH: Color = Color(0.075, 0.045, 0.01)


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
var _crowns: Array[Crown] = []
var _bloomed: bool = false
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
	_build_above()
	if is_healed():
		_bloom(false)
	EventBus.hero_changed.connect(_on_hero_changed)
	add_child(Feedback.new())
	Audio.enter(data.music, data.birds)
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
	if tile == "K":
		# A crossing is open once its roots have grown.
		for i: int in data.roots.size():
			if data.roots[i].has_point(ground):
				return GameState.hero.flags.get(RootCrossing.flag_of(data.id, i), false)
		for i: int in data.echoes.size():
			if data.echoes[i].has_point(ground):
				return GameState.hero.flags.get(EchoWay.flag_of(data.id, i), false)
		for i: int in data.sunways.size():
			if data.sunways[i].has_point(ground):
				return GameState.hero.flags.get(SunWay.flag_of(data.id, i), false)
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


func is_healed() -> bool:
	return data.healed_by != &"" and GameState.hero.flags.get(data.healed_by, false)


## Heals before the eyes of a hero who has just won.
func _on_hero_changed() -> void:
	if not _bloomed and is_healed():
		_bloom(true)


## Flowers on the trees and bare patches, and a warmer light.
func _bloom(fade: bool) -> void:
	_bloomed = true
	for i: int in _crowns.size() if data.heal_art == &"blossom" else 0:
		var crown: Crown = _crowns[i]
		var at: Vector4 = data.crowns[i]
		var flowers: Blossom = Blossom.create(WorldSpace.to_screen(Vector2(at.z, at.w)), i, fade)
		# The crown is scaled up like the picture; the flowers are not.
		flowers.position = WorldSpace.to_screen(Vector2(at.x, at.y)) / GROUND_SCALE
		flowers.scale = Vector2.ONE / GROUND_SCALE
		crown.add_child(flowers)
	for i: int in data.blooms.size():
		var patch: Vector3 = data.blooms[i]
		var flowers: Blossom = Blossom.create(WorldSpace.to_screen(Vector2(patch.z, patch.z)), 100 + i, fade, data.heal_art)
		flowers.position = WorldSpace.to_screen(Vector2(patch.x, patch.y))
		flowers.z_index = -5
		add_child(flowers)
	var warmth: CanvasLayer = CanvasLayer.new()
	warmth.layer = 0
	var shade: ColorRect = ColorRect.new()
	shade.color = EVENING if data.rain else WARMTH
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var blend: CanvasItemMaterial = CanvasItemMaterial.new()
	blend.blend_mode = CanvasItemMaterial.BLEND_MODE_MUL if data.rain else CanvasItemMaterial.BLEND_MODE_ADD
	shade.material = blend
	if data.rain:
		warmth.add_child(Rain.new())
	warmth.add_child(shade)
	add_child(warmth)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


## True for an enemy that a healed, peaceful zone no longer has.
func _is_gone(id: StringName) -> bool:
	if not data.peaceful or not is_healed():
		return false
	for quest: QuestData in Content.quests.values():
		if QuestLog.is_done(GameState.hero, quest.id):
			continue
		for objective: ObjectiveData in quest.objectives:
			if objective.type == ObjectiveData.Type.KILL and objective.target == id:
				return false
	return true


## True for a boss that the hero has already beaten.
func _is_defeated(id: StringName) -> bool:
	var boss: BossData = Content.enemies[id] as BossData
	return boss != null and GameState.hero.flags.get(boss.flag(), false)


func spawn_enemy(id: StringName, ground: Vector2) -> Enemy:
	var enemy: Enemy = Enemy.create(Content.enemies[id], ground)
	enemy.projectiles = projectiles
	enemy.hazards = hazards
	if enemy is Boss:
		(enemy as Boss).summon = spawn_enemy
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


## One picture of the whole map, drawn below everything.
func _build_ground() -> Node2D:
	var ground: Sprite2D = Sprite2D.new()
	ground.name = "Ground"
	ground.z_index = -10
	ground.texture = load(data.ground)
	ground.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	ground.centered = false
	ground.scale = Vector2.ONE * GROUND_SCALE
	return ground


## Crowns and firelight, above whoever walks.
func _build_above() -> void:
	var picture: Texture2D = load(data.ground)
	for crown: Vector4 in data.crowns:
		_crowns.append(Crown.create(picture, GROUND_SCALE, crown))
		add_child(_crowns[-1])
	for i: int in data.roofs.size():
		var art: String = "%s_roof%d.png" % [data.ground.get_basename(), i]
		add_child(Roof.create(load(art), GROUND_SCALE, data.roofs[i]))
	for light: Vector3 in data.lights:
		add_child(FireLight.create(light))


func _build_objects() -> void:
	for i: int in data.roots.size():
		var crossing: RootCrossing = RootCrossing.create(data.roots[i], data.id, i)
		# The way it opens has to be known to those who walk by the mesh.
		crossing.grown.connect(_bake_navigation)
		entities.add_child(crossing)
	for i: int in data.echoes.size():
		var way: EchoWay = EchoWay.create(data.echoes[i], data.id, i)
		way.opened.connect(_bake_navigation)
		entities.add_child(way)
	for leap: Vector4 in data.leaps:
		entities.add_child(FrostStep.create(Vector2(leap.x, leap.y), Vector2(leap.z, leap.w)))
		entities.add_child(FrostStep.create(Vector2(leap.z, leap.w), Vector2(leap.x, leap.y)))
	var ways: Array[SunWay] = []
	for i: int in data.sunways.size():
		var way: SunWay = SunWay.create(data.crystals[i], data.sunways[i], data.bridges[i], data.id, i)
		way.opened.connect(_bake_navigation)
		entities.add_child(way)
		ways.append(way)
	if data.waystone != Vector2.ZERO:
		entities.add_child(Waystone.create(data.waystone, data.id))
	if data.ash and not is_healed():
		var sky: CanvasLayer = CanvasLayer.new()
		sky.layer = 0
		sky.add_child(AshFall.new())
		add_child(sky)
	if data.time_tree != Vector2.ZERO:
		entities.add_child(TimeTree.create(data.time_tree, (Content.enemies[TimeTree.KEEPER] as BossData).seals))
	for pillar: Vector3 in data.pillars:
		entities.add_child(CourtPillar.create(Vector2(pillar.x, pillar.y), pillar.z))
	for shape: PackedVector2Array in data.walls:
		_add_shape(shape, WorldSpace.PHYSICS_SOLID)
	for shape: PackedVector2Array in data.water:
		_add_shape(shape, WorldSpace.PHYSICS_WATER)
	for trunk: Vector2 in data.trunks:
		entities.add_child(_static_body(trunk, WorldSpace.circle_polygon(TRUNK), WorldSpace.PHYSICS_SOLID))
	for y: int in data.layout.size():
		for x: int in data.layout[y].length():
			var center: Vector2 = Vector2(x + 0.5, y + 0.5)
			var tile: String = data.layout[y][x]
			match tile:
				# The pictures of these are part of the ground; only their bodies are made here.
				"T", "N", "Y", "f", "k", "O", "c":
					if tile == "f":
						_add_solid(center, WorldSpace.box_polygon(Vector2(0.2, 1.0)))
					else:
						_add_solid(center, WorldSpace.circle_polygon(0.3))
				"o":
					_add_scarecrow(center)
				"Q":
					_add_solid(center, WorldSpace.circle_polygon(0.46))
				"R":
					_add_solid(center, WorldSpace.circle_polygon(0.48))
				"G":
					_add_solid(center, WorldSpace.circle_polygon(0.25))
				"I":
					_add_solid(center, WorldSpace.circle_polygon(0.18))
				"V", "W", "H":
					_add_solid(center, WorldSpace.box_polygon(Vector2.ONE))
				"U":
					_add_solid(center, WorldSpace.box_polygon(Vector2(0.9, 0.9)))
				"F":
					_add_solid(center, WorldSpace.box_polygon(Vector2(1.0, 0.2)))
				"A":
					# Only the two pillars block; the way through stays open.
					for side: float in [-0.67, 0.67]:
						_add_solid(center + Vector2(side, -side), WorldSpace.circle_polygon(0.3))
				"C":
					_add_find(x, y, center, WorldSpace.box_polygon(Vector2(0.6, 0.45)))
				"j":
					_add_find(x, y, center, PackedVector2Array())
				"i":
					_add_find(x, y, center, WorldSpace.box_polygon(Vector2(0.7, 0.3)))
				"~", "^":
					entities.add_child(_static_body(center, WorldSpace.box_polygon(Vector2.ONE), WorldSpace.PHYSICS_WATER))
				"S":
					_start = center
				var other:
					if NPCS.has(other):
						entities.add_child(Npc.create(Content.npcs[NPCS[other]], center))
						_add_solid(center, WorldSpace.circle_polygon(0.35))
					elif GATHER.has(other):
						entities.add_child(GatherNode.create(Content.gathers[GATHER[other]], center, data.id))
					elif ENEMIES.has(other) and not _is_defeated(ENEMIES[other]) and not _is_gone(ENEMIES[other]):
						var spawn: Spawn = Spawn.new()
						spawn.id = ENEMIES[other]
						spawn.ground = center
						_spawns.append(spawn)
	# What a slab covers is out of reach until it moves.
	for thing: Node in entities.get_children():
		for way: SunWay in ways:
			if not way.bridge and thing is Find and way.area.has_point(WorldSpace.to_ground((thing as Find).position)):
				way.hide_thing(thing as Find)


func _add_solid(ground: Vector2, polygon: PackedVector2Array) -> void:
	entities.add_child(_static_body(ground, polygon, WorldSpace.PHYSICS_SOLID))


## Looks just as a strawman does before it wakes.
func _add_scarecrow(ground: Vector2) -> void:
	var sprite: SheetSprite = SheetSprite.create(Content.enemies[&"strawman"].sheet_path)
	sprite.position = WorldSpace.to_screen(ground)
	entities.add_child(sprite)
	sprite.face(Vector2.DOWN)
	sprite.show_frame(&"rise", 0)
	_add_solid(ground, WorldSpace.circle_polygon(0.3))


## A traced shape, given in ground metres.
func _add_shape(shape: PackedVector2Array, layer: int) -> void:
	var polygon: PackedVector2Array = PackedVector2Array()
	for point: Vector2 in shape:
		polygon.append(WorldSpace.to_screen(point))
	entities.add_child(_static_body(Vector2.ZERO, polygon, layer))


func _add_find(x: int, y: int, ground: Vector2, collision: PackedVector2Array) -> void:
	entities.add_child(Find.create(Content.finds[data.finds[Vector2i(x, y)]], ground))
	if not collision.is_empty():
		entities.add_child(_static_body(ground, collision, WorldSpace.PHYSICS_SOLID))


func _static_body(ground: Vector2, polygon: PackedVector2Array, layer: int) -> StaticBody2D:
	var body: StaticBody2D = StaticBody2D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	body.position = WorldSpace.to_screen(ground)
	var shape: CollisionPolygon2D = CollisionPolygon2D.new()
	shape.polygon = polygon
	body.add_child(shape)
	return body


func _build_edges() -> void:
	var size: Vector2 = data.size()
	var half: float = EDGE_THICKNESS * 0.5
	var along_x: PackedVector2Array = WorldSpace.box_polygon(Vector2(size.x, EDGE_THICKNESS))
	var along_y: PackedVector2Array = WorldSpace.box_polygon(Vector2(EDGE_THICKNESS, size.y))
	add_child(_static_body(Vector2(size.x * 0.5, -half), along_x, WorldSpace.PHYSICS_SOLID))
	add_child(_static_body(Vector2(size.x * 0.5, size.y + half), along_x, WorldSpace.PHYSICS_SOLID))
	add_child(_static_body(Vector2(-half, size.y * 0.5), along_y, WorldSpace.PHYSICS_SOLID))
	add_child(_static_body(Vector2(size.x + half, size.y * 0.5), along_y, WorldSpace.PHYSICS_SOLID))


func _bake_navigation() -> void:
	var size: Vector2 = data.size()
	var mesh: NavigationPolygon = NavigationPolygon.new()
	mesh.agent_radius = NAVIGATION_MARGIN
	mesh.parsed_geometry_type = NavigationPolygon.PARSED_GEOMETRY_STATIC_COLLIDERS
	mesh.parsed_collision_mask = WorldSpace.PHYSICS_SOLID | WorldSpace.PHYSICS_WATER
	mesh.add_outline(PackedVector2Array([
		Vector2.ZERO, WorldSpace.to_screen(Vector2(size.x, 0.0)), WorldSpace.to_screen(size), WorldSpace.to_screen(Vector2(0.0, size.y)),
	]))
	entities.navigation_polygon = mesh
	entities.bake_navigation_polygon(false)
