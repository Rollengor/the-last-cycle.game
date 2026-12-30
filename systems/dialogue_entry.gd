class_name DialogueEntry
extends Resource

## Used once this quest is finished. Empty means always.
@export var after_quest: StringName
## Used once the hero has this flag, such as a defeated boss. Empty means always.
@export var after_flag: StringName
@export var lines: PackedStringArray = []
