extends TestCase
## The targets of docs/GAME_DESIGN.md that can be worked out from the data.

const SPRINGLANDS: Array[StringName] = [&"willowbrook", &"old_forest", &"root_lair"]
const CRIMSONLANDS: Array[StringName] = [&"crimson_ford", &"crimson_fields", &"scarecrow_field"]
const SILVERLANDS: Array[StringName] = [&"frosthaven", &"frozen_lake", &"ice_ring"]
const EMERALDLANDS: Array[StringName] = [&"sunhaven", &"sun_gardens", &"sun_court"]
const ASHLANDS: Array[StringName] = [&"last_refuge", &"ash_wastes", &"aurex_hall"]


## Experience from every quest, each boss and one clearing of each zone.
func _everything(zones: Array[StringName]) -> int:
	var total: int = 0
	var people: String = ""
	for id: StringName in zones:
		for row: String in Content.zones[id].layout:
			for tile: String in row:
				people += tile if Zone.NPCS.has(tile) else ""
				if Zone.ENEMIES.has(tile):
					total += Content.enemies[Zone.ENEMIES[tile]].experience
	for quest: QuestData in Content.quests.values():
		for letter: String in Zone.NPCS:
			if Zone.NPCS[letter] == quest.giver and people.contains(letter):
				total += quest.experience
	return total


func _level_with(experience: int) -> int:
	var hero: HeroState = HeroState.new()
	Progression.add_experience(hero, experience)
	return hero.level


func test_levels_by_the_end_of_each_region() -> void:
	new_hero()
	var spring: int = _level_with(_everything(SPRINGLANDS))
	check(spring == 4 or spring == 5, "Springlands ends at level %d" % spring)
	var both: int = _level_with(_everything(SPRINGLANDS) + _everything(CRIMSONLANDS))
	check(both == 7 or both == 8, "with everything, Crimsonlands ends at level %d" % both)
	var three: int = _level_with(_everything(SPRINGLANDS) + _everything(CRIMSONLANDS) + _everything(SILVERLANDS))
	check(three == 10 or three == 11, "with everything, the Silverlands end at level %d" % three)
	var four: int = _level_with(_everything(SPRINGLANDS) + _everything(CRIMSONLANDS) + _everything(SILVERLANDS)
			+ _everything(EMERALDLANDS))
	check(four == 13 or four == 14, "with everything, Emeraldlands ends at level %d" % four)
	var five: int = _level_with(_everything(SPRINGLANDS) + _everything(CRIMSONLANDS) + _everything(SILVERLANDS)
			+ _everything(EMERALDLANDS) + _everything(ASHLANDS))
	check(five == Content.progression.max_level, "with everything, the game ends at level %d" % five)
	await close()


## A hero with an ordinary sword of the region against its common enemies.
func test_common_enemies_of_the_ford_fall_quickly() -> void:
	var slash: AttackData = load("res://data/attacks/hero_slash.tres")
	var power: float = 1.0 + (Content.items[&"ford_sword"] as EquipmentData).modifiers[&"physical_power"]
	for id: StringName in [&"field_crow", &"strawman", &"pumpkin_hopper", &"reaper"]:
		var hits: int = ceili(Content.enemies[id].max_health / (slash.damage * power))
		check(hits >= 3 and hits <= 6, "%s takes %d hits" % [id, hits])


## A hero who arrives at level 13 with what Emeraldlands gave.
func test_the_enemies_of_the_ashlands_are_a_match() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 13
	hero.attributes[&"strength"] = 12
	hero.attributes[&"vitality"] = 12
	hero.equipment = {&"weapon": &"sun_blade", &"armor": &"lion_mail", &"shield": &"sun_shield"}
	var stats: Dictionary[StringName, float] = Stats.compute(hero)
	var slash: AttackData = load("res://data/attacks/hero_slash.tres")
	for id: StringName in [&"ash_hound", &"ember_spirit", &"cinder_husk", &"obsidian_guard"]:
		var enemy: EnemyData = Content.enemies[id]
		var hits: int = ceili(enemy.max_health / (slash.damage * stats[&"physical_power"]))
		check(hits >= 3 and hits <= 5, "%s takes %d hits" % [id, hits])
		var blow: float = enemy.attack.damage if enemy.shot == null else enemy.shot.attack.damage
		var survived: float = stats[&"max_health"] / (blow * (1.0 - stats[&"damage_reduction"]))
		check(survived >= 6.0 and survived <= 10.0, "%s: the hero stands %.1f of its blows" % [id, survived])
	await close()


## A hero who arrives at level 8 with what the Ford gave.
func test_the_enemies_of_the_silverlands_are_a_match() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 8
	hero.attributes[&"strength"] = 7
	hero.attributes[&"vitality"] = 7
	hero.equipment = {&"weapon": &"ford_sword", &"armor": &"leather_armor", &"shield": &"iron_shield"}
	var stats: Dictionary[StringName, float] = Stats.compute(hero)
	var slash: AttackData = load("res://data/attacks/hero_slash.tres")
	for id: StringName in [&"frost_wolf", &"snow_spirit", &"frozen_knight"]:
		var enemy: EnemyData = Content.enemies[id]
		var hits: int = ceili(enemy.max_health / (slash.damage * stats[&"physical_power"]))
		check(hits >= 3 and hits <= 5, "%s takes %d hits" % [id, hits])
		var blow: float = enemy.attack.damage if enemy.shot == null else enemy.shot.attack.damage
		var survived: float = stats[&"max_health"] / (blow * (1.0 - stats[&"damage_reduction"]))
		check(survived >= 6.0 and survived <= 10.0, "%s: the hero stands %.1f of its blows" % [id, survived])
	await close()


## A hero who arrives at level 11 with what the Silverlands gave.
func test_the_enemies_of_emeraldlands_are_a_match() -> void:
	new_hero()
	var hero: HeroState = GameState.hero
	hero.level = 11
	hero.attributes[&"strength"] = 10
	hero.attributes[&"vitality"] = 10
	hero.equipment = {&"weapon": &"frost_blade", &"armor": &"pelt_coat", &"shield": &"frost_shield"}
	var stats: Dictionary[StringName, float] = Stats.compute(hero)
	var slash: AttackData = load("res://data/attacks/hero_slash.tres")
	for id: StringName in [&"sand_panther", &"sunflower", &"bronze_scarab", &"light_bearer"]:
		var enemy: EnemyData = Content.enemies[id]
		var hits: int = ceili(enemy.max_health / (slash.damage * stats[&"physical_power"]))
		check(hits >= 3 and hits <= 5, "%s takes %d hits" % [id, hits])
		var survived: float = stats[&"max_health"] / (enemy.attack.damage * (1.0 - stats[&"damage_reduction"]))
		check(survived >= 6.0 and survived <= 10.0, "%s: the hero stands %.1f of its blows" % [id, survived])
	await close()
