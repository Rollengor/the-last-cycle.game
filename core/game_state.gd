extends Node
## The hero's progress, and the reactions to world events that change it.

const SAVE_PATH: String = "user://save.json"
const COIN: StringName = &"coin"

var hero: HeroState = HeroState.new()
var save_path: String = SAVE_PATH
## True during a real game, so that tests and tools never write saves.
var autosave: bool = false
var _save_queued: bool = false


func _ready() -> void:
	new_game()
	EventBus.combatant_died.connect(_on_combatant_died)
	EventBus.npc_talked.connect(func(id: StringName) -> void: _record(ObjectiveData.Type.TALK, id))
	EventBus.place_reached.connect(func(id: StringName) -> void: _record(ObjectiveData.Type.REACH, id))


func new_game() -> void:
	hero = HeroState.new()
	hero.add(&"health_potion", 3)
	hero.equipment[&"shield"] = HeroState.FIRST_SHIELD


func load_game() -> bool:
	var loaded: HeroState = SaveService.read(save_path)
	if loaded == null:
		return false
	hero = loaded
	return true


## Returns false if the game could not be written.
func save_game() -> bool:
	_save_queued = false
	EventBus.before_save.emit()
	var error: Error = SaveService.write(save_path, hero)
	if error != OK:
		push_error("Could not save: " + error_string(error))
		EventBus.notice.emit(tr("NOTICE_SAVE_FAILED"))
	return error == OK


## Call after any change to the hero. Saves once at the end of the frame.
func changed() -> void:
	EventBus.hero_changed.emit()
	request_save()


func request_save() -> void:
	if autosave and not _save_queued:
		_save_queued = true
		save_game.call_deferred()


func give(id: StringName, count: int) -> void:
	if id == COIN:
		hero.coins += count
	else:
		hero.add(id, count)
	EventBus.item_gained.emit(Content.items[id], count)
	changed()


func gain_experience(amount: int) -> void:
	var levels: int = Progression.add_experience(hero, amount)
	if levels > 0:
		EventBus.leveled_up.emit(hero.level)
	changed()


func craft(recipe: RecipeData) -> bool:
	if not Crafting.craft(hero, recipe):
		return false
	_record(ObjectiveData.Type.CRAFT, recipe.output)
	EventBus.item_gained.emit(Content.items[recipe.output], recipe.count)
	changed()
	return true


func accept_quest(quest: QuestData) -> void:
	if QuestLog.accept(hero, quest):
		EventBus.notice.emit(tr("NOTICE_QUEST_ACCEPTED") % tr(quest.name_key))
		changed()


func complete_quest(quest: QuestData) -> void:
	if not QuestLog.complete(hero, quest):
		return
	EventBus.notice.emit(tr("NOTICE_QUEST_DONE") % tr(quest.name_key))
	if quest.coins > 0:
		give(COIN, quest.coins)
	for id: StringName in quest.items:
		give(id, quest.items[id])
	gain_experience(quest.experience)


func _record(type: ObjectiveData.Type, target: StringName) -> void:
	if QuestLog.record(hero, type, target):
		changed()


func _on_combatant_died(combatant: Combatant) -> void:
	var enemy: Enemy = combatant as Enemy
	if enemy != null:
		_record(ObjectiveData.Type.KILL, enemy.data.id)
		gain_experience(enemy.data.experience)


func _notification(what: int) -> void:
	if autosave and (what == NOTIFICATION_APPLICATION_PAUSED or what == NOTIFICATION_WM_CLOSE_REQUEST \
			or what == NOTIFICATION_APPLICATION_FOCUS_OUT):
		save_game()
