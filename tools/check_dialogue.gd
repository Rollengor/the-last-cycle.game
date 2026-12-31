extends SceneTree
## Talks to everyone and accepts every quest through the real buttons. Run by tools/check_export.sh.

var _problems: int = 0


func _initialize() -> void:
	_run()


func _run() -> void:
	await process_frame
	var content: Node = root.get_node("Content")
	var state: Node = root.get_node("GameState")
	var quests: Dictionary = content.get("quests")
	var npcs: Dictionary = content.get("npcs")
	var menus: Node = (load("res://ui/menus.gd") as GDScript).new()
	root.add_child(menus)
	var script: GDScript = load("res://ui/screens/dialogue_screen.gd")
	# Prerequisites count as finished, so that every quest is on offer.
	var hero: RefCounted = state.get("hero")
	for quest: Resource in quests.values():
		for required: StringName in quest.get("requires"):
			(hero.get("quests") as Dictionary)[required] = {"done": true, "progress": {}}
	for id: StringName in quests:
		if (hero.get("quests") as Dictionary).has(id):
			(hero.get("quests") as Dictionary).erase(id)
		var screen: Node = script.new(npcs[quests[id].get("giver")])
		menus.call("open", screen)
		await _frames(2)
		var ok: bool = await _press(screen, "offer_" + id) and await _press(screen, "Accept") \
				and (hero.get("quests") as Dictionary).has(id)
		_expect(ok, "offer and accept " + id)
		menus.call("close_all")
		# Done, so that quests which require it can be offered too.
		(hero.get("quests") as Dictionary)[id] = {"done": true, "progress": {}}
	for id: StringName in npcs:
		var screen: Node = script.new(npcs[id])
		menus.call("open", screen)
		await _frames(2)
		_expect(not (screen.get("lines") as PackedStringArray).is_empty(), "greeting of " + id)
		# The choices come under the last line of the greeting.
		while screen.get("line") < (screen.get("lines") as PackedStringArray).size() - 1:
			screen.call("advance")
			await _frames(1)
		await _frames(2)
		_expect(screen.find_child("bye", true, false) != null, "choices of " + id)
		menus.call("close_all")
	print("dialogue problems: %d" % _problems)
	quit(1 if _problems > 0 else 0)


## Reads to the end of the current lines, then presses the button.
func _press(screen: Node, button_name: String) -> bool:
	while screen.get("line") < (screen.get("lines") as PackedStringArray).size() - 1:
		screen.call("advance")
		await _frames(1)
	await _frames(2)
	var button: Button = screen.find_child(button_name, true, false) as Button
	if button == null:
		return false
	button.pressed.emit()
	await _frames(2)
	return true


func _expect(condition: bool, what: String) -> void:
	if not condition:
		_problems += 1
		print("FAIL ", what)


func _frames(count: int) -> void:
	for i: int in count:
		await process_frame
