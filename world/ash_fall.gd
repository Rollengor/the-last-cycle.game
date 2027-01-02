class_name AshFall
extends CPUParticles2D
## Flakes of ash drifting down over the whole screen.


func _ready() -> void:
	amount = 90
	emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	direction = Vector2(0.35, 1.0).normalized()
	spread = 20.0
	gravity = Vector2.ZERO
	initial_velocity_min = 35.0
	initial_velocity_max = 75.0
	scale_amount_min = 2.0
	scale_amount_max = 5.0
	color = Color(0.78, 0.74, 0.72, 0.65)
	get_viewport().size_changed.connect(_cover_screen)
	_cover_screen()


func _cover_screen() -> void:
	var view: Vector2 = get_viewport().get_visible_rect().size
	# Spread over the whole screen, so that none has to fall the height of it first.
	position = view * 0.5
	emission_rect_extents = view * 0.55
	lifetime = 5.0
	preprocess = lifetime
