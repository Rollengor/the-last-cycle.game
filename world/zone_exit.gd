class_name ZoneExit
extends Resource
## A strip of ground that leads to another zone.

@export var area: Rect2
@export var zone: StringName
## Where the hero appears there.
@export var arrival: Vector2
## Closed until this quest has been accepted. Empty means always open.
@export var quest: StringName
## Closed until the hero has this flag, such as a defeated boss. Empty means no such condition.
@export var flag: StringName


func is_open(hero: HeroState) -> bool:
	# A road that leads nowhere is never open.
	if zone == &"":
		return false
	return (quest == &"" or hero.quests.has(quest)) and (flag == &"" or hero.flags.get(flag, false))
