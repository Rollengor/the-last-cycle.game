extends SceneTree
## For trying the Ice King: godot --path . -s tools/play_king.gd
## Starts a level-9 hero in Frosthaven, ready to take the last quest from Ingrid. Nothing of yours is
## touched.


func _init() -> void:
	run.call_deferred()


func run() -> void:
	var gs: Node = root.get_node(^"GameState")
	gs.save_path = "user://try_king.json"
	gs.new_game()
	gs.hero.level = 9
	gs.hero.skill_points = 9
	gs.hero.attribute_points = 16
	gs.hero.coins = 300
	gs.hero.equipment[&"weapon"] = &"frost_blade"
	gs.hero.equipment[&"shield"] = &"frost_shield"
	gs.hero.equipment[&"armor"] = &"pelt_coat"
	gs.hero.add(&"health_potion", 8)
	gs.hero.zone = &"frosthaven"
	gs.hero.position = Vector2(28, 21)
	for flag: StringName in [&"defeated_ancient_root", &"defeated_scarecrow_king"]:
		gs.hero.flags[flag] = true
	for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end",
			&"three_verses", &"the_kings_song", &"a_town_that_does_not_age", &"what_the_ruins_remember"]:
		gs.hero.quests[id] = {"done": true, "progress": {}}
	change_scene_to_file("res://world/zone.tscn")
