class_name Combatant
extends CharacterBody2D
## Anything that can fight: health, facing, movement in metres, knockback and a sprite.

signal health_changed(current: float, maximum: float)

enum Team { PLAYER, ENEMY }

const KNOCKBACK_FADE: float = 14.0
const MAX_SLIDES: int = 4
const FLASH_TIME: float = 0.09
const FLASH: Color = Color(3.5, 3.5, 3.5)

static var _members: Dictionary[Team, Array] = {
	Team.PLAYER: [] as Array[Combatant], Team.ENEMY: [] as Array[Combatant],
}

var team: Team = Team.ENEMY
var radius: float = 0.35
var max_health: float = 100.0
var health: float = 100.0
var facing: Vector2 = Vector2(1.0, 1.0).normalized()
var rng: RandomNumberGenerator = RandomNumberGenerator.new()
var sprite: SheetSprite
## Multiplies incoming damage.
var damage_taken: float = 1.0
var slow_amount: float = 0.0
var _slow_left: float = 0.0
## True if something blocked the last movement.
var bumped: bool = false
var _push: Vector2 = Vector2.ZERO
var _flash_left: float = 0.0

var ground_position: Vector2:
	get:
		return Iso.to_ground(position)
	set(value):
		position = Iso.to_screen(value)


## Living members of a team.
static func members(of_team: Team) -> Array[Combatant]:
	return _members[of_team]


func opponents() -> Array[Combatant]:
	return members(Team.ENEMY if team == Team.PLAYER else Team.PLAYER)


func setup(sheet_path: String, health_points: float, body_radius: float) -> void:
	max_health = health_points
	health = health_points
	radius = body_radius
	motion_mode = CharacterBody2D.MOTION_MODE_FLOATING
	collision_layer = 0
	collision_mask = Iso.PHYSICS_SOLID | Iso.PHYSICS_WATER
	var body: CollisionPolygon2D = CollisionPolygon2D.new()
	body.polygon = Iso.circle_polygon(body_radius)
	add_child(body)
	sprite = SheetSprite.create(sheet_path)
	# Pixel art has its shadow painted in.
	if not sprite is PixelSprite:
		var shadow: Polygon2D = Polygon2D.new()
		shadow.polygon = Iso.circle_polygon(body_radius * 0.9, 20)
		shadow.color = Color(0.0, 0.0, 0.0, 0.28)
		shadow.z_index = -1
		add_child(shadow)
	add_child(sprite)


func _enter_tree() -> void:
	if health > 0.0 and self not in members(team):
		members(team).append(self)


func _exit_tree() -> void:
	members(team).erase(self)


func is_alive() -> bool:
	return health > 0.0


func can_be_hit() -> bool:
	return is_alive()


## Applies a hit. Returns false if it was avoided.
func receive_hit(hit: HitInfo) -> bool:
	if not can_be_hit():
		return false
	hit.amount = maxi(1, roundi(hit.amount * damage_taken))
	health = maxf(0.0, health - hit.amount)
	_push = hit.direction * hit.knockback
	_flash_left = FLASH_TIME
	sprite.modulate = FLASH
	health_changed.emit(health, max_health)
	EventBus.hit_landed.emit(self, hit)
	if is_alive():
		_on_hurt(hit)
	else:
		members(team).erase(self)
		_on_death()
		EventBus.combatant_died.emit(self)
	return true


func heal(amount: float) -> void:
	health = minf(max_health, health + amount)
	health_changed.emit(health, max_health)


## Moves at a ground velocity (metres per second), plus any knockback.
## Slides in ground space: move_and_slide() would use screen angles and drift along walls hit head-on.
func move_ground(ground_velocity: Vector2, delta: float) -> void:
	var from: Vector2 = position
	var remaining: Vector2 = (ground_velocity * time_scale() + _push) * delta
	bumped = false
	for i: int in MAX_SLIDES:
		if remaining.is_zero_approx():
			break
		var collision: KinematicCollision2D = move_and_collide(Iso.to_screen(remaining))
		if collision == null:
			break
		bumped = true
		remaining = Iso.to_ground(collision.get_remainder()).slide(Iso.normal_to_ground(collision.get_normal()))
	velocity = (position - from) / delta
	_push = _push.move_toward(Vector2.ZERO, KNOCKBACK_FADE * delta)


## Slows movement and attacks. The strongest slow wins.
func apply_slow(amount: float, time: float) -> void:
	slow_amount = maxf(slow_amount, amount)
	_slow_left = maxf(_slow_left, time)
	sprite.self_modulate = Color(0.6, 0.8, 1.3)


func time_scale() -> float:
	return 1.0 - slow_amount


func update_visuals(delta: float) -> void:
	if _slow_left > 0.0:
		_slow_left -= delta
		if _slow_left <= 0.0:
			slow_amount = 0.0
			sprite.self_modulate = Color.WHITE
	sprite.face(facing)
	if _flash_left > 0.0:
		_flash_left -= delta
		if _flash_left <= 0.0:
			sprite.modulate = Color.WHITE


## Lands the current strike, if any.
func strike(runner: AttackRunner, power: float = 1.0, critical_bonus: float = 0.0,
		critical_multiplier: float = HitInfo.CRITICAL_MULTIPLIER) -> void:
	if runner.just_struck:
		EventBus.attack_struck.emit(self, runner.data, runner.aim)
	for target: Combatant in runner.collect_hits(ground_position, opponents()):
		var away: Vector2 = (target.ground_position - ground_position).normalized()
		target.receive_hit(HitInfo.roll(runner.data, away if away != Vector2.ZERO else runner.aim, rng,
				power, critical_bonus, critical_multiplier))


func _on_hurt(_hit: HitInfo) -> void:
	pass


func _on_death() -> void:
	pass
