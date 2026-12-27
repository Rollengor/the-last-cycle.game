extends TestCase
## Rules that need no running world.

const SLASH: AttackData = preload("res://data/attacks/hero_slash.tres")


func test_iso_round_trip() -> void:
	for point: Vector2 in [Vector2.ZERO, Vector2(3.0, 7.5), Vector2(-4.0, 2.0)]:
		check(Iso.to_ground(Iso.to_screen(point)).is_equal_approx(point), "round trip of %s" % point)


func test_direction_rows() -> void:
	var sticks: Array[Vector2] = [
		Vector2(1, 0), Vector2(2, 1), Vector2(0, 1), Vector2(-2, 1),
		Vector2(-1, 0), Vector2(-2, -1), Vector2(0, -1), Vector2(2, -1),
	]
	for row: int in 8:
		var got: int = Iso.direction_row(Iso.stick_to_ground(sticks[row]))
		check(got == row, "stick %s should be row %d, got %d" % [sticks[row], row, got])


func test_arc_reaches_equally_in_all_directions() -> void:
	for i: int in 16:
		var aim: Vector2 = Vector2.from_angle(TAU * i / 16.0)
		var edge: float = SLASH.reach + 0.3
		check(HitShape.touches(SLASH, Vector2.ZERO, aim, aim * (edge - 0.02), 0.3), "inside reach, direction %d" % i)
		check(not HitShape.touches(SLASH, Vector2.ZERO, aim, aim * (edge + 0.02), 0.3), "outside reach, direction %d" % i)
		check(not HitShape.touches(SLASH, Vector2.ZERO, aim, -aim, 0.3), "behind, direction %d" % i)


func test_line_shape() -> void:
	var line: AttackData = AttackData.new()
	line.shape = AttackData.Shape.LINE
	line.reach = 4.0
	line.width = 1.0
	check(HitShape.touches(line, Vector2.ZERO, Vector2.RIGHT, Vector2(3.0, 0.7), 0.3), "beside the line, touching")
	check(not HitShape.touches(line, Vector2.ZERO, Vector2.RIGHT, Vector2(3.0, 0.9), 0.3), "beside the line, clear")
	check(not HitShape.touches(line, Vector2.ZERO, Vector2.RIGHT, Vector2(-1.0, 0.0), 0.3), "behind the line")


func test_strike_happens_even_if_shorter_than_a_tick() -> void:
	var attack: AttackData = AttackData.new()
	attack.windup = 0.02
	attack.active = 0.001
	var runner: AttackRunner = AttackRunner.new()
	runner.start(attack, Vector2.RIGHT)
	var strikes: int = 0
	while not runner.is_done():
		runner.tick(1.0 / 60.0)
		strikes += 1 if runner.just_struck else 0
	check(strikes == 1, "expected one strike, got %d" % strikes)


func test_damage_stays_in_range() -> void:
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 1
	var criticals: int = 0
	for i: int in 2000:
		var hit: HitInfo = HitInfo.roll(SLASH, Vector2.RIGHT, rng)
		var factor: float = HitInfo.CRITICAL_MULTIPLIER if hit.critical else 1.0
		criticals += 1 if hit.critical else 0
		if absf(hit.amount - SLASH.damage * factor) > SLASH.damage * factor * HitInfo.VARIANCE + 0.51:
			check(false, "damage out of range: %d" % hit.amount)
	check_near(criticals / 2000.0, SLASH.critical_chance, 0.03, "critical share")


func test_loot_odds() -> void:
	var table: LootTable = load("res://data/loot/corrupted_wolf.tres")
	var rng: RandomNumberGenerator = RandomNumberGenerator.new()
	rng.seed = 2
	var seen: Dictionary[StringName, int] = {}
	for i: int in 4000:
		var drops: Dictionary[ItemData, int] = table.roll(rng)
		for item: ItemData in drops:
			seen[item.id] = seen.get(item.id, 0) + 1
	for entry: LootEntry in table.entries:
		check_near(seen.get(entry.item.id, 0) / 4000.0, entry.chance, 0.03, String(entry.item.id))


func test_input_buffer_expires() -> void:
	var intent: PlayerIntent = PlayerIntent.new()
	intent.press(&"dodge")
	intent.tick(PlayerIntent.BUFFER * 0.5)
	check(intent.wants(&"dodge"), "still buffered halfway")
	intent.tick(PlayerIntent.BUFFER)
	check(not intent.wants(&"dodge"), "expired")
	check(intent.is_held(&"dodge"), "still held until released")
