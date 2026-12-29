extends Node2D
## The test location in the top-down pixel art, without characters, to judge the look.
##   godot --path . res://trial/trial.tscn
## Look around with WASD or the arrows, or by dragging. Esc leaves.

const ART: String = "res://assets/topdown/"
const PAN_SPEED: float = 700.0

var camera: Camera2D
var _data: Dictionary
## Lights to flicker: the sprite and its phase.
var _lights: Array[Sprite2D] = []
var _time: float = 0.0


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_data = JSON.parse_string(FileAccess.get_file_as_string(ART + "trial.json"))
	var ground: Sprite2D = _picture("ground", Vector2.ZERO)
	ground.centered = false
	ground.z_index = -10
	add_child(ground)
	var standing: Node2D = Node2D.new()
	standing.y_sort_enabled = true
	add_child(standing)
	for thing: Dictionary in _data["things"]:
		var at: Vector2 = Vector2(thing["x"], thing["y"])
		var sprite: Sprite2D = _picture(thing["art"], at)
		if thing["kind"] == "tree":
			sprite.z_index = 5
			add_child(sprite)
		else:
			standing.add_child(sprite)
		if thing["kind"] == "fire":
			_add_light(at, 170.0, Color(1.0, 0.55, 0.2))
		elif thing["kind"] == "torch":
			_add_light(at, 90.0, Color(1.0, 0.6, 0.25))
	_add_light(_point(_data["forge"]), 110.0, Color(1.0, 0.35, 0.12))
	camera = Camera2D.new()
	camera.position = _point(_data["start"])
	camera.limit_left = 0
	camera.limit_top = 0
	camera.limit_right = int(_data["size"][0])
	camera.limit_bottom = int(_data["size"][1])
	add_child(camera)


func _process(delta: float) -> void:
	_time += delta
	for i: int in _lights.size():
		_lights[i].modulate.a = 0.75 + 0.14 * sin(_time * 9.0 + i * 1.7) + 0.08 * sin(_time * 23.0 + i)
	var move: Vector2 = Input.get_vector(&"ui_left", &"ui_right", &"ui_up", &"ui_down")
	move += Vector2(float(Input.is_physical_key_pressed(KEY_D)) - float(Input.is_physical_key_pressed(KEY_A)),
			float(Input.is_physical_key_pressed(KEY_S)) - float(Input.is_physical_key_pressed(KEY_W)))
	_pan(move.limit_length(1.0) * PAN_SPEED * delta)


func _unhandled_input(event: InputEvent) -> void:
	var motion: InputEventMouseMotion = event as InputEventMouseMotion
	if motion != null and motion.button_mask & MOUSE_BUTTON_MASK_LEFT:
		_pan(-motion.relative)
	elif event.is_action_pressed(&"ui_cancel"):
		get_tree().quit()


## Moves the view, and keeps its centre where it can actually go.
func _pan(by: Vector2) -> void:
	var half: Vector2 = get_viewport_rect().size * 0.5
	var size: Vector2 = _point(_data["size"])
	camera.position = (camera.position + by).clamp(half, (size - half).max(half))


func _point(at: Array) -> Vector2:
	return Vector2(at[0], at[1])


func _picture(art: String, at: Vector2) -> Sprite2D:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.texture = load(ART + art + ".png")
	sprite.position = at
	return sprite


func _add_light(at: Vector2, radius: float, color: Color) -> void:
	var gradient: Gradient = Gradient.new()
	gradient.colors = PackedColorArray([Color(color, 0.42), Color(color, 0.0)])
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
	light.z_index = 4
	var additive: CanvasItemMaterial = CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	light.material = additive
	add_child(light)
	_lights.append(light)
