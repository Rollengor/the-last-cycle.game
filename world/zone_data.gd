class_name ZoneData
extends Resource
## One place the hero can be in. Written by tools/pixel/zone_plan.py; change the plan in tools/pixel/zones/.

@export var id: StringName
@export var name_key: String
## One character per square metre; Zone explains them.
@export var layout: PackedStringArray = []
## The picture of the ground, shown at Zone.GROUND_SCALE.
@export var ground: String
## Shapes in ground metres that block the way, traced over a painted picture. Shots fly over water.
@export var walls: Array[PackedVector2Array] = []
@export var water: Array[PackedVector2Array] = []
## Trunks of the trees in a painted picture.
@export var trunks: PackedVector2Array = PackedVector2Array()
## Tree crowns: centre (x, y) and radii (z, w), in metres.
@export var crowns: Array[Vector4] = []
## Fires and lanterns: centre (x, y) and reach (z).
@export var lights: Array[Vector3] = []
## The track played here (assets/audio/music_NAME.ogg), or empty, and whether birds sing.
@export var music: StringName
@export var birds: bool = false
## Ground spanned by the roots that Nature's Grasp can grow into a crossing.
@export var roots: Array[Rect2] = []
## Ways that only Echo Sight can find: the ground each of them closes.
@export var echoes: Array[Rect2] = []
## Gaps that Frost Step carries the hero over: from (x, y) to (z, w), in metres. Both ways.
@export var leaps: Array[Vector4] = []
## Dead sun crystals: where each stands, the ground its way takes and whether that is a bridge.
@export var crystals: PackedVector2Array = PackedVector2Array()
@export var sunways: Array[Rect2] = []
@export var bridges: Array[bool] = []
## Pillars that cast shadows and can fall: centre (x, y) and radius (z).
@export var pillars: Array[Vector3] = []
## Where the waystone of a town stands. Zero means there is none.
@export var waystone: Vector2 = Vector2.ZERO
## Where the Tree of Time is reached. Zero means it is not here.
@export var time_tree: Vector2 = Vector2.ZERO
## Ash drifts down until the zone is healed.
@export var ash: bool = false
## Rain falls once healed, under a softer evening light.
@export var rain: bool = false
## Roofs that hide what is under them until the hero is there, in metres. Their pictures are
## GROUND_roofN.png beside the ground.
@export var roofs: Array[Rect2] = []
## The flag that heals the zone, or empty.
@export var healed_by: StringName
## Once healed, only the enemies an unfinished quest still asks for stay.
@export var peaceful: bool = false
## Bare patches that flower once healed: centre (x, y) and radius (z). Crowns flower as well.
@export var blooms: Array[Vector3] = []
## What comes up on those patches. Crowns take part only in blossom.
@export var heal_art: StringName = &"blossom"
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
