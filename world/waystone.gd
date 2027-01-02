class_name Waystone
extends Interactable
## A standing stone in a town, through which the hero steps to the stone of another town.

const ART: String = "res://assets/topdown/world/waystone.png"
## The towns with a stone, and the flag that opens the road to each. A town is a stop once its road
## is open, so an old save needs nothing new.
const TOWNS: Dictionary[StringName, StringName] = {
	&"willowbrook": &"",
	&"crimson_ford": &"defeated_ancient_root",
	&"frosthaven": &"defeated_scarecrow_king",
	&"sunhaven": &"defeated_ice_king",
	&"last_refuge": &"defeated_solar_colossus",
}
## From a stone to where the hero appears beside it, on the ground.
const ARRIVAL: Vector2 = Vector2(0.0, 1.2)

var zone: StringName


static func create(ground: Vector2, in_zone: StringName) -> Waystone:
	var stone: Waystone = Waystone.new()
	stone.zone = in_zone
	stone.position = WorldSpace.to_screen(ground)
	stone.prompt_key = "PROMPT_WAYSTONE"
	return stone


## The other towns the hero can step to from here.
static func destinations(from: StringName) -> Array[StringName]:
	var result: Array[StringName] = []
	for town: StringName in TOWNS:
		if town != from and (TOWNS[town] == &"" or GameState.hero.flags.get(TOWNS[town], false)):
			result.append(town)
	return result


static func travel(to: StringName) -> void:
	Travel.go(to, Content.zones[to].waystone + ARRIVAL)


func _ready() -> void:
	var sprite: Sprite2D = Sprite2D.new()
	sprite.texture = load(ART)
	sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	sprite.scale = Vector2.ONE * Zone.GROUND_SCALE
	# Its foot stands on the spot.
	sprite.offset = Vector2(0.0, -14.0)
	add_child(sprite)


func interact() -> void:
	EventBus.travel_requested.emit(zone)
