class_name Hazards
extends Node2D
## Owns, ages and recycles all patches of dangerous ground.

var active: Array[Hazard] = []
var pool: NodePool


func _ready() -> void:
	pool = NodePool.new(self, func() -> Hazard: return Hazard.new(), 24)


func add(data: HazardData, ground: Vector2, team: Combatant.Team, along: Vector2 = Vector2.RIGHT) -> void:
	var hazard: Hazard = pool.take()
	hazard.place(data, ground, team, along)
	active.append(hazard)


## Removes every patch of one side.
func clear(team: Combatant.Team) -> void:
	for i: int in range(active.size() - 1, -1, -1):
		if active[i].team == team:
			pool.release(active[i])
			active.remove_at(i)


func _physics_process(delta: float) -> void:
	for i: int in range(active.size() - 1, -1, -1):
		if active[i].advance(delta):
			pool.release(active[i])
			active.remove_at(i)
