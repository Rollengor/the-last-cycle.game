extends TestCase
## The targets of docs/GAME_DESIGN.md that can be worked out from the data.

const SPRINGLANDS: Array[StringName] = [&"willowbrook", &"old_forest", &"root_lair"]
const CRIMSONLANDS: Array[StringName] = [&"crimson_ford", &"crimson_fields", &"scarecrow_field"]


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
	await close()


## A hero with an ordinary sword of the region against its common enemies.
func test_common_enemies_of_the_ford_fall_quickly() -> void:
	var slash: AttackData = load("res://data/attacks/hero_slash.tres")
	var power: float = 1.0 + (Content.items[&"ford_sword"] as EquipmentData).modifiers[&"physical_power"]
	for id: StringName in [&"field_crow", &"strawman", &"pumpkin_hopper", &"reaper"]:
		var hits: int = ceili(Content.enemies[id].max_health / (slash.damage * power))
		check(hits >= 3 and hits <= 6, "%s takes %d hits" % [id, hits])
