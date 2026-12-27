class_name JournalScreen
extends Screen


func _init() -> void:
	title_key = "MENU_JOURNAL"


func build() -> void:
	var hero: HeroState = GameState.hero
	var list: VBoxContainer = scroll_list(body)
	var done: Array[QuestData] = []
	var any: bool = false
	for quest: QuestData in Content.quests.values():
		var state: QuestLog.State = QuestLog.state(hero, quest)
		if state == QuestLog.State.DONE:
			done.append(quest)
		elif state == QuestLog.State.ACTIVE or state == QuestLog.State.READY:
			any = true
			list.add_child(UiTheme.label(tr(quest.name_key), 24, UiTheme.ACCENT))
			list.add_child(UiTheme.label(tr(quest.desc_key), 18))
			for i: int in quest.objectives.size():
				list.add_child(UiTheme.label(objective_text(quest, i), 18))
			if state == QuestLog.State.READY:
				list.add_child(UiTheme.label(tr("JOURNAL_RETURN") % tr(Content.npcs[quest.giver].name_key), 18, UiTheme.ACCENT))
			list.add_child(UiTheme.label(tr("JOURNAL_REWARD") % reward_text(quest), 17, UiTheme.DIM))
	if not any:
		list.add_child(UiTheme.label(tr("JOURNAL_EMPTY"), 20, UiTheme.DIM))
	if not done.is_empty():
		list.add_child(UiTheme.label(tr("JOURNAL_DONE"), 22, UiTheme.DIM))
		for quest: QuestData in done:
			list.add_child(UiTheme.label(tr(quest.name_key), 18, UiTheme.DIM))


static func objective_text(quest: QuestData, index: int) -> String:
	var objective: ObjectiveData = quest.objectives[index]
	return "%s  %d/%d" % [TranslationServer.translate(objective.text_key), QuestLog.progress(GameState.hero, quest, index), objective.count]


static func reward_text(quest: QuestData) -> String:
	var parts: PackedStringArray = PackedStringArray()
	parts.append(str(TranslationServer.translate("REWARD_XP")) % quest.experience)
	if quest.coins > 0:
		parts.append(str(TranslationServer.translate("REWARD_COINS")) % quest.coins)
	for id: StringName in quest.items:
		var text: String = TranslationServer.translate(Content.items[id].name_key)
		parts.append(text if quest.items[id] == 1 else "%s x%d" % [text, quest.items[id]])
	return ", ".join(parts)
