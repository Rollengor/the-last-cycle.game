class_name Player
extends Combatant
## The hero. Lasting progress lives in GameState.hero, and this turns it into play.

signal mana_changed(current: float, maximum: float)
## The nearest thing that can be interacted with changed.
signal focus_changed(target: Interactable)

enum State { MOVE, ATTACK, SKILL, BLOCK, HIT, INTERACT, DEAD, LEAP }

const SHEETS: String = "res://assets/topdown/hero/hero"
const HEAVY_HOLD: float = 0.25
const INTERACT_TIME: float = 0.3
## Seconds in the air over a gap, and how high the hero rises, in pixels.
const LEAP_TIME: float = 0.4
const LEAP_HEIGHT: float = 30.0
const BASE_RADIUS: float = 0.32
## Seconds a shield takes to come up, and the sparks of a blocked hit last.
const BLOCK_RAISE: float = 0.06
const BLOCK_SPARKS: float = 0.16

@export var basic_attack: AttackData = preload("res://data/attacks/hero_slash.tres")
@export var heavy_attack: AttackData = preload("res://data/attacks/hero_heavy.tres")
@export_group("Movement")
@export var run_speed: float = 4.4
@export_range(0.0, 1.0) var walk_threshold: float = 0.55
@export var attack_move_factor: float = 0.3
@export_group("Block")
## The sector a raised shield covers: ahead and both diagonals ahead, not the sides or the back.
@export_range(0.0, 360.0) var block_degrees: float = 135.0
## A tap still keeps the shield up this long.
@export var block_min_time: float = 0.2
@export_group("Vitals")
@export var hit_stun: float = 0.18
@export var hit_immunity: float = 0.5
@export var potion_cooldown: float = 1.0
@export_group("Aim assist")
@export var assist_degrees: float = 40.0
@export var assist_extra_reach: float = 0.6

var sheets: String = SHEETS
var intent: PlayerIntent = PlayerIntent.new()
var state: State = State.MOVE
var stats: Dictionary[StringName, float] = {}
var mana: float = 0.0
var max_mana: float = 0.0
var skill_cooldowns: Dictionary[StringName, float] = {}
## Active buffs and the seconds they still last.
var buffs: Dictionary[SkillData, float] = {}
var potion_cooldown_left: float = 0.0
var immunity_left: float = 0.0
var focus: Interactable
var projectiles: Projectiles
var _runner: AttackRunner = AttackRunner.new()
var _skill: SkillData
var _state_time: float = 0.0
var _sparks_left: float = 0.0
var _skill_done: bool = false
var _leap_from: Vector2
var _leap_to: Vector2


func _init() -> void:
	team = Team.PLAYER


func _ready() -> void:
	setup(sheets, 1.0, BASE_RADIUS)
	refresh_stats()
	health = max_health
	mana = max_mana
	add_child(DeviceInput.new(intent))
	EventBus.hero_changed.connect(refresh_stats)
	EventBus.leveled_up.connect(_on_leveled_up)
	EventBus.leap_requested.connect(leap)


## Recomputes everything that depends on level, attributes, equipment, skills and buffs.
func refresh_stats() -> void:
	var active: Array[SkillData] = []
	active.assign(buffs.keys())
	stats = Stats.compute(GameState.hero, active)
	max_health = stats[&"max_health"]
	max_mana = stats[&"max_mana"]
	damage_taken = 1.0 - stats[&"damage_reduction"]
	health = minf(health, max_health)
	mana = minf(mana, max_mana)
	health_changed.emit(health, max_health)
	mana_changed.emit(mana, max_mana)
	_dress()


## Shows what is worn on the hero.
func _dress() -> void:
	var hero_sprite: HeroSprite = sprite as HeroSprite
	if hero_sprite != null:
		hero_sprite.equip(_look(&"armor", "ranger"), _look(&"weapon", "steel"), _look(&"shield", "round"))


func _look(slot: StringName, bare: String) -> String:
	if not GameState.hero.equipment.has(slot):
		return bare
	var item: EquipmentData = Content.items[GameState.hero.equipment[slot]]
	return bare if item.look == "" else item.look


func can_be_hit() -> bool:
	return is_alive() and immunity_left <= 0.0


func receive_hit(hit: HitInfo) -> bool:
	if can_be_hit() and rng.randf() < stats[&"evasion"]:
		immunity_left = hit_immunity
		EventBus.notice.emit(tr("STAT_EVASION") + "!")
		return false
	if can_be_hit() and is_blocking(hit.direction):
		var passed: float = 1.0 - stats[&"block"]
		hit.blocked = true
		hit.amount = roundi(hit.amount * passed)
		hit.knockback *= passed
		hit.staggers = false
		_sparks_left = BLOCK_SPARKS
	return super(hit)


## True if the raised shield covers a hit travelling in this ground direction.
func is_blocking(direction: Vector2) -> bool:
	return state == State.BLOCK and direction != Vector2.ZERO and absf(facing.angle_to(-direction)) <= deg_to_rad(block_degrees * 0.5)


## The skill in a slot, or null.
func skill_in(slot: int) -> SkillData:
	var id: StringName = GameState.hero.slots[slot]
	return null if id == &"" else Content.skills[id]


func mana_cost(skill: SkillData) -> float:
	return skill.mana_cost * stats[&"mana_cost"]


func cooldown_share(skill: SkillData) -> float:
	return skill_cooldowns.get(skill.id, 0.0) / skill.cooldown


func _physics_process(delta: float) -> void:
	_state_time += delta
	immunity_left = maxf(0.0, immunity_left - delta)
	potion_cooldown_left = maxf(0.0, potion_cooldown_left - delta)
	_sparks_left = maxf(0.0, _sparks_left - delta)
	for id: StringName in skill_cooldowns:
		skill_cooldowns[id] = maxf(0.0, skill_cooldowns[id] - delta)
	_tick_buffs(delta)
	if state != State.DEAD:
		_set_mana(mana + stats[&"mana_regen"] * delta)
		if stats[&"health_regen"] > 0.0 and health < max_health:
			heal(stats[&"health_regen"] * delta)
		_try_potion(&"health_potion")
		_try_potion(&"mana_potion")
		_update_focus()
	match state:
		State.MOVE:
			_move(delta)
		State.ATTACK, State.SKILL:
			_act(delta)
		State.BLOCK:
			_block(delta)
		State.HIT:
			move_ground(Vector2.ZERO, delta)
			if _state_time >= hit_stun:
				_enter(State.MOVE)
		State.INTERACT:
			move_ground(Vector2.ZERO, delta)
			if _state_time >= INTERACT_TIME:
				_enter(State.MOVE)
		State.DEAD:
			move_ground(Vector2.ZERO, delta)
		State.LEAP:
			_fly()
	update_visuals(delta)
	intent.tick(delta)


func _enter(next: State) -> void:
	state = next
	_state_time = 0.0


func _move(delta: float) -> void:
	if _try_block() or _try_skill() or _try_attack() or _try_interact():
		return
	var stick: Vector2 = intent.move()
	if stick == Vector2.ZERO:
		sprite.play(&"idle")
		move_ground(Vector2.ZERO, delta)
		return
	facing = WorldSpace.stick_to_ground(stick)
	sprite.play(&"walk" if stick.length() < walk_threshold else &"run")
	move_ground(facing * run_speed * stats[&"move_speed"] * stick.length(), delta)


func _act(delta: float) -> void:
	if _runner.can_cancel() and _try_block():
		return
	_runner.tick(delta * stats[&"attack_speed"])
	if state == State.ATTACK:
		var power: float = stats[&"physical_power"]
		if _runner.data == heavy_attack:
			power *= stats[&"heavy_power"]
		strike(_runner, power, stats[&"crit_chance"], stats[&"crit_damage"])
	elif _runner.just_struck and not _skill_done:
		_skill_done = true
		_release_skill()
	sprite.show_frame(_runner.data.animation, _runner.frame())
	var stick: Vector2 = intent.move()
	var drift: Vector2 = Vector2.ZERO
	if stick != Vector2.ZERO:
		drift = WorldSpace.stick_to_ground(stick) * run_speed * stick.length() * attack_move_factor
	if _runner.active:
		drift += _runner.aim * _runner.data.lunge_speed
	move_ground(drift, delta)
	if _runner.is_done():
		_enter(State.MOVE)


## What a skill does at the moment its cast strikes.
func _release_skill() -> void:
	var rank: int = GameState.hero.skills.get(_skill.id, 1)
	var power: float = stats[_skill.power_stat()] * (1.0 + _skill.damage_per_rank * (rank - 1))
	match _skill.kind:
		SkillData.Kind.PROJECTILE:
			projectiles.fire(_skill, self, _runner.aim, power, stats[&"crit_chance"], stats[&"crit_damage"])
		SkillData.Kind.MELEE, SkillData.Kind.AREA:
			# A copy, because defeated targets leave the list while it is being read.
			for target: Combatant in opponents().duplicate():
				if not HitShape.touches(_skill.attack, ground_position, _runner.aim, target.ground_position, target.radius):
					continue
				var away: Vector2 = (target.ground_position - ground_position).normalized()
				target.receive_hit(HitInfo.roll(_skill.attack, away, rng, power, stats[&"crit_chance"], stats[&"crit_damage"]))
				if _skill.slow > 0.0 and target.is_alive():
					target.apply_slow(_skill.slow, _skill.slow_time)
			if _skill.kind == SkillData.Kind.AREA:
				var color: Color = Color(0.45, 0.75, 1.0) if _skill.slow > 0.0 else Color(0.7, 0.4, 1.0)
				EventBus.area_burst.emit(ground_position, _skill.attack.reach, color)
			else:
				EventBus.attack_struck.emit(self, _skill.attack, _runner.aim)
		SkillData.Kind.BUFF:
			buffs[_skill] = _skill.duration
			refresh_stats()
			EventBus.area_burst.emit(ground_position, 1.0, Color(0.9, 0.8, 0.4))
	EventBus.skill_cast.emit(self, _skill)


func _tick_buffs(delta: float) -> void:
	for skill: SkillData in buffs.keys():
		buffs[skill] -= delta
		if buffs[skill] <= 0.0:
			buffs.erase(skill)
			refresh_stats()


## The shield stays up while the button is held. The hero stands, but can turn it.
func _block(delta: float) -> void:
	if not intent.is_held(&"block") and _state_time >= block_min_time:
		_enter(State.MOVE)
		return
	# Only a fresh press strikes: an attack button still held must not drop the guard.
	if _try_skill() or (intent.wants(&"attack") and _try_attack()):
		return
	var stick: Vector2 = intent.move()
	if stick != Vector2.ZERO:
		facing = WorldSpace.stick_to_ground(stick)
	move_ground(Vector2.ZERO, delta)
	# Frames: raising, held, two of sparks.
	var frame: int = 0 if _state_time < BLOCK_RAISE else 1
	if _sparks_left > 0.0:
		frame = 2 if _sparks_left > BLOCK_SPARKS * 0.5 else 3
	sprite.show_frame(&"block", frame)


## Crosses a gap through the air, where nothing on the ground can stop or strike the hero.
func leap(to: Vector2) -> void:
	_leap_from = ground_position
	_leap_to = to
	facing = (to - ground_position).normalized()
	immunity_left = maxf(immunity_left, LEAP_TIME)
	sprite.play(&"run")
	_enter(State.LEAP)


func _fly() -> void:
	var share: float = minf(1.0, _state_time / LEAP_TIME)
	ground_position = _leap_from.lerp(_leap_to, share)
	sprite.position.y = -sin(share * PI) * LEAP_HEIGHT
	if share >= 1.0:
		sprite.position.y = 0.0
		_enter(State.MOVE)


## A press is a quick slash. Keeping it held turns the following swings into heavy ones.
func _try_attack() -> bool:
	var tapped: bool = intent.consume(&"attack")
	var held: bool = intent.held_time(&"attack") >= HEAVY_HOLD
	if not tapped and not held:
		return false
	var attack: AttackData = heavy_attack if held else basic_attack
	_start(attack, State.ATTACK, attack.reach + assist_extra_reach)
	return true


func _try_skill() -> bool:
	for slot: int in HeroState.SKILL_SLOTS:
		var action: StringName = &"skill%d" % (slot + 1)
		var skill: SkillData = skill_in(slot)
		if skill == null or skill_cooldowns.get(skill.id, 0.0) > 0.0 or mana < mana_cost(skill):
			continue
		if not intent.consume(action):
			continue
		_set_mana(mana - mana_cost(skill))
		skill_cooldowns[skill.id] = skill.cooldown
		_skill = skill
		_skill_done = false
		var reach: float = skill.travel if skill.kind == SkillData.Kind.PROJECTILE else skill.attack.reach
		_start(skill.attack, State.SKILL, reach)
		return true
	return false


func _start(attack: AttackData, next: State, assist_reach: float) -> void:
	var stick: Vector2 = intent.move()
	var aim: Vector2 = facing if stick == Vector2.ZERO else WorldSpace.stick_to_ground(stick)
	facing = HitShape.assist(ground_position, aim, opponents(), assist_reach, assist_degrees)
	_runner.start(attack, facing)
	_enter(next)


func _try_block() -> bool:
	if not GameState.hero.equipment.has(&"shield"):
		return false
	var pressed: bool = intent.consume(&"block")
	if not pressed and not intent.is_held(&"block"):
		return false
	var stick: Vector2 = intent.move()
	if stick != Vector2.ZERO:
		facing = WorldSpace.stick_to_ground(stick)
	_enter(State.BLOCK)
	return true


func _try_interact() -> bool:
	if focus == null or not intent.consume(&"interact"):
		return false
	var toward: Vector2 = WorldSpace.to_ground(focus.position) - ground_position
	if not toward.is_zero_approx():
		facing = toward.normalized()
	sprite.play(&"interact", true)
	_enter(State.INTERACT)
	focus.interact()
	return true


func _update_focus() -> void:
	var best: Interactable = null
	var best_distance: float = INF
	for node: Node in get_tree().get_nodes_in_group(Interactable.GROUP):
		var candidate: Interactable = node
		var distance: float = ground_position.distance_to(WorldSpace.to_ground(candidate.position))
		if candidate.can_interact() and distance <= candidate.reach and distance < best_distance:
			best = candidate
			best_distance = distance
	if best != focus:
		focus = best
		focus_changed.emit(focus)


func _try_potion(id: StringName) -> void:
	var item: ItemData = Content.items[id]
	var needed: bool = (item.heal > 0.0 and health < max_health) or (item.restore_mana > 0.0 and mana < max_mana)
	if potion_cooldown_left > 0.0 or not needed or GameState.hero.count(id) <= 0 or not intent.consume(id):
		return
	drink(id)


## Uses a consumable from the bag. Also called from the inventory screen.
func drink(id: StringName) -> bool:
	var item: ItemData = Content.items[id]
	if not is_alive() or not GameState.hero.remove(id, 1):
		return false
	potion_cooldown_left = potion_cooldown
	heal(item.heal * stats[&"potion_power"])
	_set_mana(mana + item.restore_mana * stats[&"potion_power"])
	EventBus.potion_used.emit(self)
	GameState.changed()
	return true


func _set_mana(value: float) -> void:
	var next: float = clampf(value, 0.0, max_mana)
	if next != mana:
		mana = next
		mana_changed.emit(mana, max_mana)


func _on_leveled_up(_level: int) -> void:
	if is_alive():
		refresh_stats()
		heal(max_health)
		_set_mana(max_mana)


func _on_hurt(hit: HitInfo) -> void:
	immunity_left = hit_immunity
	# A patch of bad ground hurts without stopping the hero.
	if not hit.staggers:
		return
	sprite.play(&"hit", true)
	_enter(State.HIT)


func _on_death() -> void:
	intent.clear()
	buffs.clear()
	focus = null
	focus_changed.emit(null)
	sprite.play(&"death", true)
	_enter(State.DEAD)
	GameState.request_save()
