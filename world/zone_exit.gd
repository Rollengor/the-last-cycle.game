class_name ZoneExit
extends Resource
## A strip of ground that leads to another zone.

@export var area: Rect2
@export var zone: StringName
## Where the hero appears there.
@export var arrival: Vector2
## Closed until this quest has been accepted. Empty means always open.
@export var quest: StringName


func is_open(hero: HeroState) -> bool:
	return quest == &"" or hero.quests.has(quest)
