extends Node2D
## One screen of the top-down pixel art, to judge the look before the game moves to it.
##   godot --path . res://trial/trial.tscn
## Nothing is saved. Enemies come back, and the hero cannot fall.

const ART: String = "res://assets/topdown/"
## Screen pixels per art pixel.
const SCALE: float = PixelSprite.SCALE
const RESPAWN: float = 8.0
const NAVIGATION_MARGIN: float = 22.0
## A crown this close to the hero, in art pixels, turns see-through.
const UNDER_CROWN: float = 40.0

var player: Player
var _data: Dictionary
var _entities: NavigationRegion2D
var _projectiles: Projectiles
var _hazards: Hazards
var _crowns: Array[Sprite2D] = []
var _spawns: Array[Dictionary] = []
var _glow: Sprite2D
var _time: float = 0.0


class TrialCamera extends FollowCamera:
	var limit: Vector2

	func _ready() -> void:
		super()
		zoom = Vector2.ONE
		position = _goal()

	func _goal() -> Vector2:
		var half: Vector2 = get_viewport_rect().size * 0.5 / zoom
		var at: Vector2 = Iso.to_screen(_target.ground_position + _look)
		return at.clamp(half, (limit - half).max(half))


func _enter_tree() -> void:
	Iso.flat = true


func _exit_tree() -> void:
	Iso.flat = false


func _ready() -> void:
	GameState.autosave = false
	GameState.save_path = "user://trial_save.json"
	GameState.new_game()
	Progression.learn(GameState.hero, &"fireball")
	Enemy.safe_zone = Rect2()
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_data = JSON.parse_string(FileAccess.get_file_as_string(ART + "trial.json"))
	var ground: Sprite2D = _picture("ground", Vector2.ZERO)
	ground.centered = false
	ground.z_index = -10
	add_child(ground)
	_entities = NavigationRegion2D.new()
	_entities.y_sort_enabled = true
	add_child(_entities)
	_build_water()
	_build_things()
	_bake_navigation()
	_projectiles = Projectiles.new()
	_entities.add_child(_projectiles)
	_hazards = Hazards.new()
	_entities.add_child(_hazards)
	player = Player.new()
	player.sheets = ART + "hero"
	player.position = _point(_data["start"])
	player.projectiles = _projectiles
	_entities.add_child(player)
	add_child(Feedback.new())
	var camera: TrialCamera = TrialCamera.new(player, Vector2.ONE)
	camera.limit = _point(_data["size"])
	add_child(camera)
	var menus: Menus = Menus.new(player)
	add_child(menus)
	add_child(Hud.new(player, menus))
	for kind: Array in [[&"root_golem", "golem", "golems"], [&"forest_spider", "spider", "spiders"]]:
		var data: EnemyData = Content.enemies[kind[0]].duplicate()
		data.sheet_path = ART + kind[1]
		data.bar_height = 52.0 if kind[1] == "golem" else 34.0
		data.notice_range = 5.5
		for at: Array in _data[kind[2]]:
			_spawns.append({"data": data, "at": _point(at), "enemy": null, "wait": 0.0})


func _physics_process(delta: float) -> void:
	if player.health < player.max_health * 0.25:
		player.heal(player.max_health)
	for spawn: Dictionary in _spawns:
		if is_instance_valid(spawn["enemy"]):
			continue
		spawn["wait"] -= delta
		if spawn["wait"] <= 0.0:
			var enemy: Enemy = Enemy.create(spawn["data"], Iso.to_ground(spawn["at"]))
			enemy.projectiles = _projectiles
			enemy.hazards = _hazards
			_entities.add_child(enemy)
			spawn["enemy"] = enemy
			spawn["wait"] = RESPAWN


func _process(delta: float) -> void:
	_time += delta
	_glow.modulate.a = 0.55 + 0.08 * sin(_time * 9.0) + 0.05 * sin(_time * 23.0)
	for crown: Sprite2D in _crowns:
		var goal: float = 0.4 if crown.position.distance_to(player.position) < UNDER_CROWN * SCALE else 1.0
		crown.modulate.a = move_toward(crown.modulate.a, goal, 4.0 * delta)


## An art position from the layout, in screen pixels.
func _point(at: Array) -> Vector2:
	return Vector2(at[0], at[1]) * SCALE


func _picture(art: String, at: Vector2) -> Sprite2D:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.texture = load(ART + art + ".png")
	sprite.scale = Vector2.ONE * SCALE
	sprite.position = at
	return sprite


func _build_things() -> void:
	for thing: Dictionary in _data["things"]:
		var at: Vector2 = Vector2(thing["x"], thing["y"]) * SCALE
		var sprite: Sprite2D = _picture(thing["art"], at)
		if thing["kind"] == "tree":
			sprite.z_index = 5
			_crowns.append(sprite)
			add_child(sprite)
		else:
			_entities.add_child(sprite)
		if thing["kind"] == "fire":
			_glow = _fire_light(at)
			add_child(_glow)
	for solid: Dictionary in _data["solids"]:
		var shape: CircleShape2D = CircleShape2D.new()
		shape.radius = solid["r"] * SCALE
		_add_body(Vector2(solid["x"], solid["y"]) * SCALE, shape, Iso.PHYSICS_SOLID)
	for wall: Array in _data["walls"]:
		_add_box(Rect2(wall[0], wall[1], wall[2], wall[3]), Iso.PHYSICS_SOLID)


## The water and the cliff, as rows of boxes from the grid of blocked cells.
func _build_water() -> void:
	var cell: float = _data["cell"]
	var rows: Array = _data["water"]
	for y: int in rows.size():
		var line: String = rows[y]
		var start: int = -1
		for x: int in line.length() + 1:
			var wet: bool = x < line.length() and line[x] == "#"
			if wet and start < 0:
				start = x
			elif not wet and start >= 0:
				_add_box(Rect2(start * cell, y * cell, (x - start) * cell, cell), Iso.PHYSICS_WATER)
				start = -1
	var size: Vector2 = Vector2(_data["size"][0], _data["size"][1])
	for edge: Rect2 in [Rect2(-20, -20, size.x + 40, 20), Rect2(-20, size.y, size.x + 40, 20),
			Rect2(-20, 0, 20, size.y), Rect2(size.x, 0, 20, size.y)]:
		_add_box(edge, Iso.PHYSICS_SOLID)


func _add_box(art: Rect2, layer: int) -> void:
	var shape: RectangleShape2D = RectangleShape2D.new()
	shape.size = art.size * SCALE
	_add_body(art.get_center() * SCALE, shape, layer)


func _add_body(at: Vector2, shape: Shape2D, layer: int) -> void:
	var body: StaticBody2D = StaticBody2D.new()
	body.collision_layer = layer
	body.collision_mask = 0
	body.position = at
	var collision: CollisionShape2D = CollisionShape2D.new()
	collision.shape = shape
	body.add_child(collision)
	_entities.add_child(body)


func _bake_navigation() -> void:
	var size: Vector2 = _point(_data["size"])
	var mesh: NavigationPolygon = NavigationPolygon.new()
	mesh.agent_radius = NAVIGATION_MARGIN
	mesh.parsed_geometry_type = NavigationPolygon.PARSED_GEOMETRY_STATIC_COLLIDERS
	mesh.parsed_collision_mask = Iso.PHYSICS_SOLID | Iso.PHYSICS_WATER
	mesh.add_outline(PackedVector2Array([Vector2.ZERO, Vector2(size.x, 0.0), size, Vector2(0.0, size.y)]))
	_entities.navigation_polygon = mesh
	_entities.bake_navigation_polygon(false)


func _fire_light(at: Vector2) -> Sprite2D:
	var gradient: Gradient = Gradient.new()
	gradient.colors = PackedColorArray([Color(1.0, 0.55, 0.2, 0.45), Color(1.0, 0.4, 0.1, 0.0)])
	var texture: GradientTexture2D = GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = 220
	texture.height = 220
	var light: Sprite2D = Sprite2D.new()
	light.texture = texture
	light.position = at
	light.z_index = 4
	var material_add: CanvasItemMaterial = CanvasItemMaterial.new()
	material_add.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	light.material = material_add
	return light
