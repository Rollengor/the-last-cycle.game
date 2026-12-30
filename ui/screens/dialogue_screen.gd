class_name DialogueScreen
extends Screen
## Lines shown one at a time, then the things this person can do.

var npc: NpcData
var lines: PackedStringArray = PackedStringArray()
var line: int = 0
## The quest being offered, while its lines are read and it waits for an answer.
var offer: QuestData


func _init(data: NpcData) -> void:
	npc = data
	title_key = data.name_key
	cover = Vector2(0.72, 0.8)
	lines = greeting(data)


static func greeting(data: NpcData) -> PackedStringArray:
	var result: PackedStringArray = PackedStringArray()
	for entry: DialogueEntry in data.greetings:
		if (entry.after_quest == &"" or QuestLog.is_done(GameState.hero, entry.after_quest)) \
				and (entry.after_flag == &"" or GameState.hero.flags.get(entry.after_flag, false)):
			result = entry.lines
	return result


## Every line starts at its top.
func keeps_scroll() -> bool:
	return false


func build() -> void:
	var list: VBoxContainer = scroll_list(body)
	# Missing lines are an error, but must not take the buttons with them.
	if lines.is_empty():
		push_error("No dialogue lines for " + npc.id)
	else:
		list.add_child(UiTheme.label(tr(lines[line]), 24))
	if line < lines.size() - 1:
		body.add_child(UiTheme.button(tr("DIALOGUE_NEXT"), advance))
	elif offer != null:
		list.add_child(UiTheme.label(tr("JOURNAL_REWARD") % JournalScreen.reward_text(offer), 17, UiTheme.DIM))
		var accept: Button = UiTheme.button(tr("DIALOGUE_ACCEPT"), _accept)
		accept.name = "Accept"
		body.add_child(row([expanding(accept), expanding(UiTheme.button(tr("DIALOGUE_DECLINE"), _decline))]))
	else:
		_build_choices()


func advance() -> void:
	line = clampi(line + 1, 0, maxi(0, lines.size() - 1))
	refresh()


func _build_choices() -> void:
	var grid: GridContainer = GridContainer.new()
	grid.columns = 2
	body.add_child(grid)
	var hero: HeroState = GameState.hero
	for quest: QuestData in Content.quests.values():
		if quest.giver != npc.id:
			continue
		match QuestLog.state(hero, quest):
			QuestLog.State.AVAILABLE:
				_choice(grid, "offer_" + quest.id, tr("DIALOGUE_QUEST") % tr(quest.name_key), _offer.bind(quest))
			QuestLog.State.ACTIVE:
				_choice(grid, "ask_" + quest.id, tr(quest.name_key) + "?", _say.bind(PackedStringArray([quest.active_line])))
			QuestLog.State.READY:
				_choice(grid, "report_" + quest.id, tr("DIALOGUE_REPORT") % tr(quest.name_key), _report.bind(quest))
	if not npc.shop.is_empty():
		_choice(grid, "trade", tr("DIALOGUE_TRADE"), func() -> void: menus.open(ShopScreen.new(npc)))
	if npc.station >= 0:
		_choice(grid, "craft", tr("DIALOGUE_CRAFT"), func() -> void: menus.open(CraftScreen.new(npc)))
	if npc.respec:
		_choice(grid, "respec", tr("DIALOGUE_RESPEC") % Progression.respec_cost(hero), _respec, Progression.can_respec(hero))
	_choice(grid, "bye", tr("DIALOGUE_BYE"), func() -> void: menus.back())


func _choice(grid: GridContainer, id: String, text: String, pressed: Callable, enabled: bool = true) -> void:
	var button: Button = UiTheme.button(text, pressed, enabled)
	button.name = id
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_child(button)


func _say(what: PackedStringArray) -> void:
	lines = what
	line = 0
	refresh()


func _offer(quest: QuestData) -> void:
	offer = quest
	_say(quest.offer_lines)


func _accept() -> void:
	var quest: QuestData = offer
	offer = null
	_say(PackedStringArray([quest.active_line]))
	GameState.accept_quest(quest)


func _decline() -> void:
	offer = null
	_say(greeting(npc))


func _report(quest: QuestData) -> void:
	_say(quest.done_lines)
	GameState.complete_quest(quest)


func _respec() -> void:
	if Progression.respec(GameState.hero):
		_say(PackedStringArray(["DIALOGUE_RESPEC_DONE"]))
		GameState.changed()
