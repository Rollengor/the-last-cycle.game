extends Node
## Loads every definition in data/ once, indexed by id.

var progression: ProgressionData = preload("res://data/progression/hero.tres")
var items: Dictionary[StringName, ItemData] = {}
var skills: Dictionary[StringName, SkillData] = {}
var sets: Dictionary[StringName, SetData] = {}
var recipes: Dictionary[StringName, RecipeData] = {}
var quests: Dictionary[StringName, QuestData] = {}
var npcs: Dictionary[StringName, NpcData] = {}
var gathers: Dictionary[StringName, GatherData] = {}
var enemies: Dictionary[StringName, EnemyData] = {}
var zones: Dictionary[StringName, ZoneData] = {}
var finds: Dictionary[StringName, FindData] = {}


func _ready() -> void:
	_load("items", items)
	_load("skills", skills)
	_load("sets", sets)
	_load("recipes", recipes)
	_load("quests", quests)
	_load("npcs", npcs)
	_load("gather", gathers)
	_load("enemies", enemies)
	_load("zones", zones)
	_load("finds", finds)


func _load(folder: String, into: Dictionary) -> void:
	var path: String = "res://data/" + folder
	# ResourceLoader, not DirAccess, so that it also works in an exported game.
	for file: String in ResourceLoader.list_directory(path):
		if file.ends_with(".tres"):
			var resource: Resource = load(path.path_join(file))
			into[resource.get("id")] = resource
