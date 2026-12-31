class_name Roof
extends Sprite2D
## What is left of a roof, cut from the painted picture and drawn above whoever walks. It all but
## clears while the hero is under it, so that the floor and what lies on it show.

const CLEAR: float = 0.12
const FADE_SPEED: float = 3.0

## The ground it covers, in metres.
var area: Rect2


static func create(picture: Texture2D, picture_scale: float, ground: Rect2) -> Roof:
	var roof: Roof = Roof.new()
	roof.area = ground
	roof.texture = picture
	roof.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	roof.centered = false
	roof.scale = Vector2.ONE * picture_scale
	roof.position = WorldSpace.to_screen(ground.position)
	return roof


func _process(delta: float) -> void:
	var goal: float = 1.0
	for player: Combatant in Combatant.members(Combatant.Team.PLAYER):
		if area.has_point(player.ground_position):
			goal = CLEAR
	if modulate.a != goal:
		modulate.a = move_toward(modulate.a, goal, FADE_SPEED * delta)
