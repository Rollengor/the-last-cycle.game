class_name FindData
extends Resource
## Something found once while exploring: a chest, a journal page or an old inscription.

enum Kind { CHEST, PAGE, INSCRIPTION }

@export var id: StringName
@export var kind: Kind
@export var name_key: String
## What a page or an inscription says.
@export var text_key: String
## What a chest holds; coins are the item "coin".
@export var items: Dictionary[StringName, int] = {}


## The flag in HeroState that remembers it.
func flag() -> StringName:
	return StringName("found_" + id)
