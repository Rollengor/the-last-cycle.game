class_name LootTable
extends Resource
## Each entry is rolled independently.

@export var entries: Array[LootEntry] = []


func roll(rng: RandomNumberGenerator) -> Dictionary[ItemData, int]:
	var result: Dictionary[ItemData, int] = {}
	for entry: LootEntry in entries:
		if rng.randf() < entry.chance:
			result[entry.item] = result.get(entry.item, 0) + rng.randi_range(entry.min_count, entry.max_count)
	return result
