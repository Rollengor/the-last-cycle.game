class_name Player
extends Combatant

signal mana_changed(current: float, maximum: float)
signal potions_changed(count: int)

enum State { MOVE, ATTACK, SKILL, DODGE, HIT, DEAD }

const SHEETS: String = "res://assets/placeholders/hero/hero"

@export var basic_attack: AttackData = preload("res://data/attacks/hero_slash.tres")
@export var skill: SkillData = preload("res://data/skills/fireball.tres")
@export_group("Movement")
@export var run_speed: float = 4.4
@export_range(0.0, 1.0) var walk_threshold: float = 0.55
@export var attack_move_factor: float = 0.3
@export_group("Dodge")
@export var dodge_speed: float = 9.0
@export var dodge_time: float = 0.3
@export var dodge_immunity: float = 0.24
@export var dodge_cooldown: float = 0.35
@export_group("Vitals")
@export var start_health: float = 100.0
@export var max_mana: float = 50.0
@export var mana_regeneration: float = 4.0
@export var hit_stun: float = 0.18
@export var hit_immunity: float = 0.5
@export var potion_heal: float = 40.0
@export var potion_cooldown: float = 1.0
@export_group("Aim assist")
@export var assist_degrees: float = 40.0
@export var assist_extra_reach: float = 0.6

var intent: PlayerIntent = PlayerIntent.new()
var state: State = State.MOVE
var mana: float = 50.0
var potions: int = 3
var items: Dictionary[StringName, int] = {}
var skill_cooldown_left: float = 0.0
var potion_cooldown_left: float = 0.0
var immunity_left: float = 0.0
var projectiles: Projectiles
var _runner: AttackRunner = AttackRunner.new()
var _state_time: float = 0.0
var _dodge_cooldown_left: float = 0.0
var _dodge_direction: Vector2
var _skill_fired: bool = false


func _init() -> void:
	team = Team.PLAYER


func _ready() -> void:
	setup(SHEETS, start_health, 0.32)
	mana = max_mana
	add_child(DeviceInput.new(intent))


func can_be_hit() -> bool:
	return is_alive() and immunity_left <= 0.0


func _physics_process(delta: float) -> void:
	_state_time += delta
	immunity_left = maxf(0.0, immunity_left - delta)
	skill_cooldown_left = maxf(0.0, skill_cooldown_left - delta)
	potion_cooldown_left = maxf(0.0, potion_cooldown_left - delta)
	_dodge_cooldown_left = maxf(0.0, _dodge_cooldown_left - delta)
	if state != State.DEAD:
		_set_mana(mana + mana_regeneration * delta)
		_try_potion()
	match state:
		State.MOVE:
			_move(delta)
		State.ATTACK, State.SKILL:
			_act(delta)
		State.DODGE:
			_dodge(delta)
		State.HIT:
			move_ground(Vector2.ZERO, delta)
			if _state_time >= hit_stun:
				_enter(State.MOVE)
		State.DEAD:
			move_ground(Vector2.ZERO, delta)
	update_visuals(delta)
	intent.tick(delta)


func gain(item: ItemData, count: int) -> void:
	if item.is_potion:
		potions += count
		potions_changed.emit(potions)
	else:
		items[item.id] = items.get(item.id, 0) + count
	EventBus.item_gained.emit(item, count)


func _enter(next: State) -> void:
	state = next
	_state_time = 0.0


func _move(delta: float) -> void:
	if _try_dodge() or _try_skill() or _try_attack():
		return
	var stick: Vector2 = intent.move()
	if stick == Vector2.ZERO:
		sprite.play(&"idle")
		move_ground(Vector2.ZERO, delta)
		return
	facing = Iso.stick_to_ground(stick)
	sprite.play(&"walk" if stick.length() < walk_threshold else &"run")
	move_ground(facing * run_speed * stick.length(), delta)


func _act(delta: float) -> void:
	if _runner.can_cancel() and _try_dodge():
		return
	_runner.tick(delta)
	if state == State.ATTACK:
		strike(_runner)
	elif _runner.just_struck and not _skill_fired:
		_skill_fired = true
		projectiles.fire(skill, self, _runner.aim)
		EventBus.skill_cast.emit(self, skill)
	sprite.show_frame(_runner.data.animation, _runner.frame())
	var stick: Vector2 = intent.move()
	var drift: Vector2 = Vector2.ZERO
	if stick != Vector2.ZERO:
		drift = Iso.stick_to_ground(stick) * run_speed * stick.length() * attack_move_factor
	if _runner.active:
		drift += _runner.aim * _runner.data.lunge_speed
	move_ground(drift, delta)
	if _runner.is_done():
		_enter(State.MOVE)


func _dodge(delta: float) -> void:
	move_ground(_dodge_direction * dodge_speed, delta)
	if _state_time >= dodge_time:
		_dodge_cooldown_left = dodge_cooldown
		_enter(State.MOVE)


func _try_attack() -> bool:
	if not intent.consume(&"attack") and not intent.is_held(&"attack"):
		return false
	_start(basic_attack, State.ATTACK, basic_attack.reach + assist_extra_reach)
	return true


func _try_skill() -> bool:
	if skill_cooldown_left > 0.0 or mana < skill.mana_cost or not intent.consume(&"skill"):
		return false
	_set_mana(mana - skill.mana_cost)
	skill_cooldown_left = skill.cooldown
	_skill_fired = false
	_start(skill.attack, State.SKILL, skill.travel)
	return true


func _start(attack: AttackData, next: State, assist_reach: float) -> void:
	var stick: Vector2 = intent.move()
	var aim: Vector2 = facing if stick == Vector2.ZERO else Iso.stick_to_ground(stick)
	facing = HitShape.assist(ground_position, aim, opponents(), assist_reach, assist_degrees)
	_runner.start(attack, facing)
	_enter(next)


func _try_dodge() -> bool:
	if _dodge_cooldown_left > 0.0 or not intent.consume(&"dodge"):
		return false
	var stick: Vector2 = intent.move()
	_dodge_direction = facing if stick == Vector2.ZERO else Iso.stick_to_ground(stick)
	facing = _dodge_direction
	immunity_left = maxf(immunity_left, dodge_immunity)
	_push = Vector2.ZERO
	sprite.play(&"dodge", true)
	_enter(State.DODGE)
	return true


func _try_potion() -> void:
	if potions <= 0 or potion_cooldown_left > 0.0 or health >= max_health:
		return
	if not intent.consume(&"potion"):
		return
	potions -= 1
	potion_cooldown_left = potion_cooldown
	heal(potion_heal)
	potions_changed.emit(potions)
	EventBus.potion_used.emit(self)


func _set_mana(value: float) -> void:
	var next: float = clampf(value, 0.0, max_mana)
	if next != mana:
		mana = next
		mana_changed.emit(mana, max_mana)


func _on_hurt(_hit: HitInfo) -> void:
	immunity_left = hit_immunity
	sprite.play(&"hit", true)
	_enter(State.HIT)


func _on_death() -> void:
	intent.clear()
	sprite.play(&"death", true)
	_enter(State.DEAD)
