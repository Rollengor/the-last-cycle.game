extends SceneTree
## For trying the Ashlands: godot --path . -s tools/play_region5.gd
## Starts a level-13 hero in Sunhaven, by the road south. Its own save, separate from yours, is
## continued if it exists.


func _init() -> void:
	run.call_deferred()


func run() -> void:
	var gs: Node = root.get_node(^"GameState")
	gs.save_path = "user://try_region5.json"
	if not gs.load_game():
		gs.new_game()
		gs.hero.level = 13
		gs.hero.skill_points = 13
		gs.hero.attribute_points = 24
		gs.hero.coins = 500
		gs.hero.equipment[&"weapon"] = &"sun_blade"
		gs.hero.equipment[&"shield"] = &"sun_shield"
		gs.hero.equipment[&"armor"] = &"lion_mail"
		gs.hero.add(&"health_potion", 8)
		gs.hero.zone = &"sunhaven"
		gs.hero.position = Vector2(28, 27.5)
		for flag: StringName in [&"defeated_ancient_root", &"defeated_scarecrow_king", &"defeated_ice_king", &"defeated_solar_colossus"]:
			gs.hero.flags[flag] = true
		for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end",
				&"three_verses", &"the_kings_song", &"a_town_that_does_not_age", &"what_the_ruins_remember",
				&"the_keeper_of_winter",
				&"the_day_that_stays", &"the_clockmakers_wheels", &"what_the_orrery_shows", &"the_unsetting_sun"]:
			gs.hero.quests[id] = {"done": true, "progress": {}}
	change_scene_to_file("res://world/zone.tscn")
