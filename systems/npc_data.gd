class_name NpcData
extends Resource

@export var id: StringName
@export var name_key: String
@export var sheet_path: String
## The last entry whose condition holds is used.
@export var greetings: Array[DialogueEntry] = []
@export_group("Services")
@export var shop: Array[StringName] = []
## A RecipeData.Station, or -1 for none.
@export var station: int = -1
@export var respec: bool = false
