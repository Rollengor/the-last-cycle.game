class_name ZoneData
extends Resource
## One place the hero can be in. Written by tools/art/zone_plan.py; change the plan in tools/art/zones/.

@export var id: StringName
@export var name_key: String
## One character per square metre; Zone explains them.
@export var layout: PackedStringArray = []
## Folder of the rendered ground, its top left corner on screen, and the number of its pieces.
@export var art: String
@export var ground_origin: Vector2
@export var ground_pieces: Vector2i
## Ground area where enemies neither see nor follow.
@export var safe_area: Rect2
## Place id to centre (x, y) and radius (z), in metres.
@export var places: Dictionary[StringName, Vector3] = {}
@export var exits: Array[ZoneExit] = []
## Tile to the id of the chest, page or inscription there.
@export var finds: Dictionary[Vector2i, StringName] = {}
## The zone a fallen hero returns to. Empty means this one.
@export var retreat: StringName
## Seconds until a defeated enemy comes back, once the hero is not near.
@export var respawn: float = 90.0


func size() -> Vector2:
	return Vector2(layout[0].length(), layout.size())


## The layout character at a ground position, or an empty text outside the map.
func tile(ground: Vector2) -> String:
	var cell: Vector2i = Vector2i(ground.floor())
	if not Rect2i(Vector2i.ZERO, Vector2i(size())).has_point(cell):
		return ""
	return layout[cell.y][cell.x]


func ground_path(x: int, y: int) -> String:
	return art + "ground_%d_%d.webp" % [x, y]


func ground_paths() -> PackedStringArray:
	var result: PackedStringArray = PackedStringArray()
	for y: int in ground_pieces.y:
		for x: int in ground_pieces.x:
			result.append(ground_path(x, y))
	return result
