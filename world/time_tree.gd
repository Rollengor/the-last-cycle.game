class_name TimeTree
extends Interactable
## The Tree of Time, once Aurex has yielded: where the hero chooses how the world goes on, and where
## the choice can be read again.

## Whose trial must be passed first.
const KEEPER: StringName = &"aurex"
const DAWN: StringName = &"ending_dawn"
const ETERNITY: StringName = &"ending_eternity"

var _seals: PackedVector2Array


static func create(ground: Vector2, seals: PackedVector2Array) -> TimeTree:
	var tree: TimeTree = TimeTree.new()
	tree.position = WorldSpace.to_screen(ground)
	tree.reach = 2.2
	tree.prompt_key = "PROMPT_TREE"
	tree._seals = seals
	return tree


## All the seals stay lit from the moment the trial is passed, which may be while the hero stands here.
func _process(_delta: float) -> void:
	if not is_open():
		return
	for seal: Vector2 in _seals:
		var glow: SealGlow = SealGlow.create(seal)
		glow.position -= position
		add_child(glow)
	set_process(false)


static func is_open() -> bool:
	return GameState.hero.flags.get((Content.enemies[KEEPER] as BossData).flag(), false)


## The flag of the ending taken, or nothing yet.
static func ending() -> StringName:
	for flag: StringName in [DAWN, ETERNITY]:
		if GameState.hero.flags.get(flag, false):
			return flag
	return &""


static func choose(flag: StringName) -> void:
	if is_open() and ending() == &"":
		GameState.hero.flags[flag] = true
		GameState.changed()


func can_interact() -> bool:
	return is_open()


func interact() -> void:
	if can_interact():
		EventBus.ending_requested.emit()
