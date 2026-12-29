class_name ItemData
extends Resource

enum Category { WEAPON, ARMOR, ACCESSORY, CONSUMABLE, MATERIAL, QUEST, CURRENCY, SHIELD }
enum Rarity { COMMON, UNCOMMON, RARE, EPIC, LEGENDARY }

@export var id: StringName
@export var name_key: String
@export var desc_key: String
@export var icon: Texture2D
@export var category: Category = Category.MATERIAL
@export var rarity: Rarity = Rarity.COMMON
## Buying price in coins. Selling pays a share of it.
@export var price: int = 0
@export_group("Consumable")
@export var heal: float = 0.0
@export var restore_mana: float = 0.0


## The equipment slot, or an empty name for things that cannot be worn.
func slot() -> StringName:
	match category:
		Category.WEAPON:
			return &"weapon"
		Category.ARMOR:
			return &"armor"
		Category.ACCESSORY:
			return &"accessory"
		Category.SHIELD:
			return &"shield"
	return &""
