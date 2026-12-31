class_name Projectiles
extends Node2D
## Owns, moves and recycles all projectiles.

var active: Array[Projectile] = []
var pool: NodePool


func _ready() -> void:
	y_sort_enabled = true
	pool = NodePool.new(self, func() -> Projectile: return Projectile.new(), 6)


func fire(skill: SkillData, caster: Combatant, aim: Vector2, power: float = 1.0, critical_bonus: float = 0.0,
		critical_multiplier: float = HitInfo.CRITICAL_MULTIPLIER, start: float = Projectile.START) -> Projectile:
	var projectile: Projectile = pool.take()
	projectile.launch(skill, caster, aim, start)
	projectile.power = power
	projectile.critical_bonus = critical_bonus
	projectile.critical_multiplier = critical_multiplier
	active.append(projectile)
	return projectile


## Removes every shot of one side.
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
