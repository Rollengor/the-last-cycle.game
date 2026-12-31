class_name QuestLog
## Quest states and progress. It learns about the world only through `record`.

enum State { LOCKED, AVAILABLE, ACTIVE, READY, DONE }


static func state(hero: HeroState, quest: QuestData) -> State:
	if hero.quests.has(quest.id):
		if hero.quests[quest.id]["done"]:
			return State.DONE
		for i: int in quest.objectives.size():
			if progress(hero, quest, i) < quest.objectives[i].count:
				return State.ACTIVE
		return State.READY
	for required: StringName in quest.requires:
		if not is_done(hero, required):
			return State.LOCKED
	return State.AVAILABLE


static func is_done(hero: HeroState, id: StringName) -> bool:
	return hero.quests.has(id) and hero.quests[id]["done"]


static func progress(hero: HeroState, quest: QuestData, index: int) -> int:
	var objective: ObjectiveData = quest.objectives[index]
	var counted: int = 0
	if hero.quests.has(quest.id):
		counted = hero.quests[quest.id]["progress"].get(str(index), 0)
	match objective.type:
		ObjectiveData.Type.COLLECT:
			counted = hero.count(objective.target)
		ObjectiveData.Type.CRAFT:
			counted = maxi(counted, hero.owned(objective.target))
	return mini(counted, objective.count)


static func accept(hero: HeroState, quest: QuestData) -> bool:
	if state(hero, quest) != State.AVAILABLE:
		return false
	hero.quests[quest.id] = {"done": false, "progress": {}}
	return true


## Returns true if any active quest moved forward.
static func record(hero: HeroState, type: ObjectiveData.Type, target: StringName) -> bool:
	var moved: bool = false
	for id: StringName in hero.quests:
		if hero.quests[id]["done"]:
			continue
		var objectives: Array[ObjectiveData] = Content.quests[id].objectives
		for i: int in objectives.size():
			if objectives[i].type == type and objectives[i].target == target:
				if objectives[i].after_previous and not _met_before(hero, Content.quests[id], i):
					continue
				var counts: Dictionary = hero.quests[id]["progress"]
				if counts.get(str(i), 0) < objectives[i].count:
					counts[str(i)] = counts.get(str(i), 0) + 1
					moved = true
	return moved


static func _met_before(hero: HeroState, quest: QuestData, index: int) -> bool:
	for i: int in index:
		if progress(hero, quest, i) < quest.objectives[i].count:
			return false
	return true


## Takes the collected items and marks the quest done. Rewards are given by the caller.
static func complete(hero: HeroState, quest: QuestData) -> bool:
	if state(hero, quest) != State.READY:
		return false
	for objective: ObjectiveData in quest.objectives:
		if objective.type == ObjectiveData.Type.COLLECT:
			hero.remove(objective.target, objective.count)
	hero.quests[quest.id]["done"] = true
	return true
