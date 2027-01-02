extends TestCase
## The trial under the Tree, and the two ways it can end.


func _tree_of(world: Zone) -> TimeTree:
	for node: Node in world.entities.get_children():
		if node is TimeTree:
			return node
	return null


func _glows(node: Node) -> int:
	return node.get_children().filter(func(child: Node) -> bool: return child is SealGlow).size()


func test_the_seals_light_as_the_trial_goes() -> void:
	var world: Zone = await open_world(false, &"aurex_hall")
	var boss: Boss = world.spawn_enemy(&"aurex", Vector2(28.5, 16.5)) as Boss
	GameState.hero.quests[&"the_fifth_seal"] = {"done": false, "progress": {}}
	world.player.max_health = 5000.0
	world.player.health = 5000.0
	world.player.ground_position = Vector2(28.5, 23.0)
	await steps(5)
	check(_glows(boss) == 2 and not _tree_of(world).can_interact(), "two seals, and the Tree is shut")
	var hit: HitInfo = HitInfo.new()
	for lit: int in [3, 4]:
		hit.amount = 100000
		boss.receive_hit(hit)
		await steps(3)
		check(_glows(boss) == lit, "%d seals" % lit)
	boss.receive_hit(hit)
	await steps(3)
	check(TimeTree.is_open() and _tree_of(world).can_interact(), "he yields, and the Tree waits")
	check(_glows(_tree_of(world)) == 5, "with all five seals alight")
	await close()


## Whichever is taken is kept, and only one can be.
func test_the_choice_is_made_once_and_the_dawn_heals() -> void:
	for flag: StringName in [TimeTree.DAWN, TimeTree.ETERNITY]:
		var world: Zone = await open_world(false, &"last_refuge")
		TimeTree.choose(flag)
		check(TimeTree.ending() == &"", "not before the trial")
		GameState.hero.flags[&"defeated_aurex"] = true
		world.menus.open(EndingScreen.new())
		await steps(2)
		var pressed: String = "dawn" if flag == TimeTree.DAWN else "eternity"
		(world.menus.top().find_child(pressed, true, false) as Button).pressed.emit()
		await steps(2)
		check(TimeTree.ending() == &"", "asked a second time")
		(world.menus.top().find_child("confirm", true, false) as Button).pressed.emit()
		await steps(2)
		check(TimeTree.ending() == flag and world.menus.top().find_child("done", true, false) != null, "chosen, and told")
		check(Audio.track == &"ending", "to its own music")
		TimeTree.choose(TimeTree.ETERNITY if flag == TimeTree.DAWN else TimeTree.DAWN)
		check(TimeTree.ending() == flag, "for good")
		check(world.is_healed() == (flag == TimeTree.DAWN), "only the dawn brings rain")
		check(DialogueScreen.greeting(Content.npcs[&"cyrus"])[0] == ("NPC_CYRUS_DAWN" if flag == TimeTree.DAWN else "NPC_CYRUS_ETERNITY"), "and Cyrus knows")
		world.menus.close_all()
		await steps(2)
		check(Audio.track == &"refuge", "and the place has its music back")
		await close()


func test_the_way_to_aurex_waits_for_the_quest() -> void:
	new_hero()
	for exit: ZoneExit in Content.zones[&"ash_wastes"].exits:
		if exit.zone != &"aurex_hall":
			continue
		check(not exit.is_open(GameState.hero), "closed before Cyrus asks")
		GameState.hero.quests[&"the_fifth_seal"] = {"done": false, "progress": {}}
		check(exit.is_open(GameState.hero), "and open after")
	await close()
