extends SceneTree
## For trying the Silverlands: godot --path . -s tools/play_region3.gd
## Starts a level-7 hero in the fields, by the road north. Its own save, separate from yours, is
## continued if it exists.


func _init() -> void:
	run.call_deferred()


func run() -> void:
	var gs: Node = root.get_node(^"GameState")
	gs.save_path = "user://try_region3.json"
	if not gs.load_game():
		gs.new_game()
		gs.hero.level = 7
		gs.hero.skill_points = 7
		gs.hero.attribute_points = 12
		gs.hero.coins = 300
		gs.hero.equipment[&"weapon"] = &"ford_sword"
		gs.hero.equipment[&"shield"] = &"iron_shield"
		gs.hero.equipment[&"armor"] = &"leather_armor"
		gs.hero.add(&"health_potion", 6)
		gs.hero.zone = &"crimson_fields"
		gs.hero.position = Vector2(43, 4)
		for flag: StringName in [&"defeated_ancient_root", &"defeated_scarecrow_king"]:
			gs.hero.flags[flag] = true
		for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root", &"harvest_without_end",
				&"three_verses", &"the_kings_song"]:
			gs.hero.quests[id] = {"done": true, "progress": {}}
	change_scene_to_file("res://world/zone.tscn")
