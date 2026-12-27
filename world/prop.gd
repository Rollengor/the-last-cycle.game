class_name Prop
extends Sprite2D
## Scenery standing on its bottom centre. Tall props fade while they hide the player.

const TALL: float = 120.0
const FADED: float = 0.4
const FADE_SPEED: float = 5.0

## Pixels the art reaches below its ground position. Blocks that fill a tile need half a tile.
var drop: float = 0.0


func _ready() -> void:
	centered = false
	offset = Vector2(-texture.get_width() * 0.5, -texture.get_height() + drop)
	set_process(texture.get_height() >= TALL)


func _process(delta: float) -> void:
	var goal: float = FADED if _hides_player() else 1.0
	if modulate.a != goal:
		modulate.a = move_toward(modulate.a, goal, FADE_SPEED * delta)


func _hides_player() -> bool:
	for player: Combatant in Combatant.members(Combatant.Team.PLAYER):
		var chest: Vector2 = player.position - position + Vector2(0.0, -38.0)
		if player.position.y < position.y and get_rect().grow(-18.0).has_point(chest):
			return true
	return false
