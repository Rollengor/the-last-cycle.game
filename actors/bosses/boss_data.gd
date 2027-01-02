class_name BossData
extends EnemyData
## A boss: it stays in its place and goes through its phases. `wake_range` is how close wakes it.

## It sleeps until this quest is accepted, so that it can be looked at first.
## Places on the floor, on the ground, that light as its phases pass.
@export var seals: PackedVector2Array = PackedVector2Array()
@export var quest: StringName
@export var phases: Array[BossPhase] = []
## What it says as it falls.
@export var death_words: String
## The track of the fight (assets/audio/music_NAME.ogg).
@export var music: StringName = &"boss"
## Text keys of what is won from it, shown after its words and kept in the journal.
@export var seal_name: String
@export var seal_text: String
## Radius that stops the hero's feet, in metres.
@export var body_radius: float = 1.0
@export_group("Armour")
@export var node: StringName
@export var node_at: PackedVector2Array = PackedVector2Array()
## The share of damage that passes while a node stands.
@export var armour: float = 0.1
## Told to the player when the nodes grow.
@export var armour_notice: String


## The flag in HeroState that remembers its defeat.
func flag() -> StringName:
	return StringName("defeated_" + id)


## The seal as something to read.
func seal() -> FindData:
	var words: FindData = FindData.new()
	words.id = StringName("seal_of_" + id)
	words.kind = FindData.Kind.INSCRIPTION
	words.name_key = seal_name
	words.text_key = seal_text
	return words
