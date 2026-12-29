class_name HitShape
## Geometry checks in ground space. `aim` must be a unit vector.


static func touches(attack: AttackData, origin: Vector2, aim: Vector2, target: Vector2, target_radius: float) -> bool:
	var offset: Vector2 = target - origin
	var distance: float = offset.length()
	match attack.shape:
		AttackData.Shape.CIRCLE:
			return distance <= attack.reach + target_radius
		AttackData.Shape.LINE:
			var along: float = clampf(offset.dot(aim), 0.0, attack.reach)
			return offset.distance_to(aim * along) <= attack.width * 0.5 + target_radius
		_:
			if distance > attack.reach + target_radius:
				return false
			if distance <= target_radius:
				return true
			var margin: float = asin(clampf(target_radius / distance, 0.0, 1.0))
			return absf(aim.angle_to(offset)) <= deg_to_rad(attack.arc_degrees) * 0.5 + margin


## Bends the aim toward the best target that is already near it. Returns `aim` unchanged if none is.
static func assist(origin: Vector2, aim: Vector2, targets: Array[Combatant], reach: float, max_degrees: float) -> Vector2:
	var best: Vector2 = aim
	var best_score: float = INF
	for target: Combatant in targets:
		if not target.can_be_hit():
			continue
		var offset: Vector2 = target.ground_position - origin
		var angle: float = absf(aim.angle_to(offset))
		if offset.length() > reach + target.radius or angle > deg_to_rad(max_degrees) or offset.is_zero_approx():
			continue
		var score: float = offset.length() + angle * 2.0
		if score < best_score:
			best_score = score
			best = offset.normalized()
	return best
