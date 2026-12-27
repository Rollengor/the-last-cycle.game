class_name PlayerIntent
extends RefCounted
## What the player wants to do, whichever device it came from.

const BUFFER: float = 0.15
const DEAD_ZONE: float = 0.12

var touch_move: Vector2 = Vector2.ZERO
var device_move: Vector2 = Vector2.ZERO
var _buffered: Dictionary[StringName, float] = {}
## Number of fingers or keys holding each action.
var _held: Dictionary[StringName, int] = {}
var _held_time: Dictionary[StringName, float] = {}


## Stick direction on screen, with a length from 0 to 1.
func move() -> Vector2:
	var value: Vector2 = touch_move if touch_move != Vector2.ZERO else device_move
	return Vector2.ZERO if value.length() < DEAD_ZONE else value.limit_length(1.0)


func press(action: StringName) -> void:
	_buffered[action] = BUFFER
	if _held.get(action, 0) == 0:
		_held_time[action] = 0.0
	_held[action] = _held.get(action, 0) + 1


func release(action: StringName) -> void:
	_held[action] = maxi(0, _held.get(action, 0) - 1)


func is_held(action: StringName) -> bool:
	return _held.get(action, 0) > 0


## Seconds the action has been held, or 0 if it is not.
func held_time(action: StringName) -> float:
	return _held_time.get(action, 0.0) if is_held(action) else 0.0


func wants(action: StringName) -> bool:
	return _buffered.get(action, 0.0) > 0.0


func consume(action: StringName) -> bool:
	var wanted: bool = wants(action)
	_buffered[action] = 0.0
	return wanted


func tick(delta: float) -> void:
	for action: StringName in _buffered:
		_buffered[action] = maxf(0.0, _buffered[action] - delta)
	for action: StringName in _held_time:
		_held_time[action] += delta


func clear() -> void:
	touch_move = Vector2.ZERO
	device_move = Vector2.ZERO
	_buffered.clear()
	_held.clear()
	_held_time.clear()
