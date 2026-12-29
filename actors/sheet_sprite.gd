class_name SheetSprite
extends Sprite2D
## Plays pixel art sheets: PATH_ANIMATION.png has a row per direction (clockwise from east) and a
## column per frame, and PATH.json describes them. The anchor is the middle of a frame.
## A set marked "rotate" has one row, seen from straight above and facing down, which is turned instead.
## A set marked "shadow" is of a creature that hops: its second row is the shadow, which stays on the
## ground, and "lift" says how many pixels above it the body is drawn in each frame.

## What to play when a sheet set has no such animation.
const FALLBACKS: Dictionary[StringName, StringName] = {
	&"run": &"walk", &"heavy": &"attack", &"skill": &"attack", &"interact": &"idle", &"hit": &"idle",
}

## Path and prefix of the sheets, for example "res://assets/topdown/wolf/wolf".
var sheet_path: String
var row: int = 0
var animation: StringName
var _time: float = 0.0
var _manual: bool = false
var _index: int = 0
var _meta: Dictionary
var _sheets: Dictionary[StringName, Texture2D] = {}
var _hop_shadow: Sprite2D


## The sprite for a set of sheets. The hero's is built from layers.
static func create(path: String) -> SheetSprite:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path + ".json"))
	var result: SheetSprite = HeroSprite.new() if meta.has("gear_cell") else SheetSprite.new()
	result.sheet_path = path
	result._meta = meta
	return result


## Turns toward a ground direction.
func face(direction: Vector2) -> void:
	if _meta.get("rotate", false):
		if direction != Vector2.ZERO:
			rotation = WorldSpace.to_screen(direction).angle() - PI * 0.5
			_apply()
		return
	row = WorldSpace.direction_row(direction, int(_meta["directions"]))
	_apply()


## How much of its speed the creature covers ground with now. One that hops moves only while it is in
## the air, faster by as much as it stands still, so that its average speed is the same.
func stride() -> float:
	if _hop_shadow == null or animation == &"":
		return 1.0
	var lifts: Array = _meta["lift"][String(animation)]
	var airborne: int = lifts.size() - lifts.count(0.0)
	if airborne == 0:
		return 1.0
	return float(lifts.size()) / airborne if lifts[_index] > 0.0 else 0.0


## Seconds an animation takes to play once.
func length(name_of_animation: StringName) -> float:
	var known: StringName = _known(name_of_animation)
	return _count(known) / float(_meta["animations"][String(known)]["fps"])


func play(next: StringName, restart: bool = false) -> void:
	_manual = false
	var known: StringName = _known(next)
	if known == animation and not restart:
		return
	animation = known
	_time = 0.0
	_index = 0
	_apply()


## Shows one exact frame, for animations timed by attack data, which counts six.
func show_frame(name_of_animation: StringName, index: int) -> void:
	_manual = true
	animation = _known(name_of_animation)
	_index = mini(index, _count(animation) - 1)
	_apply()


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	centered = false
	region_enabled = true
	offset = -Vector2.ONE * float(_meta["frame"]) * 0.5
	if _meta.get("shadow", false):
		_hop_shadow = Sprite2D.new()
		_hop_shadow.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
		_hop_shadow.centered = false
		_hop_shadow.region_enabled = true
		_hop_shadow.offset = offset
		_hop_shadow.show_behind_parent = true
		add_child(_hop_shadow)
	play(&"idle")


func _process(delta: float) -> void:
	if _manual:
		return
	_time += delta
	var info: Dictionary = _meta["animations"][String(animation)]
	var next: int = int(_time * float(info["fps"]))
	_index = next % _count(animation) if info["loop"] else mini(next, _count(animation) - 1)
	_apply()


func _apply() -> void:
	if animation == &"":
		return
	var size: float = float(_meta["frame"])
	texture = _sheet(animation)
	region_rect = Rect2(_index * size, row * size, size, size)
	if _hop_shadow != null:
		_hop_shadow.texture = texture
		_hop_shadow.region_rect = Rect2(_index * size, int(_meta["directions"]) * size, size, size)
		# Up the screen, whichever way the sprite is turned.
		var lift: float = _meta["lift"][String(animation)][_index]
		offset = -Vector2.ONE * size * 0.5 + Vector2(0.0, -lift).rotated(-rotation)


func _known(wanted: StringName) -> StringName:
	return wanted if _meta["animations"].has(String(wanted)) else FALLBACKS[wanted]


func _count(name_of_animation: StringName) -> int:
	@warning_ignore("integer_division")
	return _sheet(name_of_animation).get_width() / int(_meta["frame"])


func _sheet(name_of_animation: StringName) -> Texture2D:
	if not _sheets.has(name_of_animation):
		_sheets[name_of_animation] = load("%s_%s.png" % [sheet_path, name_of_animation])
	return _sheets[name_of_animation]
