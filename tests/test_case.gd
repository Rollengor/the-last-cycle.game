class_name TestCase
extends RefCounted
## Base for tests. Every method starting with test_ runs on its own.

var tree: SceneTree
var checks: int = 0
var failures: PackedStringArray = PackedStringArray()
var _world: Zone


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


## A zone without enemies, and a new hero who already knows Fireball unless told otherwise.
func open_world(with_fireball: bool = true, zone: StringName = &"test_valley") -> Zone:
	new_hero(with_fireball)
	GameState.hero.zone = zone
	# The navigation map otherwise updates on another thread, which fast headless frames can outrun.
	NavigationServer2D.map_set_use_async_iterations(tree.root.get_world_2d().navigation_map, false)
	_world = Zone.new()
	_world.spawns_enemies = false
	tree.root.add_child(_world)
	await steps(3)
	return _world


func new_hero(with_fireball: bool = false) -> void:
	GameState.autosave = false
	GameState.save_path = "user://test_save_%d.json" % OS.get_process_id()
	GameState.new_game()
	if with_fireball:
		Progression.learn(GameState.hero, &"fireball")


func close() -> void:
	tree.paused = false
	SaveService.erase(GameState.save_path)
	if _world != null:
		_world.queue_free()
		_world = null
		await tree.process_frame
		await tree.process_frame
