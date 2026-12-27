class_name TestCase
extends RefCounted
## Base for tests. Every method starting with test_ runs on its own.

var tree: SceneTree
var checks: int = 0
var failures: PackedStringArray = PackedStringArray()
var _world: Prototype


func check(condition: bool, message: String) -> void:
	checks += 1
	if not condition:
		failures.append(message)


func check_near(actual: float, expected: float, tolerance: float, message: String) -> void:
	check(absf(actual - expected) <= tolerance, "%s: expected %s, got %s" % [message, expected, actual])


func steps(count: int) -> void:
	for i: int in count:
		await tree.physics_frame


## Waits until the condition holds. Returns false if it does not within the given number of ticks.
func until(condition: Callable, limit: int) -> bool:
	for i: int in limit:
		if condition.call():
			return true
		await tree.physics_frame
	return condition.call()


## A test map without wolves.
func open_world() -> Prototype:
	_world = Prototype.new()
	_world.spawns_wolves = false
	tree.root.add_child(_world)
	await steps(3)
	return _world


func close() -> void:
	if _world != null:
		_world.queue_free()
		_world = null
		await tree.process_frame
		await tree.process_frame
