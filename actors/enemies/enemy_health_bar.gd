class_name EnemyHealthBar
extends Node2D
## Appears above an enemy once it has been hurt.

const SIZE: Vector2 = Vector2(64.0, 7.0)

var _fraction: float = 1.0


func _init(enemy: Enemy) -> void:
	position = Vector2(0.0, -72.0 * enemy.data.sprite_scale)
	z_index = 1
	hide()
	enemy.health_changed.connect(_on_health_changed)


func _on_health_changed(current: float, maximum: float) -> void:
	_fraction = current / maximum
	visible = _fraction > 0.0 and _fraction < 1.0
	queue_redraw()


func _draw() -> void:
	var box: Rect2 = Rect2(-SIZE * 0.5, SIZE)
	draw_rect(box.grow(2.0), Color(0.08, 0.06, 0.05, 0.85))
	draw_rect(Rect2(box.position, Vector2(SIZE.x * _fraction, SIZE.y)), Color("c8453b"))
