class_name RecipeData
extends Resource

enum Station { BLACKSMITH, ARMORSMITH, ALCHEMIST }

@export var id: StringName
@export var station: Station
@export var inputs: Dictionary[StringName, int] = {}
@export var output: StringName
@export var count: int = 1
@export var coins: int = 0
@export var required_level: int = 1
