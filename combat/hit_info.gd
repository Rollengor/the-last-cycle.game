class_name HitInfo
extends RefCounted
## The result of one hit, after the damage formula.

const VARIANCE: float = 0.1
const CRITICAL_MULTIPLIER: float = 1.75

var amount: int
var critical: bool
var direction: Vector2
var knockback: float
var staggers: bool
## A shield stopped part of it.
var blocked: bool


static func roll(attack: AttackData, hit_direction: Vector2, rng: RandomNumberGenerator,
		power: float = 1.0, critical_bonus: float = 0.0, critical_multiplier: float = CRITICAL_MULTIPLIER) -> HitInfo:
	var hit: HitInfo = HitInfo.new()
	hit.critical = rng.randf() < attack.critical_chance + critical_bonus
	var value: float = attack.damage * power * rng.randf_range(1.0 - VARIANCE, 1.0 + VARIANCE)
	if hit.critical:
		value *= critical_multiplier
	hit.amount = maxi(1, roundi(value))
	hit.direction = hit_direction
	hit.knockback = attack.knockback
	hit.staggers = attack.staggers
	return hit
