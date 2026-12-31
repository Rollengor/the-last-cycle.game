class_name Boss
extends Enemy
## Runs the phases of BossData. It never moves. ROAM and CHASE mean resting between moves.

## Seconds of rest when a new phase begins.
const PHASE_PAUSE: float = 1.5
## Seconds after its death at which it speaks.
const WORDS_AFTER: float = 1.4

var boss: BossData
## Set by the world: makes an enemy of an id at a ground position.
var summon: Callable
var phase: int = 0
var nodes: Array[Enemy] = []
var _summoned: Array[Enemy] = []
var _move: BossMove
var _next_move: int = 0
var _bursts_left: int = 0
var _burst_in: float = 0.0
var _pause_left: float = 0.0
var _phase_due: bool = false
var _spoken: bool = false
var _body: CollisionPolygon2D


func _ready() -> void:
	boss = data as BossData
	super()
	facing = Vector2.DOWN
	sprite.face(facing)
	state = State.DORMANT
	var body: StaticBody2D = StaticBody2D.new()
	body.collision_layer = WorldSpace.PHYSICS_SOLID
	body.collision_mask = 0
	_body = CollisionPolygon2D.new()
	_body.polygon = WorldSpace.circle_polygon(boss.body_radius)
	body.add_child(_body)
	add_child(body)
	# Its own body must not stop it.
	collision_mask = 0


func is_armoured() -> bool:
	# Untyped: a node that has faded away is a freed object.
	for node: Variant in nodes:
		if is_instance_valid(node) and (node as Enemy).is_alive():
			return true
	return false


func receive_hit(hit: HitInfo) -> bool:
	if not can_be_hit():
		return false
	if is_armoured():
		hit.amount = maxi(1, roundi(hit.amount * boss.armour))
	# One blow cannot carry past the start of the next phase, so that none is skipped.
	if phase + 1 < boss.phases.size():
		hit.amount = mini(hit.amount, ceili(health - boss.phases[phase + 1].from_health * max_health))
		hit.amount = maxi(hit.amount, 1)
	return super(hit)


func _physics_process(delta: float) -> void:
	_state_time += delta
	match state:
		State.DORMANT:
			_listen()
		State.DEAD:
			_fade_out(delta)
			if not _spoken and _state_time >= WORDS_AFTER:
				_speak()
		_:
			_fight(delta)
	update_visuals(delta)


func _listen() -> void:
	if boss.quest != &"" and not GameState.hero.quests.has(boss.quest):
		return
	for candidate: Combatant in opponents():
		if candidate.ground_position.distance_to(ground_position) <= data.wake_range:
			target = candidate
			_pause_left = PHASE_PAUSE
			_enter(State.CHASE)
			EventBus.boss_engaged.emit(self)
			return


func _fight(delta: float) -> void:
	if _phase_due:
		_begin_phase()
	if target == null or not is_instance_valid(target) or not target.is_alive():
		target = null
		for candidate: Combatant in opponents():
			target = candidate
	if state == State.ATTACK:
		_perform(delta)
		return
	sprite.play(&"idle")
	_pause_left -= delta
	if _pause_left <= 0.0 and target != null and target.ground_position.distance_to(ground_position) <= data.forget_range:
		_start_next_move()


func _start_next_move() -> void:
	var moves: Array[BossMove] = boss.phases[phase].moves
	# A sweep that could not reach is passed over.
	for i: int in moves.size():
		var move: BossMove = moves[_next_move % moves.size()]
		_next_move += 1
		var toward: Vector2 = (target.ground_position - ground_position).normalized()
		if move.kind == BossMove.Kind.SWEEP:
			if target.ground_position.distance_to(ground_position) > move.attack.reach + target.radius:
				continue
			_runner.start(move.attack, toward)
			facing = toward
		elif move.kind == BossMove.Kind.VOLLEY:
			_runner.start(move.attack, toward)
			facing = toward
		_move = move
		_bursts_left = move.count
		_burst_in = 0.0
		_enter(State.ATTACK)
		return


func _perform(delta: float) -> void:
	match _move.kind:
		BossMove.Kind.SWEEP:
			_attack(delta)
			if state != State.ATTACK:
				_pause_left = _move.pause
		BossMove.Kind.VOLLEY:
			_throw(delta)
		BossMove.Kind.RING:
			for i: int in _move.count:
				hazards.add(_move.hazard, ground_position + Vector2.from_angle(TAU * i / _move.count) * _move.radius, team)
			_rest(_move.hazard.attack.windup + _move.pause)
		BossMove.Kind.CAGE:
			if target != null:
				var turn: float = rng.randf() * TAU
				for i: int in _move.count:
					var out: Vector2 = Vector2.from_angle(turn + TAU * i / _move.count)
					var at: Vector2 = target.ground_position + out * _move.radius
					# Never over its own body.
					if at.distance_to(ground_position) > boss.body_radius + _move.hazard.wall.x * 0.5:
						hazards.add(_move.hazard, at, team, out.orthogonal())
			_rest(_move.hazard.attack.windup + _move.pause)
		BossMove.Kind.ERUPT:
			sprite.play(&"attack")
			_burst_in -= delta
			if _burst_in <= 0.0 and target != null:
				hazards.add(_move.hazard, target.ground_position, team)
				_bursts_left -= 1
				_burst_in = _move.gap
			if _bursts_left <= 0:
				_rest(_move.pause)


## The warned fan follows the hero until the aim locks, then the shots fly along it.
func _throw(delta: float) -> void:
	if _runner.in_windup() and not _runner.aim_is_locked() and target != null:
		var toward: Vector2 = (target.ground_position - ground_position).normalized()
		if toward != Vector2.ZERO:
			_runner.aim = toward
			facing = toward
	_runner.tick(delta * time_scale())
	if _runner.just_struck:
		EventBus.attack_struck.emit(self, _runner.data, _runner.aim)
		var half: float = deg_to_rad(_move.spread_degrees) * 0.5
		for i: int in _move.count:
			var turn: float = 0.0 if _move.count == 1 else lerpf(-half, half, float(i) / (_move.count - 1))
			# From outside its own body, which would stop them.
			var shot: Projectile = projectiles.fire(_move.shot, self, _runner.aim.rotated(turn), 1.0, 0.0,
					HitInfo.CRITICAL_MULTIPLIER, boss.body_radius + 0.3)
			shot.halt_after = _move.halt
			shot.hang_left = _move.hang
	if _runner.in_windup():
		_telegraph.display(_runner.data, _runner.aim, _runner.elapsed / _runner.data.windup)
	else:
		_telegraph.stop()
	sprite.show_frame(_runner.data.animation, _runner.frame())
	if _runner.is_done():
		_rest(_move.pause)


func _rest(time: float) -> void:
	_pause_left = time
	_enter(State.CHASE)


func _begin_phase() -> void:
	_phase_due = false
	phase += 1
	_next_move = 0
	_rest(PHASE_PAUSE)
	var now: BossPhase = boss.phases[phase]
	if now.armoured:
		for at: Vector2 in boss.node_at:
			nodes.append(summon.call(boss.node, ground_position + at) as Enemy)
		EventBus.notice.emit(tr(boss.armour_notice))
	for at: Vector2 in now.summon_at:
		_summoned.append(summon.call(now.summon, ground_position + at) as Enemy)


func _on_hurt(_hit: HitInfo) -> void:
	_push = Vector2.ZERO
	if phase + 1 < boss.phases.size() and health <= boss.phases[phase + 1].from_health * max_health:
		_phase_due = true


func _on_death() -> void:
	super()
	_body.set_deferred(&"disabled", true)
	# What it grew dies with it, and gives nothing.
	for grown: Variant in nodes + _summoned:
		if is_instance_valid(grown):
			(grown as Enemy).queue_free()
	if hazards != null:
		hazards.clear(team)
	if projectiles != null:
		projectiles.clear(team)
	GameState.hero.flags[boss.flag()] = true
	GameState.changed()


func _speak() -> void:
	_spoken = true
	# Screens stack, so what is shown first is read last.
	if boss.seal_name != "":
		EventBus.reading_requested.emit(boss.seal())
	if boss.death_words == "":
		return
	var words: FindData = FindData.new()
	words.kind = FindData.Kind.INSCRIPTION
	words.name_key = data.name_key
	words.text_key = boss.death_words
	EventBus.reading_requested.emit(words)
