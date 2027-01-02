extends SceneTree
## For trying Aurex and the endings: godot --path . -s tools/play_aurex.gd
## Starts a level-15 hero in the Last Refuge, ready to take the last quest from Cyrus. It starts anew
## every time, so that both endings can be seen. Its own save, separate from yours, is
## continued if it exists.


func _init() -> void:
	run.call_deferred()


func run() -> void:
	var gs: Node = root.get_node(^"GameState")
	gs.save_path = "user://try_aurex.json"
	gs.new_game()
	gs.hero.level = 15
	gs.hero.skill_points = 15
	gs.hero.attribute_points = 28
	gs.hero.coins = 500
	gs.hero.equipment[&"weapon"] = &"ash_blade"
	gs.hero.equipment[&"shield"] = &"obsidian_shield"
	gs.hero.equipment[&"armor"] = &"drake_mail"
	gs.hero.add(&"health_potion", 8)
	gs.hero.zone = &"last_refuge"
	gs.hero.position = Vector2(28, 20)
	for flag: StringName in [&"defeated_ancient_root", &"defeated_scarecrow_king", &"defeated_ice_king", &"defeated_solar_colossus"]:
		gs.hero.flags[flag] = true
	for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end",
			&"three_verses", &"the_kings_song", &"a_town_that_does_not_age", &"what_the_ruins_remember",
			&"the_keeper_of_winter",
			&"the_day_that_stays", &"the_clockmakers_wheels", &"what_the_orrery_shows", &"the_unsetting_sun",
			&"the_one_who_stayed", &"what_was_given"]:
		gs.hero.quests[id] = {"done": true, "progress": {}}
	change_scene_to_file("res://world/zone.tscn")
