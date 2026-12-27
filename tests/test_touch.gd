extends TestCase
## Several fingers at once, sent through the real viewport input path.


func _finger(index: int, at: Vector2, pressed: bool) -> void:
	var event: InputEventScreenTouch = InputEventScreenTouch.new()
	event.index = index
	event.position = at
	event.pressed = pressed
	tree.root.push_input(event, true)


func _drag(index: int, at: Vector2) -> void:
	var event: InputEventScreenDrag = InputEventScreenDrag.new()
	event.index = index
	event.position = at
	tree.root.push_input(event, true)


func _button(controls: TouchControls, action: StringName) -> Vector2:
	for button: TouchControls.ActionButton in controls.buttons:
		if button.action == action:
			return controls.button_center(button)
	return Vector2.ZERO


func test_move_and_attack_with_two_fingers() -> void:
	var world: Prototype = await open_world()
	var player: Player = world.player
	var controls: TouchControls = world.hud.controls
	var home: Vector2 = controls.stick_home()
	_finger(0, home, true)
	_drag(0, home + Vector2(80.0, 0.0))
	await steps(5)
	check(player.velocity.x > 100.0, "stick moves the player")
	_finger(1, _button(controls, &"attack"), true)
	await steps(3)
	check(player.state == Player.State.ATTACK, "attack works while moving")
	check(player.velocity.x > 20.0, "still moving during the attack")
	_finger(1, _button(controls, &"attack"), false)
	await steps(40)
	check(player.state == Player.State.MOVE and player.velocity.x > 100.0, "lifting the attack finger keeps the stick")
	_finger(1, _button(controls, &"attack"), true)
	_finger(0, home, false)
	await steps(5)
	check(player.intent.move() == Vector2.ZERO, "stick released")
	check(player.intent.is_held(&"attack"), "lifting the stick finger keeps the attack")
	_finger(1, _button(controls, &"attack"), false)
	check(not player.intent.is_held(&"attack"), "attack released")


func test_stick_strength_is_analog() -> void:
	var world: Prototype = await open_world()
	var controls: TouchControls = world.hud.controls
	var home: Vector2 = controls.stick_home()
	_finger(0, home, true)
	_drag(0, home + Vector2(30.0, 0.0))
	check_near(world.player.intent.move().length(), 30.0 / TouchControls.STICK_RADIUS * controls.sensitivity, 0.01, "partial pull")
	_drag(0, home + Vector2(300.0, 0.0))
	check_near(world.player.intent.move().length(), 1.0, 0.001, "full pull")
	_drag(0, home + Vector2(180.0, 0.0))
	check(world.player.intent.move().x < 0.0, "turning back responds at once")


func test_losing_focus_releases_everything() -> void:
	var world: Prototype = await open_world()
	var controls: TouchControls = world.hud.controls
	_finger(0, controls.stick_home(), true)
	_drag(0, controls.stick_home() + Vector2(80.0, 0.0))
	_finger(1, _button(controls, &"attack"), true)
	check(world.player.intent.move() != Vector2.ZERO and world.player.intent.is_held(&"attack"), "both held first")
	controls.notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
	check(world.player.intent.move() == Vector2.ZERO and not world.player.intent.is_held(&"attack"), "all released")


func test_buttons_do_not_overlap() -> void:
	var world: Prototype = await open_world()
	var buttons: Array[TouchControls.ActionButton] = world.hud.controls.buttons
	var screen: Rect2 = Rect2(Vector2.ZERO, world.hud.controls.get_viewport_rect().size)
	check(world.hud.controls.size.is_equal_approx(screen.size), "controls fill the screen")
	var player: Player = world.player
	player.focus = GatherNode.create(Content.gathers[&"spore_patch"], Vector2.ZERO)
	for i: int in buttons.size():
		check(screen.grow(-buttons[i].radius).has_point(world.hud.controls.button_center(buttons[i])), "%s is on screen" % buttons[i].action)
		check(buttons[i].radius * 2.0 >= 80.0, "%s is large enough" % buttons[i].action)
		for j: int in i:
			var gap: float = buttons[i].offset.distance_to(buttons[j].offset) - buttons[i].radius - buttons[j].radius
			check(gap >= 10.0, "%s and %s are %d px apart" % [buttons[i].action, buttons[j].action, gap])
	player.focus.free()
	player.focus = null
