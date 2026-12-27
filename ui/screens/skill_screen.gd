class_name SkillScreen
extends Screen

var selected: StringName


func _init() -> void:
	title_key = "MENU_SKILLS"


func build() -> void:
	var hero: HeroState = GameState.hero
	body.add_child(UiTheme.label(tr("SKILLS_POINTS") % hero.skill_points, 22, UiTheme.ACCENT))
	var all: HBoxContainer = columns(body)
	for branch: int in SkillData.Branch.size():
		var list: VBoxContainer = scroll_list(all)
		list.add_child(UiTheme.label(tr("BRANCH_" + SkillData.Branch.keys()[branch]), 22, UiTheme.DIM))
		for skill: SkillData in Content.skills.values():
			if skill.branch != branch:
				continue
			var rank: int = hero.skills.get(skill.id, 0)
			var button: Button = UiTheme.button("%s %d/%d" % [tr(skill.name_key), rank, skill.max_rank], choose.bind(skill.id))
			button.icon = skill.icon
			button.expand_icon = true
			button.clip_text = true
			button.add_theme_font_size_override(&"font_size", 17)
			button.add_theme_constant_override(&"icon_max_width", 38)
			if rank == 0:
				button.modulate = Color(1.0, 1.0, 1.0, 0.6)
			list.add_child(button)
	_build_detail(scroll_list(all, 1.2))


func choose(id: StringName) -> void:
	selected = id
	refresh()


func _build_detail(detail: VBoxContainer) -> void:
	if selected == &"":
		detail.add_child(UiTheme.label(tr("SKILLS_SELECT"), 18, UiTheme.DIM))
		return
	var hero: HeroState = GameState.hero
	var skill: SkillData = Content.skills[selected]
	var rank: int = hero.skills.get(selected, 0)
	detail.add_child(UiTheme.label(tr(skill.name_key), 24, UiTheme.ACCENT))
	detail.add_child(UiTheme.label(tr("SKILLS_RANK") % [rank, skill.max_rank], 16, UiTheme.DIM))
	detail.add_child(UiTheme.label(tr(skill.desc_key), 18))
	var cost: String = tr("SKILLS_PASSIVE")
	if skill.is_active():
		cost = tr("SKILLS_ACTIVE") % [roundi(menus.player.mana_cost(skill)), skill.cooldown]
	detail.add_child(UiTheme.label(cost, 17, UiTheme.DIM))
	var learn: Button = UiTheme.button(tr("SKILLS_LEARN" if rank == 0 else "SKILLS_UPGRADE"), _learn, hero.skill_points > 0 and rank < skill.max_rank)
	learn.name = "Learn"
	detail.add_child(learn)
	if skill.is_active() and rank > 0:
		var buttons: Array[Control] = []
		for slot: int in HeroState.SKILL_SLOTS:
			var here: bool = hero.slots[slot] == selected
			var button: Button = UiTheme.button(str(slot + 1), _assign.bind(slot), not here)
			button.custom_minimum_size.x = 56.0
			buttons.append(button)
		detail.add_child(UiTheme.label(tr("SKILLS_SLOT") % (hero.slots.find(selected) + 1), 16, UiTheme.DIM))
		detail.add_child(row(buttons, 6))


func _learn() -> void:
	if Progression.learn(GameState.hero, selected):
		GameState.changed()


func _assign(slot: int) -> void:
	Progression.assign(GameState.hero, slot, selected)
	GameState.changed()
