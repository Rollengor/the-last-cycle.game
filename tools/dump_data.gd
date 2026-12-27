extends SceneTree
## Prints every stored property of every data resource, so that two runs can be compared.


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	_folder("res://data")
	quit()


func _folder(path: String) -> void:
	var files: PackedStringArray = ResourceLoader.list_directory(path)
	files.sort()
	for file: String in files:
		if file.ends_with("/"):
			_folder(path.path_join(file.trim_suffix("/")))
		elif file.ends_with(".tres"):
			print(path.path_join(file), " ", _describe(load(path.path_join(file))))


func _describe(value: Variant) -> String:
	if value is Resource:
		var resource: Resource = value
		if resource is Texture2D or resource is Script:
			return resource.resource_path
		var parts: PackedStringArray = PackedStringArray()
		for property: Dictionary in resource.get_property_list():
			if property["usage"] & PROPERTY_USAGE_SCRIPT_VARIABLE and property["usage"] & PROPERTY_USAGE_STORAGE:
				parts.append("%s=%s" % [property["name"], _describe(resource.get(property["name"]))])
		return "{%s}" % ", ".join(parts)
	if value is Array:
		var items: PackedStringArray = PackedStringArray()
		for item: Variant in value:
			items.append(_describe(item))
		return "[%s]" % ", ".join(items)
	return var_to_str(value).replace("\n", " ")
