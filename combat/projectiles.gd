class_name Projectiles
extends Node2D
## Owns, moves and recycles all projectiles.

var active: Array[Projectile] = []
var pool: NodePool


func _ready() -> void:
	y_sort_enabled = true
	pool = NodePool.new(self, func() -> Projectile: return Projectile.new(), 6)


func fire(skill: SkillData, caster: Combatant, aim: Vector2) -> void:
	var projectile: Projectile = pool.take()
	projectile.launch(skill, caster, aim)
	active.append(projectile)


func _physics_process(delta: float) -> void:
	for i: int in range(active.size() - 1, -1, -1):
		if active[i].advance(delta):
			pool.release(active[i])
			active.remove_at(i)
