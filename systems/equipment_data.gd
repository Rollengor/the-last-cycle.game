class_name EquipmentData
extends ItemData

@export var required_level: int = 1
## Stat name to amount added. See Stats for the names.
@export var modifiers: Dictionary[StringName, float] = {}
@export var set_id: StringName
