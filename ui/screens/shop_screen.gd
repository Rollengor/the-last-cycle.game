class_name ShopScreen
extends Screen

var npc: NpcData


func _init(data: NpcData) -> void:
	npc = data
	title_key = "SHOP_TITLE"


func build() -> void:
	var hero: HeroState = GameState.hero
	body.add_child(UiTheme.label(tr("INVENTORY_COINS") % hero.coins, 22, UiTheme.ACCENT))
	var both: HBoxContainer = columns(body)
	var buying: VBoxContainer = scroll_list(both)
	buying.add_child(UiTheme.label(tr("SHOP_BUY"), 22, UiTheme.DIM))
	for id: StringName in npc.shop:
		var item: ItemData = Content.items[id]
		var text: String = "%s  -  %s  (%s)" % [tr(item.name_key), tr("SHOP_PRICE") % item.price, tr("SHOP_OWNED") % hero.owned(id)]
		var button: Button = item_button(item, text, buy.bind(id))
		button.name = "buy_" + id
		button.disabled = hero.coins < item.price
		buying.add_child(button)
	var selling: VBoxContainer = scroll_list(both)
	selling.add_child(UiTheme.label(tr("SHOP_SELL"), 22, UiTheme.DIM))
	for id: StringName in hero.items:
		var item: ItemData = Content.items[id]
		if Trade.sell_price(item) <= 0:
			continue
		var text: String = "%s x%d  -  %s" % [tr(item.name_key), hero.items[id], tr("SHOP_PRICE") % Trade.sell_price(item)]
		var button: Button = item_button(item, text, sell.bind(id))
		button.name = "sell_" + id
		selling.add_child(button)


func buy(id: StringName) -> void:
	if Trade.buy(GameState.hero, id):
		GameState.changed()


func sell(id: StringName) -> void:
	if Trade.sell(GameState.hero, id):
		GameState.changed()
