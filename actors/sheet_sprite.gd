class_name SheetSprite
extends Sprite2D
## Plays direction-by-frame sheets as described in docs/ASSET_SPEC.md.

const FRAME: int = 192
const ROWS: int = 8
const FEET: Vector2 = Vector2(0.5, 0.8)
const FPS: Dictionary[StringName, float] = {
	&"idle": 5.0, &"walk": 9.0, &"run": 13.0, &"dodge": 17.0, &"hit": 14.0, &"interact": 12.0, &"death": 10.0,
}
const LOOPS: Array[StringName] = [&"idle", &"walk", &"run"]

## Path and prefix of the sheets, for example "res://assets/hero/hero".
var sheet_path: String
var row: int = 0
var animation: StringName
var _time: float = 0.0
var _manual: bool = false
var _sheets: Dictionary[StringName, Texture2D] = {}


## The sprite for a set of sheets: pixel art describes itself in a JSON file beside them.
static func create(path: String) -> SheetSprite:
	var result: SheetSprite = PixelSprite.new() if FileAccess.file_exists(path + ".json") else SheetSprite.new()
	result.sheet_path = path
	return result


func has_animation(name_of_animation: StringName) -> bool:
	return ResourceLoader.exists("%s_%s.png" % [sheet_path, name_of_animation])


## Turns toward a ground direction.
func face(direction: Vector2) -> void:
	row = Iso.direction_row(direction)


func _ready() -> void:
	centered = false
	offset = -FEET * FRAME
	vframes = ROWS
	play(&"idle")


func play(next: StringName, restart: bool = false) -> void:
	_manual = false
	if next == animation and not restart:
		return
	_show(next)
	_time = 0.0


## Shows one exact frame, for animations timed by attack data.
func show_frame(name_of_animation: StringName, index: int) -> void:
	_manual = true
	if name_of_animation != animation:
		_show(name_of_animation)
	frame_coords = Vector2i(mini(index, hframes - 1), row)


func _process(delta: float) -> void:
	if _manual:
		return
	_time += delta
	var index: int = int(_time * FPS.get(animation, 10.0))
	index = index % hframes if animation in LOOPS else mini(index, hframes - 1)
	frame_coords = Vector2i(index, row)


func _show(next: StringName) -> void:
	if not _sheets.has(next):
		_sheets[next] = load("%s_%s.png" % [sheet_path, next])
	animation = next
	frame = 0
	texture = _sheets[next]
	@warning_ignore("integer_division")
	hframes = texture.get_width() / FRAME
