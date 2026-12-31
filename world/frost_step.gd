class_name FrostStep
extends Interactable
## One side of a gap. Frost Step, taken from the keeper of winter, carries the hero to the other.

const ART: String = "res://assets/topdown/world/frost_mark.png"
## Whose defeat gives the hero the step.
const KEEPER: StringName = &"ice_king"

## The other side, in ground metres.
var target: Vector2


static func create(from: Vector2, to: Vector2) -> FrostStep:
	var node: FrostStep = FrostStep.new()
	node.position = WorldSpace.to_screen(from)
	node.target = to
	node.reach = 1.1
	node.prompt_key = "PROMPT_FROST_STEP"
	return node


## True once the hero can step over open water.
static func has_step() -> bool:
	return GameState.hero.flags.get((Content.enemies[KEEPER] as BossData).flag(), false)


func _ready() -> void:
	var mark: Sprite2D = Sprite2D.new()
	mark.texture = load(ART)
	mark.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	mark.z_index = -5
	add_child(mark)


func can_interact() -> bool:
	return true


func interact() -> void:
	if not has_step():
		EventBus.notice.emit(tr("NOTICE_GAP_WIDE"))
		return
	EventBus.leap_requested.emit(target)
