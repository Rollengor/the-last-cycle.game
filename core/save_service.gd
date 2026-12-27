class_name SaveService
## Versioned JSON with a temporary file, one backup and migrations.

const VERSION: int = 1


static func write(path: String, hero: HeroState) -> Error:
	var temporary: String = path + ".tmp"
	var file: FileAccess = FileAccess.open(temporary, FileAccess.WRITE)
	if file == null:
		return FileAccess.get_open_error()
	file.store_string(JSON.stringify({"version": VERSION, "hero": hero.to_dict()}))
	file.flush()
	var error: Error = file.get_error()
	file.close()
	if error != OK:
		return error
	# Only a readable save replaces the backup.
	if not _parse(path).is_empty():
		DirAccess.rename_absolute(path, path + ".bak")
	return DirAccess.rename_absolute(temporary, path)


## The saved hero, from the backup if the main file is damaged, or null if there is none.
static func read(path: String) -> HeroState:
	for candidate: String in [path, path + ".bak"]:
		var data: Dictionary = _parse(candidate)
		if not data.is_empty():
			return HeroState.from_dict(_migrate(data)["hero"])
	return null


static func exists(path: String) -> bool:
	return FileAccess.file_exists(path) or FileAccess.file_exists(path + ".bak")


static func erase(path: String) -> void:
	for candidate: String in [path, path + ".bak", path + ".tmp"]:
		if FileAccess.file_exists(candidate):
			DirAccess.remove_absolute(candidate)


static func _parse(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		return {}
	var json: JSON = JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK or not json.data is Dictionary:
		push_warning("Damaged save file: " + path)
		return {}
	var data: Dictionary = json.data
	if not data.get("hero") is Dictionary or int(data.get("version", 0)) < 1 or int(data["version"]) > VERSION:
		push_warning("Unusable save file: " + path)
		return {}
	return data


## Each future format change adds one step here, from version N to N + 1.
static func _migrate(data: Dictionary) -> Dictionary:
	return data
