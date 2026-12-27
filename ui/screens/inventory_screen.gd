class_name InventoryScreen
extends Screen

## The chosen item, and the slot it is worn in if it is worn.
var selected: StringName
var selected_slot: StringName


func _init() -> void:
	title_key = "MENU_INVENTORY"


func build() -> void:
	var hero: HeroState = GameState.hero
	body.add_child(UiTheme.label(tr("INVENTORY_COINS") % hero.coins, 20, UiTheme.ACCENT))
	var all: HBoxContainer = columns(body)
	var worn: VBoxContainer = scroll_list(all)
	worn.add_child(UiTheme.label(tr("INVENTORY_EQUIPPED"), 22, UiTheme.DIM))
	for slot: StringName in HeroState.EQUIPMENT_SLOTS:
		if hero.equipment.has(slot):
			var item: ItemData = Content.items[hero.equipment[slot]]
			worn.add_child(item_button(item, tr(item.name_key), choose.bind(item.id, slot)))
		else:
			worn.add_child(UiTheme.button("- %s -" % tr("SLOT_" + String(slot).to_upper()), func() -> void: pass, false))
	var bag: VBoxContainer = scroll_list(all)
	bag.add_child(UiTheme.label(tr("INVENTORY_BAG"), 22, UiTheme.DIM))
	if hero.items.is_empty():
		bag.add_child(UiTheme.label(tr("INVENTORY_EMPTY")))
	for id: StringName in hero.items:
		var item: ItemData = Content.items[id]
		bag.add_child(item_button(item, "%s  x%d" % [tr(item.name_key), hero.items[id]], choose.bind(id, &"")))
	_build_detail(scroll_list(all, 1.1))


func choose(id: StringName, slot: StringName) -> void:
	selected = id
	selected_slot = slot
	refresh()


func _build_detail(detail: VBoxContainer) -> void:
	var hero: HeroState = GameState.hero
	var present: bool = hero.equipment.get(selected_slot, &"") == selected if selected_slot != &"" else hero.count(selected) > 0
	if selected == &"" or not present:
		detail.add_child(UiTheme.label(tr("INVENTORY_SELECT"), 18, UiTheme.DIM))
		return
	var item: ItemData = Content.items[selected]
	detail.add_child(UiTheme.label(tr(item.name_key), 24, UiTheme.RARITY[item.rarity]))
	detail.add_child(UiTheme.label(tr("RARITY_%d" % item.rarity), 16, UiTheme.DIM))
	detail.add_child(UiTheme.label(tr(item.desc_key), 18))
	var equipment: EquipmentData = item as EquipmentData
	if equipment != null:
		for stat: StringName in equipment.modifiers:
			detail.add_child(UiTheme.label(modifier_text(stat, equipment.modifiers[stat]), 18, UiTheme.ACCENT))
		if equipment.set_id != &"":
			detail.add_child(UiTheme.label(tr(Content.sets[equipment.set_id].name_key), 16, UiTheme.DIM))
		if hero.level < equipment.required_level:
			detail.add_child(UiTheme.label(tr("INVENTORY_LEVEL") % equipment.required_level, 18, UiTheme.BAD))
		if selected_slot != &"":
			detail.add_child(UiTheme.button(tr("INVENTORY_UNEQUIP"), _unequip))
		else:
			detail.add_child(UiTheme.button(tr("INVENTORY_EQUIP"), _equip, Equipment.problem(hero, selected) == ""))
	elif item.category == ItemData.Category.CONSUMABLE:
		detail.add_child(UiTheme.button(tr("INVENTORY_USE"), func() -> void: menus.player.drink(selected)))


func _equip() -> void:
	var slot: StringName = Content.items[selected].slot()
	if Equipment.equip(GameState.hero, selected):
		selected_slot = slot
		GameState.changed()


func _unequip() -> void:
	Equipment.unequip(GameState.hero, selected_slot)
	selected_slot = &""
	GameState.changed()
