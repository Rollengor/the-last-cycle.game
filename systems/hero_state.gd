class_name HeroState
extends RefCounted
## Everything about the hero that survives leaving the world. Saved by id, never as resources.

const SKILL_SLOTS: int = 4
const ATTRIBUTES: Array[StringName] = [&"strength", &"agility", &"vitality", &"intelligence"]
## Where a new game begins.
const START_ZONE: StringName = &"willowbrook"
## The shield every hero starts with, and what renamed skills of old saves became.
const FIRST_SHIELD: StringName = &"wooden_shield"
const RENAMED_SKILLS: Dictionary[String, StringName] = {"quick_dodge": &"sure_guard"}
const EQUIPMENT_SLOTS: Array[StringName] = [&"weapon", &"shield", &"armor", &"accessory"]

var level: int = 1
var experience: int = 0
var attribute_points: int = 0
var skill_points: int = 1
var attributes: Dictionary[StringName, int] = {&"strength": 0, &"agility": 0, &"vitality": 0, &"intelligence": 0}
var skills: Dictionary[StringName, int] = {}
var slots: Array[StringName] = [&"", &"", &"", &""]
var items: Dictionary[StringName, int] = {}
## Equipment slot to item id.
var equipment: Dictionary[StringName, StringName] = {}
var coins: int = 0
## Quest id to {"done": bool, "progress": {objective index as text: count}}.
var quests: Dictionary[StringName, Dictionary] = {}
var flags: Dictionary[StringName, bool] = {}
var zone: StringName = START_ZONE
## Ground position. Zero means the start of the zone.
var position: Vector2 = Vector2.ZERO


func count(item: StringName) -> int:
	return items.get(item, 0)


## Includes what is being worn.
func owned(item: StringName) -> int:
	return count(item) + equipment.values().count(item)


## Worn or in the bag.
func has_shield() -> bool:
	return equipment.has(&"shield") or items.keys().any(func(id: StringName) -> bool: return Content.items[id].slot() == &"shield")


func add(item: StringName, amount: int) -> void:
	var total: int = count(item) + amount
	if total > 0:
		items[item] = total
	else:
		items.erase(item)


func remove(item: StringName, amount: int) -> bool:
	if count(item) < amount:
		return false
	add(item, -amount)
	return true


func to_dict() -> Dictionary:
	return {
		"level": level, "experience": experience,
		"attribute_points": attribute_points, "skill_points": skill_points,
		"attributes": attributes, "skills": skills, "slots": slots,
		"items": items, "equipment": equipment, "coins": coins,
		"quests": quests, "flags": flags, "zone": zone, "position": [position.x, position.y],
	}


## Missing fields keep their defaults, and ids that no longer exist are dropped.
static func from_dict(data: Dictionary) -> HeroState:
	var hero: HeroState = HeroState.new()
	hero.level = clampi(int(data.get("level", 1)), 1, Content.progression.max_level)
	hero.experience = int(data.get("experience", 0))
	hero.attribute_points = int(data.get("attribute_points", 0))
	hero.skill_points = int(data.get("skill_points", 1))
	hero.coins = int(data.get("coins", 0))
	for key: String in data.get("attributes", {}):
		if StringName(key) in ATTRIBUTES:
			hero.attributes[StringName(key)] = int(data["attributes"][key])
	for key: String in data.get("skills", {}):
		var id: StringName = RENAMED_SKILLS.get(key, StringName(key))
		if Content.skills.has(id):
			hero.skills[id] = int(data["skills"][key])
	var saved_slots: Array = data.get("slots", [])
	for i: int in mini(SKILL_SLOTS, saved_slots.size()):
		if hero.skills.has(StringName(saved_slots[i])):
			hero.slots[i] = StringName(saved_slots[i])
	for key: String in data.get("items", {}):
		if Content.items.has(StringName(key)):
			hero.items[StringName(key)] = int(data["items"][key])
	for key: String in data.get("equipment", {}):
		var item: StringName = StringName(data["equipment"][key])
		if StringName(key) in EQUIPMENT_SLOTS and Content.items.has(item):
			hero.equipment[StringName(key)] = item
	# Saves from before there were shields.
	if not hero.has_shield():
		hero.equipment[&"shield"] = FIRST_SHIELD
	for key: String in data.get("quests", {}):
		if Content.quests.has(StringName(key)):
			var saved: Dictionary = data["quests"][key]
			var progress: Dictionary = {}
			for index: String in saved.get("progress", {}):
				progress[index] = int(saved["progress"][index])
			hero.quests[StringName(key)] = {"done": bool(saved.get("done", false)), "progress": progress}
	for key: String in data.get("flags", {}):
		hero.flags[StringName(key)] = bool(data["flags"][key])
	# A position only means something in its own zone.
	var saved_zone: StringName = StringName(data.get("zone", ""))
	if Content.zones.has(saved_zone):
		hero.zone = saved_zone
		var at: Array = data.get("position", [0.0, 0.0])
		hero.position = Vector2(float(at[0]), float(at[1]))
	return hero
