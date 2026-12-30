extends SceneTree
## For trying Crimsonlands: godot --path . -s tools/play_region2.gd
## Starts a level-4 hero in Willowbrook after the Root, by the road east. Its own save, separate from yours,
## is continued if it exists.
func _init() -> void:
	run.call_deferred()
func run() -> void:
	var gs: Node = root.get_node(^"GameState")
	gs.save_path = "user://try_region2.json"
	if not gs.load_game():
		gs.new_game()
		gs.hero.level = 4
		gs.hero.skill_points = 4
		gs.hero.attribute_points = 9
		gs.hero.coins = 120
		gs.hero.zone = &"willowbrook"
		gs.hero.position = Vector2(50, 20.5)
		gs.hero.flags[&"defeated_ancient_root"] = true
		for id: StringName in [&"heart_of_the_cycle", &"the_first_seal", &"the_ancient_root"]:
			gs.hero.quests[id] = {"done": true, "progress": {}}
	change_scene_to_file("res://world/zone.tscn")
