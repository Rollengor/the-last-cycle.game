class_name FireLight
extends Sprite2D
## The warm, flickering light of a fire or lantern.

const SIZE: float = 128.0

static var _glow: GradientTexture2D

var _size: float = 1.0
var _time: float = 0.0


## Takes the light in ground metres: centre (x, y) and reach (z).
static func create(at: Vector3) -> FireLight:
	var light: FireLight = FireLight.new()
	light.position = WorldSpace.to_screen(Vector2(at.x, at.y))
	light._size = WorldSpace.PER_METRE * at.z * 2.0 / SIZE
	light._time = at.x + at.y
	return light


func _ready() -> void:
	if _glow == null:
		var gradient: Gradient = Gradient.new()
		gradient.colors = PackedColorArray([Color(1.0, 0.55, 0.2, 0.32), Color(1.0, 0.45, 0.1, 0.0)])
		_glow = GradientTexture2D.new()
		_glow.gradient = gradient
		_glow.fill = GradientTexture2D.FILL_RADIAL
		_glow.fill_from = Vector2(0.5, 0.5)
		_glow.fill_to = Vector2(0.5, 0.0)
		_glow.width = int(SIZE)
		_glow.height = int(SIZE)
	texture = _glow
	var additive: CanvasItemMaterial = CanvasItemMaterial.new()
	additive.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	material = additive


func _process(delta: float) -> void:
	_time += delta
	scale = Vector2.ONE * _size * (1.0 + 0.05 * sin(_time * 9.0) + 0.03 * sin(_time * 23.0))
