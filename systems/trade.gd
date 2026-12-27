class_name Trade

const SELL_SHARE: float = 0.4


static func sell_price(item: ItemData) -> int:
	if item.category == ItemData.Category.QUEST or item.price <= 0:
		return 0
	return maxi(1, floori(item.price * SELL_SHARE))


static func buy(hero: HeroState, id: StringName) -> bool:
	var item: ItemData = Content.items[id]
	if item.price <= 0 or hero.coins < item.price:
		return false
	hero.coins -= item.price
	hero.add(id, 1)
	return true


static func sell(hero: HeroState, id: StringName) -> bool:
	var value: int = sell_price(Content.items[id])
	if value <= 0 or not hero.remove(id, 1):
		return false
	hero.coins += value
	return true
