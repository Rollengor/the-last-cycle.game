class_name FollowCamera
extends Camera2D
## Smooth follow with a little look-ahead. Shake is a separate offset.

## Below 1 shows more of the world. The interface is not affected.
const ZOOM: float = 0.55
## Scale for text that lives in the world, so that it stays readable at this zoom.
const TEXT_SCALE: float = 0.8 / ZOOM
const FOLLOW_SPEED: float = 7.0
const LOOK_AHEAD: float = 0.9
const LOOK_SPEED: float = 2.5
const EDGE: float = 5.0
const SHAKE_FADE: float = 26.0

## 0 turns screen shake off.
var shake_strength: float = 1.0
var _target: Combatant
var _map_size: Vector2
var _look: Vector2 = Vector2.ZERO
var _shake: float = 0.0


func _init(target: Combatant, map_size: Vector2) -> void:
	_target = target
	_map_size = map_size
	process_callback = Camera2D.CAMERA2D_PROCESS_PHYSICS


func _ready() -> void:
	zoom = Vector2.ONE * ZOOM
	position = _goal()
	make_current()
	EventBus.hit_landed.connect(_on_hit_landed)
	EventBus.projectile_burst.connect(func(_p: Vector2, _r: float) -> void: shake(4.0))


func shake(pixels: float) -> void:
	_shake = maxf(_shake, pixels * shake_strength)


func _physics_process(delta: float) -> void:
	var moving: bool = _target.velocity.length() > 20.0
	_look = _look.lerp(_target.facing * LOOK_AHEAD if moving else Vector2.ZERO, 1.0 - exp(-LOOK_SPEED * delta))
	position = position.lerp(_goal(), 1.0 - exp(-FOLLOW_SPEED * delta))


func _process(delta: float) -> void:
	_shake = maxf(0.0, _shake - SHAKE_FADE * delta)
	offset = Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * _shake


func _goal() -> Vector2:
	var ground: Vector2 = _target.ground_position + _look
	return Iso.to_screen(ground.clamp(Vector2.ONE * EDGE, _map_size - Vector2.ONE * EDGE)) + Vector2(0.0, -40.0)


func _on_hit_landed(target: Combatant, hit: HitInfo) -> void:
	if target.team == Combatant.Team.PLAYER:
		shake(7.0)
	elif hit.critical:
		shake(4.0)
