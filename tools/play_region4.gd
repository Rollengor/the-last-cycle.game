extends SceneTree
## For trying Emeraldlands: godot --path . -s tools/play_region4.gd
## Starts a level-10 hero in Frosthaven, by the road east. Its own save, separate from yours, is
## continued if it exists.


func _init() -> void:
	run.call_deferred()


func run() -> void:
	var gs: Node = root.get_node(^"GameState")
	gs.save_path = "user://try_region4.json"
	if not gs.load_game():
		gs.new_game()
		gs.hero.level = 10
		gs.hero.skill_points = 10
		gs.hero.attribute_points = 18
		gs.hero.coins = 500
		gs.hero.equipment[&"weapon"] = &"frost_blade"
		gs.hero.equipment[&"shield"] = &"frost_shield"
		gs.hero.equipment[&"armor"] = &"pelt_coat"
		gs.hero.add(&"health_potion", 8)
		gs.hero.zone = &"frosthaven"
		gs.hero.position = Vector2(51, 16.4)
		for flag: StringName in [&"defeated_ancient_root", &"defeated_scarecrow_king", &"defeated_ice_king"]:
			gs.hero.flags[flag] = true
		for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end",
				&"three_verses", &"the_kings_song", &"a_town_that_does_not_age", &"what_the_ruins_remember",
				&"the_keeper_of_winter"]:
			gs.hero.quests[id] = {"done": true, "progress": {}}
	change_scene_to_file("res://world/zone.tscn")
