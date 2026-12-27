extends TestCase
## Validates every file in data/: IDs, references and text.


func test_all_content() -> void:
	var translation: Translation = load("res://locale/text.en.translation")
	var ids: Dictionary[String, String] = {}
	for path: String in _files("res://data"):
		var resource: Resource = load(path)
		check(resource != null and resource.get_script() != null, "%s does not load" % path)
		if resource == null:
			continue
		if "id" in resource:
			var key: String = "%s:%s" % [resource.get_script().get_global_name(), resource.get("id")]
			check(resource.get("id") == StringName(path.get_file().get_basename()), "%s: id does not match the file name" % path)
			check(not ids.has(key), "%s: duplicate id, also in %s" % [path, ids.get(key, "")])
			ids[key] = path
		if "name_key" in resource:
			check(translation.get_message(resource.get("name_key")) != &"", "%s: no text for its name" % path)
		_check_details(path, resource)


func _check_details(path: String, resource: Resource) -> void:
	if resource is AttackData:
		var attack: AttackData = resource
		check(attack.windup > 0.0 and attack.active > 0.0 and attack.reach > 0.0, "%s: empty timing or shape" % path)
	elif resource is ItemData:
		check((resource as ItemData).icon != null, "%s: no icon" % path)
	elif resource is SkillData:
		check((resource as SkillData).attack != null, "%s: no attack" % path)
	elif resource is LootTable:
		for entry: LootEntry in (resource as LootTable).entries:
			check(entry.item != null and entry.min_count <= entry.max_count, "%s: broken entry" % path)
	elif resource is EnemyData:
		var enemy: EnemyData = resource
		check(enemy.attack != null and enemy.loot != null, "%s: no attack or loot" % path)
		check(enemy.attack.windup >= 0.45, "%s: warning shorter than the design minimum" % path)
		for animation: String in ["idle", "walk", "run", "attack", "hit", "death"]:
			check(ResourceLoader.exists("%s_%s.png" % [enemy.sheet_path, animation]), "%s: missing %s sheet" % [path, animation])


func _files(folder: String) -> PackedStringArray:
	var result: PackedStringArray = PackedStringArray()
	for file: String in DirAccess.get_files_at(folder):
		if file.ends_with(".tres"):
			result.append(folder.path_join(file))
	for child: String in DirAccess.get_directories_at(folder):
		result.append_array(_files(folder.path_join(child)))
	return result
