class_name Rain
extends CPUParticles2D
## A light rain over the whole screen.


func _ready() -> void:
	amount = 220
	lifetime = 0.8
	preprocess = 0.8
	emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	direction = Vector2(-0.18, 1.0).normalized()
	spread = 2.0
	gravity = Vector2.ZERO
	initial_velocity_min = 900.0
	initial_velocity_max = 1150.0
	var drop: Image = Image.create(10, 34, false, Image.FORMAT_RGBA8)
	for y: int in 34:
		@warning_ignore("integer_division")
		drop.fill_rect(Rect2i(6 - y * 5 / 34, y, 3, 1), Color(0.82, 0.9, 1.0, 0.25 + 0.65 * y / 34.0))
	texture = ImageTexture.create_from_image(drop)
	get_viewport().size_changed.connect(_cover_screen)
	_cover_screen()


func _cover_screen() -> void:
	var view: Vector2 = get_viewport().get_visible_rect().size
	# Born above the screen, and wide enough for the slant.
	position = Vector2(view.x * 0.6, -40.0)
	emission_rect_extents = Vector2(view.x * 0.7, 30.0)
	lifetime = (view.y + 80.0) / 1000.0
