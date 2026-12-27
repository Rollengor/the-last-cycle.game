class_name AttackRunner
extends RefCounted
## Advances one attack through wind-up, strike and recovery. Shared by the player and enemies.

const FRAMES_PER_PHASE: int = 2

var data: AttackData
var aim: Vector2
var elapsed: float = 0.0
## True on every tick that overlaps the strike.
var active: bool = false
## True only on the first of those ticks.
var just_struck: bool = false
var _struck: bool = false
var _already_hit: Array[Combatant] = []


func start(attack: AttackData, direction: Vector2) -> void:
	data = attack
	aim = direction
	elapsed = 0.0
	active = false
	just_struck = false
	_struck = false
	_already_hit.clear()


func tick(delta: float) -> void:
	var before: float = elapsed
	elapsed += delta
	active = elapsed > data.windup and before < data.windup + data.active
	just_struck = active and not _struck
	_struck = _struck or active


func is_done() -> bool:
	return elapsed >= data.total_time()


func in_windup() -> bool:
	return elapsed <= data.windup


func aim_is_locked() -> bool:
	return elapsed >= data.windup - data.aim_lock


func can_cancel() -> bool:
	return in_windup() or elapsed >= data.windup + data.active + data.cancel_after


## Targets touched on this tick for the first time in this attack.
func collect_hits(origin: Vector2, targets: Array[Combatant]) -> Array[Combatant]:
	var result: Array[Combatant] = []
	if not active:
		return result
	for target: Combatant in targets:
		if target in _already_hit or not target.can_be_hit():
			continue
		if HitShape.touches(data, origin, aim, target.ground_position, target.radius):
			_already_hit.append(target)
			result.append(target)
	return result


## Sheet frame: two for the wind-up, two for the strike, two for the recovery.
func frame() -> int:
	if elapsed < data.windup:
		return _phase_frame(0, elapsed, data.windup)
	if elapsed < data.windup + data.active:
		return _phase_frame(1, elapsed - data.windup, data.active)
	return _phase_frame(2, elapsed - data.windup - data.active, data.recovery)


func _phase_frame(phase: int, time: float, length: float) -> int:
	var step: int = int(time / maxf(length, 0.001) * FRAMES_PER_PHASE)
	return phase * FRAMES_PER_PHASE + clampi(step, 0, FRAMES_PER_PHASE - 1)
