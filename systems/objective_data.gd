class_name ObjectiveData
extends Resource

enum Type { KILL, COLLECT, TALK, REACH, CRAFT }

@export var type: Type
## Enemy, item, NPC or place id, depending on the type.
@export var target: StringName
@export var count: int = 1
@export var text_key: String
## Counts only once all the objectives before it are met.
@export var after_previous: bool = false
