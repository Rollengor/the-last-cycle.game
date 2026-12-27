class_name Interactable
extends Node2D
## Something the player can act on with the interact button.

const GROUP: StringName = &"interactable"

## Metres.
var reach: float = 1.4
var prompt_key: String = "PROMPT_TALK"


func _enter_tree() -> void:
	add_to_group(GROUP)


func can_interact() -> bool:
	return true


func interact() -> void:
	pass
