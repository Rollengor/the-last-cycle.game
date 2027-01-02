class_name Enemy
extends Combatant
## An enemy driven entirely by EnemyData.

enum State { ROAM, CHASE, ATTACK, HIT, DEAD, DORMANT, RISING }

const MAX_ATTACKERS: int = 2
const THINK_INTERVAL: float = 0.25
const SEPARATION: float = 1.1
const CORPSE_TIME: float = 1.6

static var _attackers: Array[Enemy] = []
## Ground area where enemies neither see nor follow. Set by the world.
static var safe_zone: Rect2 = Rect2()

var data: EnemyData
var state: State = State.ROAM
var target: Combatant
## Set by the world. Needed only by enemies that shoot or leave something behind.
var projectiles: Projectiles
var hazards: Hazards
var _runner: AttackRunner = AttackRunner.new()
var _telegraph: Telegraph
var _home: Vector2
var _goal: Vector2
var _path: PackedVector2Array = PackedVector2Array()
var _clear_line: bool = true
var _state_time: float = 0.0
var _think_left: float = 0.0
var _cooldown_left: float = 0.0
var _stagger_immunity_left: float = 0.0
var _circle_side: float = 1.0
var _retreat_left: float = 0.0


static func create(enemy_data: EnemyData, ground: Vector2) -> Enemy:
	var enemy: Enemy = Boss.new() if enemy_data is BossData else Enemy.new()
	enemy.data = enemy_data
	enemy.health = enemy_data.max_health
	enemy.ground_position = ground
	return enemy


func _ready() -> void:
	setup(data.sheet_path, data.max_health, data.radius)
	_home = ground_position
	_goal = _home
	_circle_side = 1.0 if rng.randf() < 0.5 else -1.0
	# Spread the thinking of a group over different frames.
	_think_left = rng.randf() * THINK_INTERVAL
	_telegraph = Telegraph.new()
	add_child(_telegraph)
	# A boss has its bar at the top of the screen.
	if not data is BossData:
		add_child(EnemyHealthBar.new(self))
	if data.ward_radius > 0.0:
		add_child(WardAura.new(self))
	if data.wake_range > 0.0 and not data is BossData:
		state = State.DORMANT
		facing = Vector2.DOWN
		sprite.face(facing)
		sprite.show_frame(&"rise", 0)


func _exit_tree() -> void:
	super()
	_attackers.erase(self)


func _physics_process(delta: float) -> void:
	_state_time += delta
	_cooldown_left = maxf(0.0, _cooldown_left - delta)
	_stagger_immunity_left = maxf(0.0, _stagger_immunity_left - delta)
	_think_left -= delta
	_retreat_left = maxf(0.0, _retreat_left - delta)
	if _think_left <= 0.0:
		_think_left = THINK_INTERVAL
		_think()
	match state:
		State.ROAM:
			_roam(delta)
		State.CHASE:
			_chase(delta)
		State.ATTACK:
			_attack(delta)
		State.HIT:
			move_ground(Vector2.ZERO, delta)
			if _state_time >= data.hit_stun:
				_enter(State.CHASE)
		State.DEAD:
			_fade_out(delta)
		State.DORMANT:
			move_ground(Vector2.ZERO, delta)
		State.RISING:
			move_ground(Vector2.ZERO, delta)
			if _state_time >= sprite.length(&"rise"):
				_think_left = 0.0
				_enter(State.CHASE)
	update_visuals(delta)


## A sleeping enemy and one that is still getting up cannot be hurt.
func can_be_hit() -> bool:
	return is_alive() and state != State.DORMANT and state != State.RISING


func receive_hit(hit: HitInfo) -> bool:
	if can_be_hit() and is_guarding(hit.direction):
		var passed: float = 1.0 - data.guard
		hit.blocked = true
		hit.amount = maxi(1, roundi(hit.amount * passed))
		hit.knockback *= passed
		hit.staggers = false
	if can_be_hit() and ward_giver() != null:
		hit.amount = maxi(1, roundi(hit.amount * (1.0 - ward_giver().data.ward)))
	return super(hit)


## The living light that shields this one, or null.
func ward_giver() -> Enemy:
	if data.ward_radius > 0.0:
		return null
	for other: Combatant in members(team):
		var enemy: Enemy = other as Enemy
		if enemy != null and enemy.data.ward_radius > 0.0 \
				and enemy.ground_position.distance_to(ground_position) <= enemy.data.ward_radius:
			return enemy
	return null


## True if its shield meets a hit travelling in this ground direction. It is lowered while it strikes.
func is_guarding(direction: Vector2) -> bool:
	return data.guard > 0.0 and state != State.ATTACK and direction != Vector2.ZERO \
			and absf(facing.angle_to(-direction)) <= deg_to_rad(data.guard_degrees * 0.5)


func _enter(next: State) -> void:
	if state == State.ATTACK and next != State.ATTACK:
		_attackers.erase(self)
		_telegraph.stop()
	state = next
	_state_time = 0.0


## Slower decisions: whom to chase and how to get there.
func _think() -> void:
	if state == State.DEAD or state == State.RISING:
		return
	if state == State.DORMANT:
		_listen()
		return
	if target != null and (not is_instance_valid(target) or not target.is_alive() or safe_zone.has_point(target.ground_position)):
		target = null
	if target == null:
		for candidate: Combatant in opponents():
			if candidate.ground_position.distance_to(ground_position) <= data.notice_range and not safe_zone.has_point(candidate.ground_position):
				_notice(candidate)
	elif target.ground_position.distance_to(ground_position) > data.forget_range:
		target = null
	if target == null:
		if state == State.CHASE:
			_enter(State.ROAM)
			_goal = _home
		return
	_clear_line = _can_walk_straight(target.position)
	if _clear_line:
		_path.clear()
	else:
		_path = NavigationServer2D.map_get_path(get_world_2d().navigation_map, position, target.position, true)


## Wakes when an opponent comes close.
func _listen() -> void:
	for candidate: Combatant in opponents():
		if candidate.ground_position.distance_to(ground_position) <= data.wake_range and not safe_zone.has_point(candidate.ground_position):
			target = candidate
			sprite.play(&"rise", true)
			_enter(State.RISING)
			return


func _notice(candidate: Combatant) -> void:
	target = candidate
	if state == State.ROAM:
		_enter(State.CHASE)


func _roam(delta: float) -> void:
	var offset: Vector2 = _goal - ground_position
	if offset.length() < 0.2 or _state_time > 4.0:
		sprite.play(&"idle")
		move_ground(Vector2.ZERO, delta)
		if _state_time > 5.5:
			_goal = _home + Vector2.from_angle(rng.randf() * TAU) * rng.randf() * data.roam_radius
			_state_time = 0.0
		return
	_walk(offset.normalized(), data.roam_speed, delta)


func _chase(delta: float) -> void:
	if target == null or not is_instance_valid(target):
		move_ground(Vector2.ZERO, delta)
		return
	var offset: Vector2 = target.ground_position - ground_position
	var distance: float = offset.length()
	var toward: Vector2 = offset.normalized()
	if _retreat_left > 0.0:
		_walk(-toward, data.chase_speed, delta)
		return
	var chosen: AttackData = _choose_attack(distance)
	if chosen != null and _clear_line and _cooldown_left <= 0.0 and _attackers.size() < MAX_ATTACKERS:
		_attackers.append(self)
		facing = toward
		_runner.start(chosen, toward)
		_enter(State.ATTACK)
		return
	# What cannot move only waits, and has no drawing of a walk.
	if data.chase_speed <= 0.0:
		sprite.play(&"idle")
		move_ground(Vector2.ZERO, delta)
		return
	if _clear_line and distance < data.circle_range + 0.4:
		# Waiting for a turn: circle, and drift back to the preferred distance.
		var sideways: Vector2 = toward.orthogonal() * _circle_side
		var correction: Vector2 = toward * clampf(distance - data.circle_range, -1.0, 1.0)
		_walk((sideways * 0.7 + correction).normalized(), data.chase_speed * 0.5, delta)
		facing = toward
		if bumped:
			_circle_side = -_circle_side
		return
	_walk(toward if _clear_line else _next_path_direction(), data.chase_speed, delta)


func _choose_attack(distance: float) -> AttackData:
	if data.close_attack != null and distance <= data.close_range:
		return data.close_attack
	return data.attack if distance <= data.attack_range else null


func _attack(delta: float) -> void:
	if _runner.in_windup() and not _runner.aim_is_locked() and is_instance_valid(target):
		var toward: Vector2 = (target.ground_position - ground_position).normalized()
		if toward != Vector2.ZERO:
			_runner.aim = toward
			facing = toward
	_runner.tick(delta * time_scale())
	var attack: AttackData = _runner.data
	if data.shot == null:
		strike(_runner)
		if data.bursts and _runner.just_struck:
			_burst()
			return
	elif _runner.just_struck:
		EventBus.attack_struck.emit(self, attack, _runner.aim)
		projectiles.fire(data.shot, self, _runner.aim)
	if _runner.in_windup():
		_telegraph.display(attack, _runner.aim, _runner.elapsed / attack.windup)
	else:
		_telegraph.stop()
	sprite.show_frame(attack.animation, _runner.frame())
	move_ground(_runner.aim * attack.lunge_speed if _runner.active else Vector2.ZERO, delta)
	if _runner.is_done():
		if data.follow_up != null and attack != data.follow_up and is_instance_valid(target) and target.is_alive():
			var again: Vector2 = (target.ground_position - ground_position).normalized()
			facing = again if again != Vector2.ZERO else facing
			_runner.start(data.follow_up, facing)
			return
		_cooldown_left = data.attack_cooldown * rng.randf_range(0.85, 1.3)
		_retreat_left = data.retreat_time
		_enter(State.CHASE)


## Gone by its own strike: no one has beaten it, so there is neither experience nor loot.
func _burst() -> void:
	EventBus.area_burst.emit(ground_position, _runner.data.reach, Color(1.0, 0.55, 0.15))
	health = 0.0
	health_changed.emit(health, max_health)
	members(team).erase(self)
	_on_death()


func _walk(direction: Vector2, speed: float, delta: float) -> void:
	var steering: Vector2 = direction
	for other: Combatant in members(team):
		var apart: Vector2 = ground_position - other.ground_position
		var distance: float = apart.length()
		if other != self and distance < SEPARATION and distance > 0.001:
			steering += apart / distance * (1.0 - distance / SEPARATION) * 1.5
	steering = steering.limit_length(1.0)
	if direction != Vector2.ZERO:
		facing = direction
	sprite.play(&"run" if speed > 2.0 else &"walk")
	move_ground(steering * speed * sprite.stride(), delta)


func _next_path_direction() -> Vector2:
	while _path.size() > 0 and position.distance_to(_path[0]) < 14.0:
		_path.remove_at(0)
	if _path.is_empty():
		return Vector2.ZERO
	return WorldSpace.to_ground(_path[0] - position).normalized()


## Checks both sides of the body, so that it does not get caught on corners.
func _can_walk_straight(to: Vector2) -> bool:
	var space: PhysicsDirectSpaceState2D = get_world_2d().direct_space_state
	var side: Vector2 = WorldSpace.to_screen(WorldSpace.to_ground(to - position).normalized().orthogonal() * radius)
	for shift: Vector2 in [side, -side]:
		var ray: PhysicsRayQueryParameters2D = PhysicsRayQueryParameters2D.create(position + shift, to + shift, collision_mask)
		if not space.intersect_ray(ray).is_empty():
			return false
	return true


func _on_hurt(hit: HitInfo) -> void:
	if target == null and not opponents().is_empty():
		target = opponents()[0]
	if data.unstoppable:
		_push = Vector2.ZERO
	if state == State.ATTACK and (_runner.active or data.unstoppable):
		return
	if hit.staggers and not data.unstoppable and _stagger_immunity_left <= 0.0:
		_stagger_immunity_left = data.stagger_immunity
		sprite.play(&"hit", true)
		_enter(State.HIT)
	elif state == State.ROAM:
		_enter(State.CHASE)


func _on_death() -> void:
	_enter(State.DEAD)
	sprite.play(&"death", true)
	if data.death_hazard != null and hazards != null:
		hazards.add(data.death_hazard, ground_position, team)


func _fade_out(delta: float) -> void:
	move_ground(Vector2.ZERO, delta)
	# A long death is seen to the end before the remains fade.
	var gone: float = maxf(CORPSE_TIME, sprite.length(&"death") + 0.9)
	modulate.a = clampf((gone - _state_time) / 0.5, 0.0, 1.0)
	if _state_time >= gone:
		queue_free()
