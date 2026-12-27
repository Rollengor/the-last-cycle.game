extends SceneTree
## Runs every test, or those whose "file/method" contains the filter:
##   godot --headless --fixed-fps 60 --path . -s tests/run_tests.gd -- --filter=dodge


## Counts engine and script errors, so that a crashing test cannot pass.
class ErrorCounter extends Logger:
	var count: int = 0

	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String,
			_editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			count += 1


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	var filter: String = ""
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("--filter="):
			filter = argument.trim_prefix("--filter=")
	var errors: ErrorCounter = ErrorCounter.new()
	OS.add_logger(errors)
	# The navigation map otherwise updates on another thread, which fast headless frames can outrun.
	# Set once, before any zone exists: changing it during an update leaves the map stuck.
	NavigationServer2D.map_set_use_async_iterations(root.get_world_2d().navigation_map, false)
	var passed: int = 0
	var failed: int = 0
	for file: String in DirAccess.get_files_at("res://tests"):
		if not file.begins_with("test_") or file == "test_case.gd" or not file.ends_with(".gd"):
			continue
		var script: GDScript = load("res://tests/" + file)
		for method: Dictionary in script.get_script_method_list():
			var method_name: String = method["name"]
			var title: String = file.get_basename() + "/" + method_name
			if not method_name.begins_with("test_") or (filter != "" and not title.contains(filter)):
				continue
			var test: Object = script.new()
			test.set("tree", self)
			var errors_before: int = errors.count
			await test.call(method_name)
			await test.call("close")
			var problems: PackedStringArray = test.get("failures")
			if errors.count > errors_before:
				problems.append("%d errors were logged" % (errors.count - errors_before))
			if test.get("checks") == 0:
				problems.append("nothing was checked")
			if problems.is_empty():
				passed += 1
				print("ok    ", title)
			else:
				failed += 1
				print("FAIL  ", title, "\n      ", "\n      ".join(problems))
	print("%d passed, %d failed" % [passed, failed])
	quit(1 if failed > 0 or passed == 0 else 0)
