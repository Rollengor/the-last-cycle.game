extends TestCase


func test_a_list_scrolls_when_dragged_by_an_item() -> void:
	var screen: Screen = await _open_full_shop()
	var list: ScrollContainer = screen.scrolls()[1]
	var button: Button = list.get_child(0).get_child(3)
	var coins: int = GameState.hero.coins
	await _drag(button.get_global_rect().get_center(), Vector2(0.0, -150.0))
	check(list.scroll_vertical > 60, "the list did not move: %d" % list.scroll_vertical)
	check(GameState.hero.coins == coins, "dragging sold something")


func test_a_small_movement_is_still_a_tap() -> void:
	var screen: Screen = await _open_full_shop()
	var button: Button = screen.scrolls()[1].get_child(0).get_child(1)
	var coins: int = GameState.hero.coins
	await _drag(button.get_global_rect().get_center(), Vector2(0.0, -6.0))
	check(GameState.hero.coins > coins, "the tap did not sell")


func test_a_list_stays_in_place_after_a_sale() -> void:
	var screen: Screen = await _open_full_shop()
	screen.scrolls()[1].scroll_vertical = 100
	await steps(2)
	(screen as ShopScreen).sell(GameState.hero.items.keys()[0])
	GameState.changed()
	await steps(4)
	check(screen.scrolls()[1].scroll_vertical == 100, "jumped to %d" % screen.scrolls()[1].scroll_vertical)


func _open_full_shop() -> Screen:
	var world: Zone = await open_world()
	for item: ItemData in Content.items.values():
		GameState.hero.add(item.id, 3)
	var screen: ShopScreen = ShopScreen.new(Content.npcs[&"mira"])
	world.menus.open(screen)
	await steps(4)
	return screen


func _drag(from: Vector2, by: Vector2) -> void:
	var to_window: Transform2D = tree.root.get_final_transform()
	var press: InputEventMouseButton = InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = to_window * from
	await _send(press)
	for i: int in range(1, 11):
		var motion: InputEventMouseMotion = InputEventMouseMotion.new()
		motion.position = to_window * (from + by * i / 10.0)
		motion.relative = to_window.basis_xform(by / 10.0)
		motion.button_mask = MOUSE_BUTTON_MASK_LEFT
		await _send(motion)
	var release: InputEventMouseButton = press.duplicate()
	release.pressed = false
	release.position = to_window * (from + by)
	await _send(release)
	await steps(3)


func _send(event: InputEvent) -> void:
	Input.parse_input_event(event)
	Input.flush_buffered_events()
	await tree.process_frame
