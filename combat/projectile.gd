class_name Projectile
extends Node2D
## A pooled projectile that bursts on the first enemy, wall, or at the end of its travel.

## Metres in front of the caster at which it appears.
const START: float = 0.4
## Seconds before a hanging shot is let go that it stops turning.
const AIM_LOCK: float = 0.45

const FIREBALL: Texture2D = preload("res://assets/placeholders/effects/fireball.png")

var skill: SkillData
## Only the side is kept, because whoever fired may be gone before the projectile lands.
var team: Combatant.Team
var _rng: RandomNumberGenerator = RandomNumberGenerator.new()
var direction: Vector2
var ground_position: Vector2
var power: float = 1.0
var critical_bonus: float = 0.0
var critical_multiplier: float = HitInfo.CRITICAL_MULTIPLIER
var _travelled: float = 0.0
## A shot that stops in the air after this many metres, for so long, and then flies on at its target.
var halt_after: float = 0.0
var hang_left: float = 0.0
var _trail: CPUParticles2D
var _sprite: Sprite2D


func _init() -> void:
	_sprite = Sprite2D.new()
	add_child(_sprite)
	_trail = CPUParticles2D.new()
	_trail.amount = 16
	_trail.lifetime = 0.35
	_trail.local_coords = false
	_trail.gravity = Vector2(0.0, -60.0)
	_trail.spread = 180.0
	_trail.initial_velocity_max = 25.0
	_trail.scale_amount_min = 3.0
	_trail.scale_amount_max = 7.0
	_trail.show_behind_parent = true
	add_child(_trail)


func launch(from_skill: SkillData, from: Combatant, aim: Vector2, start: float = START) -> void:
	skill = from_skill
	team = from.team
	_sprite.texture = skill.projectile_texture if skill.projectile_texture != null else FIREBALL
	_trail.color = skill.trail_color
	direction = aim
	ground_position = from.ground_position + aim * start
	_travelled = 0.0
	halt_after = 0.0
	hang_left = 0.0
	position = WorldSpace.to_screen(ground_position)
	_sprite.rotation = WorldSpace.to_screen(aim).angle()
	_trail.emitting = true
	_trail.restart()
	reset_physics_interpolation()


## Moves one tick. Returns true when the projectile is finished.
func advance(delta: float) -> bool:
	if hang_left > 0.0 and _travelled >= halt_after:
		_hang(delta)
		if _touches_target():
			_burst()
			return true
		return false
	var step: Vector2 = direction * skill.speed * delta
	var next: Vector2 = ground_position + step
	var ray: PhysicsRayQueryParameters2D = PhysicsRayQueryParameters2D.create(
			WorldSpace.to_screen(ground_position), WorldSpace.to_screen(next), WorldSpace.PHYSICS_SOLID)
	ray.hit_from_inside = true
	var blocked: bool = not get_world_2d().direct_space_state.intersect_ray(ray).is_empty()
	if not blocked:
		ground_position = next
		position = WorldSpace.to_screen(next)
		_travelled += step.length()
	if blocked or _travelled >= skill.travel or _touches_target():
		_burst()
		return true
	return false


## It turns after its target, and holds still for a moment before it goes, as a warning.
func _hang(delta: float) -> void:
	hang_left -= delta
	_trail.emitting = hang_left <= 0.0
	if hang_left < AIM_LOCK:
		return
	for target: Combatant in _targets():
		var toward: Vector2 = (target.ground_position - ground_position).normalized()
		if toward != Vector2.ZERO:
			direction = toward
			_sprite.rotation = WorldSpace.to_screen(toward).angle()


func _touches_target() -> bool:
	for target: Combatant in _targets():
		if target.can_be_hit() and target.ground_position.distance_to(ground_position) <= skill.radius + target.radius:
			return true
	return false


func _targets() -> Array[Combatant]:
	return Combatant.members(Combatant.Team.ENEMY if team == Combatant.Team.PLAYER else Combatant.Team.PLAYER)


func _burst() -> void:
	# A copy, because defeated targets leave the list while it is being read.
	for target: Combatant in _targets().duplicate():
		if HitShape.touches(skill.attack, ground_position, direction, target.ground_position, target.radius):
			var away: Vector2 = (target.ground_position - ground_position + direction * 0.3).normalized()
			var landed: bool = target.receive_hit(HitInfo.roll(skill.attack, away, _rng, power, critical_bonus, critical_multiplier))
			if landed and skill.slow > 0.0 and target.is_alive():
				target.apply_slow(skill.slow, skill.slow_time)
	EventBus.projectile_burst.emit(ground_position, skill.attack.reach)
