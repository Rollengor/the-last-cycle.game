class_name Hazards
extends Node2D
## Owns, ages and recycles all patches of dangerous ground.

var active: Array[Hazard] = []
var pool: NodePool


func _ready() -> void:
	pool = NodePool.new(self, func() -> Hazard: return Hazard.new(), 4)


func add(data: HazardData, ground: Vector2, team: Combatant.Team) -> void:
	var hazard: Hazard = pool.take()
	hazard.place(data, ground, team)
	active.append(hazard)


func _physics_process(delta: float) -> void:
	for i: int in range(active.size() - 1, -1, -1):
		if active[i].advance(delta):
			pool.release(active[i])
			active.remove_at(i)
