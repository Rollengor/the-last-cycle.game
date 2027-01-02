class_name Feedback
extends Node2D
## Damage numbers, sparks, slash trails and bursts. Only reacts to events.

const NUMBER_TIME: float = 0.7
const TRAIL_TIME: float = 0.16
const BURST_TIME: float = 0.35


class Trail extends Node2D:
	var attack: AttackData
	var aim: Vector2
	var age: float = 0.0

	func _draw() -> void:
		var fade: float = 1.0 - age / TRAIL_TIME
		if attack.shape == AttackData.Shape.LINE:
			var end: Vector2 = WorldSpace.to_screen(aim * attack.reach)
			var width: float = attack.width * WorldSpace.to_screen(Vector2.RIGHT).length() * fade
			draw_line(Vector2.ZERO, end, Color(attack.flash, 0.8 * fade), width)
			draw_line(Vector2.ZERO, end, Color(1.0, 1.0, 0.95, fade), width * 0.35)
			return
		var half: float = deg_to_rad(attack.arc_degrees) * 0.5
		var points: PackedVector2Array = PackedVector2Array()
		for i: int in 13:
			points.append(WorldSpace.to_screen(aim.rotated(lerpf(-half, half, i / 12.0)) * attack.reach))
		for i: int in 13:
			var thickness: float = sin(PI * (12 - i) / 12.0) * 0.45 * fade + 0.02
			points.append(WorldSpace.to_screen(aim.rotated(lerpf(half, -half, i / 12.0)) * (attack.reach - thickness)))
		draw_colored_polygon(points, Color(1.0, 0.97, 0.85, 0.75 * fade))


class Burst extends Node2D:
	var color: Color = Color(1.0, 0.5, 0.15)
	var radius: float = 1.0
	var age: float = 0.0

	func _draw() -> void:
		var progress: float = age / BURST_TIME
		var size: float = radius * (0.45 + 0.55 * sqrt(progress))
		draw_colored_polygon(WorldSpace.circle_polygon(size, 24), Color(color, 0.5 * (1.0 - progress)))
		draw_colored_polygon(WorldSpace.circle_polygon(size * 0.6, 24), Color(color.lightened(0.55), 0.7 * (1.0 - progress)))


var _numbers: NodePool
var _sparks: NodePool
var _trails: NodePool
var _bursts: NodePool
var _live_numbers: Array[Label] = []
var _live_sparks: Array[CPUParticles2D] = []
var _live_trails: Array[Trail] = []
var _live_bursts: Array[Burst] = []


func _ready() -> void:
	z_index = 2
	physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	_numbers = NodePool.new(self, _new_number, 16)
	_sparks = NodePool.new(self, _new_sparks, 10)
	_trails = NodePool.new(self, func() -> Trail: return Trail.new(), 4)
	_bursts = NodePool.new(self, func() -> Burst: return Burst.new(), 4)
	EventBus.hit_landed.connect(_on_hit_landed)
	EventBus.attack_struck.connect(_on_attack_struck)
	EventBus.projectile_burst.connect(_show_burst.bind(Color(1.0, 0.5, 0.15)))
	EventBus.area_burst.connect(_show_burst)


func _process(delta: float) -> void:
	for i: int in range(_live_numbers.size() - 1, -1, -1):
		var label: Label = _live_numbers[i]
		label.position.y -= 55.0 * delta
		label.modulate.a -= delta / NUMBER_TIME
		if label.modulate.a <= 0.0:
			_numbers.release(label)
			_live_numbers.remove_at(i)
	for i: int in range(_live_sparks.size() - 1, -1, -1):
		if not _live_sparks[i].emitting:
			_sparks.release(_live_sparks[i])
			_live_sparks.remove_at(i)
	for i: int in range(_live_trails.size() - 1, -1, -1):
		_live_trails[i].age += delta
		_live_trails[i].queue_redraw()
		if _live_trails[i].age >= TRAIL_TIME:
			_trails.release(_live_trails[i])
			_live_trails.remove_at(i)
	for i: int in range(_live_bursts.size() - 1, -1, -1):
		_live_bursts[i].age += delta
		_live_bursts[i].queue_redraw()
		if _live_bursts[i].age >= BURST_TIME:
			_bursts.release(_live_bursts[i])
			_live_bursts.remove_at(i)


func _on_hit_landed(target: Combatant, hit: HitInfo) -> void:
	var label: Label = _numbers.take()
	label.text = str(hit.amount)
	label.modulate = Color("ffd35c") if hit.critical else Color.WHITE
	if target.team == Combatant.Team.PLAYER:
		label.modulate = Color("9fc4ff") if hit.blocked else Color("ff7a66")
	label.scale = Vector2.ONE * (1.35 if hit.critical else 1.0)
	label.position = target.position + Vector2(randf_range(-22.0, 10.0), -52.0)
	_live_numbers.append(label)
	var sparks: CPUParticles2D = _sparks.take()
	sparks.position = target.position
	sparks.direction = WorldSpace.to_screen(hit.direction).normalized()
	sparks.restart()
	_live_sparks.append(sparks)


func _on_attack_struck(attacker: Combatant, attack: AttackData, aim: Vector2) -> void:
	# The hero's own sheet has the trail of the sword.
	if attacker is Player:
		return
	if attack.shape == AttackData.Shape.CIRCLE and attack.flash.a > 0.0:
		_show_burst(attacker.ground_position, attack.reach, attack.flash)
	if attack.shape == AttackData.Shape.CIRCLE or (attack.shape == AttackData.Shape.LINE and attack.flash.a <= 0.0):
		return
	var trail: Trail = _trails.take()
	trail.position = attacker.position
	trail.attack = attack
	trail.aim = aim
	trail.age = 0.0
	trail.queue_redraw()
	_live_trails.append(trail)


func _show_burst(at: Vector2, radius: float, color: Color) -> void:
	var burst: Burst = _bursts.take()
	burst.color = color
	burst.position = WorldSpace.to_screen(at)
	burst.radius = radius
	burst.age = 0.0
	burst.queue_redraw()
	_live_bursts.append(burst)


func _new_number() -> Label:
	var label: Label = Label.new()
	label.add_theme_font_size_override(&"font_size", 26)
	label.scale = Vector2.ONE * FollowCamera.TEXT_SCALE
	label.add_theme_constant_override(&"outline_size", 8)
	label.add_theme_color_override(&"font_outline_color", Color(0.08, 0.05, 0.04))
	return label


func _new_sparks() -> CPUParticles2D:
	var sparks: CPUParticles2D = CPUParticles2D.new()
	sparks.one_shot = true
	sparks.emitting = false
	sparks.amount = 10
	sparks.lifetime = 0.3
	sparks.explosiveness = 1.0
	sparks.spread = 45.0
	sparks.gravity = Vector2(0.0, 300.0)
	sparks.initial_velocity_min = 90.0
	sparks.initial_velocity_max = 220.0
	sparks.scale_amount_min = 2.0
	sparks.scale_amount_max = 5.0
	sparks.color = Color(1.0, 0.85, 0.55)
	return sparks
