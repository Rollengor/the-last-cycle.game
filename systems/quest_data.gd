class_name QuestData
extends Resource

enum Category { MAIN, SIDE, COLLECTION, HUNTING, EXPLORATION, CRAFTING }

@export var id: StringName
@export var name_key: String
@export var desc_key: String
@export var category: Category = Category.SIDE
@export var giver: StringName
## Quests that must be finished first.
@export var requires: Array[StringName] = []
@export var objectives: Array[ObjectiveData] = []
@export_group("Rewards")
@export var experience: int = 0
@export var coins: int = 0
@export var items: Dictionary[StringName, int] = {}
@export_group("Dialogue")
@export var offer_lines: PackedStringArray = []
@export var active_line: String
@export var done_lines: PackedStringArray = []
