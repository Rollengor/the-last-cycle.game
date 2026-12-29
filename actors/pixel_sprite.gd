class_name PixelSprite
extends SheetSprite
## Plays the top-down pixel sheets: a row per direction, described by the JSON file beside them.

## Screen pixels per art pixel.
const SCALE: float = 1.0

var _frame_size: int
var _directions: int
var _animations: Dictionary


func _ready() -> void:
	var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(sheet_path + ".json"))
	_frame_size = int(meta["frame"])
	_directions = int(meta["directions"])
	_animations = meta["animations"]
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	scale = Vector2.ONE * SCALE
	centered = false
	offset = -Vector2.ONE * _frame_size * 0.5
	vframes = _directions
	play(&"idle")


## Seconds an animation takes to play once.
func length(name_of_animation: StringName) -> float:
	var info: Dictionary = _animations[String(name_of_animation)]
	var sheet: Texture2D = load("%s_%s.png" % [sheet_path, name_of_animation])
	@warning_ignore("integer_division")
	return float(sheet.get_width() / _frame_size) / float(info["fps"])


func face(direction: Vector2) -> void:
	row = posmod(roundi(direction.angle() / (TAU / _directions)), _directions)


func _process(delta: float) -> void:
	if _manual:
		return
	_time += delta
	var info: Dictionary = _animations[String(animation)]
	var index: int = int(_time * float(info["fps"]))
	index = index % hframes if info["loop"] else mini(index, hframes - 1)
	frame_coords = Vector2i(index, row)


func _show(next: StringName) -> void:
	if not _sheets.has(next):
		_sheets[next] = load("%s_%s.png" % [sheet_path, next])
	animation = next
	frame = 0
	texture = _sheets[next]
	@warning_ignore("integer_division")
	hframes = texture.get_width() / _frame_size
