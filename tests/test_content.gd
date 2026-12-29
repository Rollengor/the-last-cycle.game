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
		for key: String in _text_keys(resource):
			check(translation.get_message(key) != &"", "%s: no text for %s" % [path, key])
		_check_details(path, resource)


func _text_keys(resource: Resource) -> PackedStringArray:
	var keys: PackedStringArray = PackedStringArray()
	for property: String in ["name_key", "desc_key", "active_line", "text_key"]:
		if property in resource and resource.get(property) != "":
			keys.append(resource.get(property))
	if resource is QuestData:
		var quest: QuestData = resource
		keys.append_array(quest.offer_lines)
		keys.append_array(quest.done_lines)
		for objective: ObjectiveData in quest.objectives:
			keys.append(objective.text_key)
	elif resource is NpcData:
		for entry: DialogueEntry in (resource as NpcData).greetings:
			check(not entry.lines.is_empty(), "%s: a greeting without lines" % (resource as NpcData).id)
			keys.append_array(entry.lines)
	return keys


## Reads the source file, so that a missing cell cannot hide behind the English fallback.
func test_every_text_is_translated() -> void:
	var format: RegEx = RegEx.create_from_string("%(\\.\\d)?[dsf]")
	var file: FileAccess = FileAccess.open("res://locale/text.csv", FileAccess.READ)
	var header: PackedStringArray = file.get_csv_line()
	check(header == PackedStringArray(["keys"] + Settings.LANGUAGES.keys()), "columns: %s" % header)
	while not file.eof_reached():
		var line: PackedStringArray = file.get_csv_line()
		if line.size() < 2:
			continue
		check(line.size() == header.size(), "%s: wrong number of columns" % line[0])
		for i: int in range(1, line.size()):
			check(line[i] != "", "%s: no %s text" % [line[0], header[i]])
			var wanted: Array = format.search_all(line[1]).map(func(m: RegExMatch) -> String: return m.get_string())
			var got: Array = format.search_all(line[i]).map(func(m: RegExMatch) -> String: return m.get_string())
			check(wanted == got, "%s: %s placeholders differ" % [line[0], header[i]])


func test_stats_are_known() -> void:
	var known: Array = Content.progression.base_stats.keys()
	var sources: Array = [Content.progression.strength, Content.progression.agility, Content.progression.vitality, Content.progression.intelligence]
	for skill: SkillData in Content.skills.values():
		sources.append(skill.modifiers)
	for item: ItemData in Content.items.values():
		if item is EquipmentData:
			sources.append((item as EquipmentData).modifiers)
	for bonus: SetData in Content.sets.values():
		sources.append(bonus.modifiers)
	for source: Dictionary in sources:
		for stat: StringName in source:
			check(stat in known, "unknown stat %s" % stat)
	for stat: StringName in known:
		check(load("res://locale/text.en.translation").get_message("STAT_" + String(stat).to_upper()) != &"", "no name for %s" % stat)


func test_content_counts() -> void:
	check(Content.skills.size() == 15, "15 skills")
	for branch: int in 3:
		check(Content.skills.values().filter(func(s: SkillData) -> bool: return s.branch == branch).size() == 5, "5 skills in branch %d" % branch)
	check(Content.recipes.size() >= 8 and Content.quests.size() >= 4 and Content.npcs.size() == 6, "town content")


func _check_references(path: String, resource: Resource) -> void:
	if resource is RecipeData:
		var recipe: RecipeData = resource
		check(Content.items.has(recipe.output), "%s: unknown output" % path)
		for id: StringName in recipe.inputs:
			check(Content.items.has(id), "%s: unknown input %s" % [path, id])
	elif resource is QuestData:
		var quest: QuestData = resource
		check(Content.npcs.has(quest.giver), "%s: unknown giver" % path)
		check(not quest.objectives.is_empty() and not quest.offer_lines.is_empty() and not quest.done_lines.is_empty(), "%s: incomplete" % path)
		for id: StringName in quest.requires:
			check(Content.quests.has(id), "%s: unknown requirement %s" % [path, id])
		for id: StringName in quest.items:
			check(Content.items.has(id), "%s: unknown reward %s" % [path, id])
		for objective: ObjectiveData in quest.objectives:
			match objective.type:
				ObjectiveData.Type.COLLECT, ObjectiveData.Type.CRAFT:
					check(Content.items.has(objective.target), "%s: unknown item %s" % [path, objective.target])
				ObjectiveData.Type.TALK:
					check(Content.npcs.has(objective.target), "%s: unknown npc %s" % [path, objective.target])
				ObjectiveData.Type.KILL:
					check(ResourceLoader.exists("res://data/enemies/%s.tres" % objective.target), "%s: unknown enemy" % path)
	elif resource is NpcData:
		var npc: NpcData = resource
		for id: StringName in npc.shop:
			check(Content.items.has(id) and Content.items[id].price > 0, "%s: cannot sell %s" % [path, id])
		check(ResourceLoader.exists(npc.sheet_path + "_idle.png"), "%s: no sprite" % path)
	elif resource is FindData:
		var find: FindData = resource
		check(find.kind != FindData.Kind.CHEST or not find.items.is_empty(), "%s: an empty chest" % path)
		check(find.kind == FindData.Kind.CHEST or find.text_key != "", "%s: nothing to read" % path)
		for id: StringName in find.items:
			check(Content.items.has(id), "%s: unknown item %s" % [path, id])
	elif resource is GatherData:
		check(Content.items.has((resource as GatherData).item), "%s: unknown item" % path)


func _check_details(path: String, resource: Resource) -> void:
	_check_references(path, resource)
	if resource is AttackData:
		var attack: AttackData = resource
		check(attack.windup > 0.0 and attack.active > 0.0 and attack.reach > 0.0, "%s: empty timing or shape" % path)
	elif resource is ItemData:
		check((resource as ItemData).icon != null, "%s: no icon" % path)
	elif resource is SkillData:
		check((resource as SkillData).attack != null or not (resource as SkillData).is_active(), "%s: no attack" % path)
	elif resource is LootTable:
		for entry: LootEntry in (resource as LootTable).entries:
			check(entry.item != null and entry.min_count <= entry.max_count, "%s: broken entry" % path)
	elif resource is EnemyData:
		var enemy: EnemyData = resource
		check(enemy.attack != null and enemy.loot != null, "%s: no attack or loot" % path)
		check(enemy.attack.windup >= 0.45, "%s: warning shorter than the design minimum" % path)
		# Only what it can play: a slow one never runs, an unstoppable one never flinches.
		var animations: Array[String] = ["idle", "walk", "attack", "death"]
		if enemy.chase_speed > 2.0:
			animations.append("run")
		if not enemy.unstoppable:
			animations.append("hit")
		if enemy.wake_range > 0.0:
			animations.append("rise")
		for animation: String in animations:
			check(ResourceLoader.exists("%s_%s.png" % [enemy.sheet_path, animation]), "%s: missing %s sheet" % [path, animation])


func _files(folder: String) -> PackedStringArray:
	var result: PackedStringArray = PackedStringArray()
	for file: String in DirAccess.get_files_at(folder):
		if file.ends_with(".tres"):
			result.append(folder.path_join(file))
	for child: String in DirAccess.get_directories_at(folder):
		result.append_array(_files(folder.path_join(child)))
	return result


## Every find, person and place that a zone or quest mentions is really somewhere.
func test_zones_hold_what_quests_and_finds_need() -> void:
	var finds: Array[StringName] = []
	var people: String = ""
	var places: Array[StringName] = []
	for zone: ZoneData in Content.zones.values():
		var all: String = "".join(zone.layout)
		for id: StringName in zone.finds.values():
			check(Content.finds.has(id), "%s: unknown find %s" % [zone.id, id])
			finds.append(id)
		var spots: int = all.count("C") + all.count("j") + all.count("i")
		check(spots == zone.finds.size(), "%s: %d places for %d finds" % [zone.id, spots, zone.finds.size()])
		people += all
		places.append_array(zone.places.keys())
	for id: StringName in Content.finds:
		check(finds.count(id) == 1, "%s is in %d places" % [id, finds.count(id)])
	for quest: QuestData in Content.quests.values():
		for objective: ObjectiveData in quest.objectives:
			if objective.type == ObjectiveData.Type.REACH:
				check(objective.target in places, "%s: no such place %s" % [quest.id, objective.target])
	for letter: String in Zone.NPCS:
		check(people.contains(letter), "%s lives nowhere" % Zone.NPCS[letter])
