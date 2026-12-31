extends TestCase
## Which music plays where.


func _track_of(zone: StringName) -> StringName:
	await open_world(false, zone)
	var track: StringName = Audio.track
	await close()
	return track


func test_each_place_has_its_music() -> void:
	check(await _track_of(&"willowbrook") == &"town", "town")
	check(await _track_of(&"old_forest") == &"forest", "forest")
	check(await _track_of(&"root_lair") == &"forest", "the lair before the fight")
	check(await _track_of(&"test_valley") == &"", "silence where none is named")
	check(await _track_of(&"crimson_ford") == &"ford", "the Ford")
	check(await _track_of(&"crimson_fields") == &"fields", "the fields")
	check(await _track_of(&"scarecrow_field") == &"fields", "the ring before the fight")


func test_the_boss_brings_its_own_music_until_it_falls() -> void:
	var world: Zone = await open_world(false, &"root_lair")
	var boss: Boss = world.spawn_enemy(&"ancient_root", Vector2(28.5, 16.5)) as Boss
	GameState.hero.quests[&"the_ancient_root"] = {"done": false, "progress": {}}
	world.player.ground_position = Vector2(28.5, 21.5)
	check(await until(func() -> bool: return Audio.track == &"boss", 120), "the fight has begun")
	boss.health = 1.0
	boss.phase = boss.boss.phases.size() - 1
	var hit: HitInfo = HitInfo.new()
	hit.amount = 50
	boss.receive_hit(hit)
	check(Audio.track == &"forest", "back to the forest, got %s" % Audio.track)
	await close()


func test_the_king_has_a_song_of_his_own() -> void:
	var world: Zone = await open_world(false, &"scarecrow_field")
	GameState.hero.quests[&"the_kings_song"] = {"done": false, "progress": {}}
	world.spawn_enemy(&"scarecrow_king", Vector2(27.5, 14.5))
	world.player.ground_position = Vector2(33.5, 14.5)
	check(await until(func() -> bool: return Audio.track == &"king", 120), "got %s" % Audio.track)
	await close()


func test_music_and_effects_have_their_own_volume() -> void:
	var before: float = Settings.value(&"music_volume")
	Settings.set_value(&"music_volume", 0.5)
	check_near(AudioServer.get_bus_volume_db(AudioServer.get_bus_index(&"Music")), linear_to_db(0.5), 0.01, "music bus")
	check(AudioServer.get_bus_index(&"Effects") > 0, "effects have a bus")
	Settings.set_value(&"music_volume", before)
