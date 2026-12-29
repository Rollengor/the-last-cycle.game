extends Node2D
## The painted camp as a location, to try how it looks and walks. No characters yet: the marker only
## shows the size of one and runs into what blocks the way.
##   godot --path . res://trial/trial.tscn
## Walk with WASD, the arrows, or by holding the mouse button. Esc leaves.

const ART: String = "res://assets/topdown/"
## Metres per second and radius of the marker, as the hero has them.
const SPEED: float = 4.4
const BODY: float = 0.32
const METRE: float = 48.0
## A crown fades when the marker is this close to its middle, as a share of its size.
const UNDER: float = 1.05
const FADED: float = 0.55

var marker: CharacterBody2D
var _data: Dictionary
var _scale: float
var _crowns: Array[Polygon2D] = []
var _lights: Array[Sprite2D] = []
var _time: float = 0.0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_data = JSON.parse_string(FileAccess.get_file_as_string(ART + "trial.json"))
	_scale = _data["scale"]
	var picture: Texture2D = load(ART + "ground.png")
	var ground: Sprite2D = Sprite2D.new()
	ground.texture = picture
	ground.centered = false
	ground.scale = Vector2.ONE * _scale
	add_child(ground)
	for shape: Array in _data["blocked"]:
		var polygon: PackedVector2Array = PackedVector2Array()
		for point: Array in shape:
			polygon.append(Vector2(point[0], point[1]) * _scale)
		var collision: CollisionPolygon2D = CollisionPolygon2D.new()
		collision.polygon = polygon
		_add_body(Vector2.ZERO, collision)
	for trunk: Array in _data["trunks"]:
		var circle: CircleShape2D = CircleShape2D.new()
		circle.radius = 8.0 * _scale
		var collision: CollisionShape2D = CollisionShape2D.new()
		collision.shape = circle
		_add_body(Vector2(trunk[0], trunk[1]) * _scale, collision)
	_add_marker()
	for crown: Array in _data["crowns"]:
		_add_crown(picture, Vector2(crown[0], crown[1]), Vector2(crown[2], crown[3]))
	for light: Array in _data["lights"]:
		_add_light(Vector2(light[0], light[1]) * _scale, light[2] * _scale)


func _physics_process(_delta: float) -> void:
	var move: Vector2 = Input.get_vector(&"ui_left", &"ui_right", &"ui_up", &"ui_down")
	move += Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
			float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	if move == Vector2.ZERO and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		var toward: Vector2 = get_global_mouse_position() - marker.position
		move = toward.normalized() if toward.length() > 8.0 else Vector2.ZERO
	walk(move)


## Moves the marker in a direction for one physics step.
func walk(direction: Vector2) -> void:
	marker.velocity = direction.limit_length(1.0) * SPEED * METRE
	marker.move_and_slide()


func _process(delta: float) -> void:
	_time += delta
	for i: int in _lights.size():
		_lights[i].modulate.a = 0.7 + 0.18 * sin(_time * 9.0 + i * 1.7) + 0.1 * sin(_time * 23.0 + i)
	for crown: Polygon2D in _crowns:
		var apart: Vector2 = (marker.position - crown.position) / (crown.get_meta(&"radii") as Vector2)
		var goal: float = FADED if apart.length() < UNDER else 1.0
		crown.modulate.a = move_toward(crown.modulate.a, goal, 4.0 * delta)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"ui_cancel"):
		get_tree().quit()


func _add_body(at: Vector2, collision: Node2D) -> void:
	var body: StaticBody2D = StaticBody2D.new()
	body.position = at
	body.add_child(collision)
	add_child(body)


func _add_marker() -> void:
	marker = CharacterBody2D.new()
	marker.motion_mode = CharacterBody2D.MOTION_MODE_FLOATING
	marker.position = Vector2(_data["start"][0], _data["start"][1]) * _scale
	var circle: CircleShape2D = CircleShape2D.new()
	circle.radius = BODY * METRE
	var collision: CollisionShape2D = CollisionShape2D.new()
	collision.shape = circle
	marker.add_child(collision)
	for dot: Array in [[Vector2(5, 7), BODY * METRE, Color(0, 0, 0, 0.45)], [Vector2.ZERO, BODY * METRE, Color(0.08, 0.06, 0.08)],
			[Vector2.ZERO, BODY * METRE - 3.0, Color(0.92, 0.86, 0.68)]]:
		var disc: Polygon2D = Polygon2D.new()
		disc.polygon = _oval(Vector2.ONE * dot[1])
		disc.position = dot[0]
		disc.color = dot[2]
		marker.add_child(disc)
	var camera: Camera2D = Camera2D.new()
	camera.process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = int(_data["size"][0] * _scale)
	camera.limit_bottom = int(_data["size"][1] * _scale)
	marker.add_child(camera)
	add_child(marker)


func _oval(radii: Vector2) -> PackedVector2Array:
	var points: PackedVector2Array = PackedVector2Array()
	for i: int in 24:
		points.append(Vector2.from_angle(TAU * i / 24.0) * radii)
	return points


## A piece of the picture drawn again above whoever walks, so that they pass under the tree.
func _add_crown(picture: Texture2D, at: Vector2, radii: Vector2) -> void:
	var crown: Polygon2D = Polygon2D.new()
	var shape: PackedVector2Array = _oval(radii)
	var uv: PackedVector2Array = PackedVector2Array()
	for point: Vector2 in shape:
		uv.append(at + point)
	crown.polygon = Transform2D.IDENTITY.scaled(Vector2.ONE * _scale) * shape
	crown.texture = picture
	crown.uv = uv
	crown.position = at * _scale
	crown.set_meta(&"radii", radii * _scale)
	add_child(crown)
	_crowns.append(crown)


func _add_light(at: Vector2, radius: float) -> void:
	var gradient: Gradient = Gradient.new()
	gradient.colors = PackedColorArray([Color(1.0, 0.55, 0.2, 0.4), Color(1.0, 0.45, 0.1, 0.0)])
	var texture: GradientTexture2D = GradientTexture2D.new()
	texture.gradient = gradient
	texture.fill = GradientTexture2D.FILL_RADIAL
	texture.fill_from = Vector2(0.5, 0.5)
	texture.fill_to = Vector2(1.0, 0.5)
	texture.width = int(radius * 2.0)
	texture.height = texture.width
	var light: Sprite2D = Sprite2D.new()
	light.texture = texture
	light.position = at
	var additive: CanvasItemMaterial = CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	light.material = additive
	add_child(light)
	_lights.append(light)
