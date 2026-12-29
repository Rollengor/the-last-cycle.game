class_name EquipmentData
extends ItemData

@export var required_level: int = 1
## Stat name to amount added. See Stats for the names.
@export var modifiers: Dictionary[StringName, float] = {}
@export var set_id: StringName
## How it looks on the hero: the name of a drawing of tools/pixel/hero.py. Empty keeps the plain one.
@export var look: String
